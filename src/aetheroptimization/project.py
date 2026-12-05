"""Immutable content-addressed snapshots and neutral exchange."""
import hashlib
import io
import json
import stat
import uuid
import zipfile
import os
from pathlib import Path
import tempfile
from .model import ProblemSpec,canonical_bytes,strict_loads
from .result import ResultContract
from .verify import verify

def digest(raw):return hashlib.sha256(raw).hexdigest()

def write_atomic(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=".stage-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(data);f.flush();os.fsync(f.fileno())
        os.link(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def json_write(path,data):write_atomic(path,canonical_bytes(data))

def save_run(directory,model,result):
    root=Path(directory);model=model.snapshot()
    _checked_model_run(model,result)
    root.mkdir(parents=True,exist_ok=False)
    files={"model.json":canonical_bytes(model.model_dump(mode="json")),"result.json":canonical_bytes(result)}
    for name,data in files.items():write_atomic(root/name,data)
    manifest={"schema_version":"1.0","model_hash":model.model_hash,"run_id":result["run_id"],"files":{k:digest(v) for k,v in files.items()}}
    json_write(root/"manifest.json",manifest)
    return manifest

def load_run(directory):
    root=Path(directory)
    if root.is_symlink():raise ValueError("symlink run directory")
    def read(name):
        p=root/name
        if p.is_symlink() or p.stat().st_size>256*1024**2:raise ValueError("unsafe run payload")
        return p.read_bytes()
    manifest=strict_loads(read("manifest.json"))
    if manifest.get("schema_version")!="1.0" or set(manifest.get("files",{}))!={"model.json","result.json"}:raise ValueError("invalid run manifest")
    data={name:read(name) for name in manifest["files"]}
    if any(digest(raw)!=manifest["files"][name] for name,raw in data.items()):raise ValueError("run hash mismatch")
    p=ProblemSpec.model_validate(strict_loads(data["model.json"]));r=strict_loads(data["result.json"])
    ResultContract.model_validate(r)
    if p.model_hash!=manifest["model_hash"] or r["model_hash"]!=p.model_hash or r["run_id"]!=manifest["run_id"]:raise ValueError("run identity mismatch")
    return _checked_model_run(p,r)

def export_exchange(directory,model,result):
    root=Path(directory);manifest=save_run(root,model,result)
    meta={"schema":"aether.optimization.exchange/v1","source_engine":"AetherOptimization","model_hash":model.model_hash,"run_id":result["run_id"],"files":manifest["files"],"claim_scope":result["claim"]}
    json_write(root/"exchange.json",meta);return meta

def import_exchange(directory):
    root=Path(directory);p=root/"exchange.json"
    if p.is_symlink() or p.stat().st_size>1024**2:raise ValueError("invalid exchange metadata")
    meta=strict_loads(p.read_bytes())
    if meta.get("schema")!="aether.optimization.exchange/v1":raise ValueError("unsupported exchange schema")
    model,result=load_run(root)
    if meta["model_hash"]!=model.model_hash or meta["run_id"]!=result["run_id"] or meta["claim_scope"]!=result["claim"]:raise ValueError("exchange identity mismatch")
    manifest=strict_loads((root/"manifest.json").read_bytes())
    if meta["files"]!=manifest["files"]:raise ValueError("exchange hashes mismatch")
    return model,result

def _checked_model_run(model,result):
    ResultContract.model_validate(result)
    if result["model_hash"]!=model.model_hash:raise ValueError("run model mismatch")
    if digest(canonical_bytes(result["request"]))!=result["request_hash"]:raise ValueError("request digest mismatch")
    if result["candidate_state"]=="feasible":
        from .model import SolveRequest
        t=SolveRequest.model_validate(result["request"]).tolerances
        report=verify(model,result["candidate"]["x"],t)
        if report["state"]!="feasible" or report["objective_values"]!=result["candidate"]["objective_values"]:
            raise ValueError("imported candidate fails original-model verification")
    return model,result

def pack_run(model,result):
    """Portable bounded ZIP; historical certificate is not recertified by import."""
    _checked_model_run(model,result)
    data={"model.json":canonical_bytes(model.model_dump(mode="json")),"result.json":canonical_bytes(result)}
    manifest={"schema_version":"1.0","model_hash":model.model_hash,"run_id":result["run_id"],"files":{k:digest(v) for k,v in data.items()}}
    data["manifest.json"]=canonical_bytes(manifest)
    if sum(map(len,data.values()))>64*1024**2:raise ValueError("archive size cap")
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for name,raw in data.items():z.writestr(name,raw)
    return stream.getvalue()

def unpack_run(raw):
    if len(raw)>64*1024**2:raise ValueError("archive size cap")
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            infos=z.infolist()
            allowed={"model.json","result.json","manifest.json"}
            if len(infos)!=3 or {i.filename for i in infos}!=allowed:raise ValueError("unexpected, duplicate or unsafe archive entry")
            if sum(i.file_size for i in infos)>64*1024**2:raise ValueError("expanded archive size cap")
            data={}
            for i in infos:
                if i.is_dir() or stat.S_ISLNK(i.external_attr>>16) or i.flag_bits&1:raise ValueError("unsafe archive entry")
                with z.open(i) as f:
                    payload=f.read(i.file_size+1)
                    if len(payload)!=i.file_size:raise ValueError("archive size mismatch")
                    data[i.filename]=payload
    except (zipfile.BadZipFile,RuntimeError) as exc:raise ValueError("invalid project archive") from exc
    manifest=strict_loads(data.pop("manifest.json"))
    if manifest.get("schema_version")!="1.0" or set(manifest.get("files",{}))!=set(data):raise ValueError("unsupported archive manifest")
    if any(digest(raw)!=manifest["files"][name] for name,raw in data.items()):raise ValueError("archive digest mismatch")
    p=ProblemSpec.model_validate(strict_loads(data["model.json"]));r=strict_loads(data["result.json"])
    if p.model_hash!=manifest["model_hash"] or r["run_id"]!=manifest["run_id"]:raise ValueError("archive identity mismatch")
    return _checked_model_run(p,r)

class ProjectStore:
    """One-writer local content-addressed store; recover from committed manifests."""
    def __init__(self,root):
        self.root=Path(root);self.root.mkdir(parents=True,exist_ok=True)
        if self.root.is_symlink():raise ValueError("symlink project")
        for name in ("models","runs","sources"):
            p=self.root/name;p.mkdir(exist_ok=True)
            if p.is_symlink():raise ValueError("symlink store")
    def save_model(self,p):
        p=p.snapshot()
        path=self.root/"models"/(p.model_hash+".json")
        if path.is_symlink():raise ValueError("symlink model")
        raw=canonical_bytes(p.model_dump(mode="json"))
        if path.exists():
            if path.read_bytes()!=raw:raise ValueError("model hash collision or corruption")
        else:write_atomic(path,raw)
        return p.model_hash
    def import_model(self,raw):
        """Preserve exact source bytes independently from canonical identity."""
        if not isinstance(raw,bytes) or len(raw)>256*1024**2:raise ValueError("invalid source bytes")
        p=ProblemSpec.model_validate(strict_loads(raw));key=digest(raw)
        self.save_model(p)
        root=self.root/"sources"/key
        if root.is_symlink():raise ValueError("symlink source")
        root.mkdir(exist_ok=True)
        for name,value in (("original.json",raw),("manifest.json",canonical_bytes({"schema_version":"1.0","raw_sha256":key,"model_hash":p.model_hash}))):
            path=root/name
            if path.is_symlink():raise ValueError("symlink source payload")
            if path.exists():
                if path.read_bytes()!=value:raise ValueError("source corruption")
            else:write_atomic(path,value)
        return p,{"raw_sha256":key,"model_hash":p.model_hash}
    def revisions(self,model_id):
        result=[]
        for path in sorted((self.root/"models").glob("*.json")):
            if path.is_symlink():raise ValueError("symlink model")
            p=ProblemSpec.load(path)
            if path.stem!=p.model_hash:raise ValueError("model snapshot digest mismatch")
            if p.id==model_id:result.append({"id":p.id,"revision":p.revision,"model_hash":p.model_hash})
        return sorted(result,key=lambda r:(r["revision"],r["model_hash"]))
    def save_result(self,p,r):
        self.save_model(p)
        key=uuid.UUID(hex=r["run_id"]).hex
        return save_run(self.root/"runs"/key,p,r)
    def recover(self):
        valid=[];rejected=[]
        for path in sorted((self.root/"runs").iterdir()):
            try:
                p,r=load_run(path);_checked_model_run(p,r)
                valid.append({"run_id":r["run_id"],"model_hash":p.model_hash,"revision":p.revision})
            except (OSError,ValueError,KeyError,TypeError) as exc:rejected.append({"path":path.name,"reason":str(exc)})
        return {"committed":valid,"rejected":rejected}
