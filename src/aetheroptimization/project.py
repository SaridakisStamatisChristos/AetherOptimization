"""Immutable content-addressed snapshots and neutral exchange."""
import hashlib
import os
from pathlib import Path
import tempfile
from .model import ProblemSpec,canonical_bytes,strict_loads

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
    if result["model_hash"]!=model.model_hash:raise ValueError("run model mismatch")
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
    if p.model_hash!=manifest["model_hash"] or r["model_hash"]!=p.model_hash or r["run_id"]!=manifest["run_id"]:raise ValueError("run identity mismatch")
    return p,r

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
