"""Durable local sweep checkpoints; one OS-locked writer per experiment."""
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import re
import tempfile
import time
import uuid
from .model import canonical_bytes,strict_loads,ProblemSpec,SolveRequest
from .project import json_write

MAX_BYTES=64*1024**2
def digest(value):return hashlib.sha256(canonical_bytes(value)).hexdigest()

def default_root():
    return Path(os.environ.get("AETHEROPT_CHECKPOINT_DIR",str(Path.home()/".aetheroptimization"/"checkpoints")))

def _read(path):
    if path.is_symlink() or path.stat().st_size>MAX_BYTES:raise ValueError("unsafe checkpoint payload")
    return strict_loads(path.read_bytes())

def _replace(path,value):
    raw=canonical_bytes(value)
    if len(raw)>MAX_BYTES:raise ValueError("checkpoint size cap")
    fd,tmp=tempfile.mkstemp(prefix=".stage-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as stream:
            stream.write(raw);stream.flush();os.fsync(stream.fileno())
        for attempt in range(20):
            try:os.replace(tmp,path);break
            except PermissionError:
                if attempt==19:raise
                time.sleep(.025)
        if os.name!="nt":
            fd=os.open(path.parent,os.O_RDONLY)
            try:os.fsync(fd)
            finally:os.close(fd)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

class CheckpointStore:
    def __init__(self,root):
        self.root=Path(root);self.root.mkdir(mode=0o700,parents=True,exist_ok=True)
        if self.root.is_symlink() or not self.root.is_dir():raise ValueError("unsafe checkpoint root")
    def folder(self,id):
        if not isinstance(id,str) or not re.fullmatch(r"[a-f0-9]{32}",id):raise ValueError("invalid checkpoint ID")
        p=self.root/id
        if p.is_symlink():raise ValueError("symlink checkpoint")
        if not p.is_dir():raise KeyError(id)
        return p
    def create(self,p,req,options):
        id=uuid.uuid4().hex;folder=self.root/id;folder.mkdir(mode=0o700)
        config={"schema":"aether.sweep.checkpoint/v1","id":id,"model":p.model_dump(mode="json"),"request":req.model_dump(mode="json"),"options":options}
        if len(canonical_bytes(config))>MAX_BYTES:raise ValueError("checkpoint configuration cap")
        json_write(folder/"config.json",{"config":config,"sha256":digest(config)})
        with (folder/"lease").open("xb") as f:f.write(b"0");f.flush();os.fsync(f.fileno())
        return id
    def config(self,id):
        raw=_read(self.folder(id)/"config.json");c=raw["config"]
        if raw["sha256"]!=digest(c) or c["schema"]!="aether.sweep.checkpoint/v1" or c["id"]!=id:raise ValueError("checkpoint config identity mismatch")
        ProblemSpec.model_validate(c["model"]);SolveRequest.model_validate(c["request"])
        return c
    def read(self,id):
        root=self.folder(id);c=self.config(id);path=root/"latest.json"
        if not path.exists():return None
        raw=_read(path);payload=raw["payload"]
        if raw["sha256"]!=digest(payload) or payload["config_sha256"]!=digest(c):raise ValueError("checkpoint snapshot digest mismatch")
        return raw
    def write(self,id,snapshot):
        payload={"config_sha256":digest(self.config(id)),"snapshot":snapshot}
        _replace(self.folder(id)/"latest.json",{"payload":payload,"sha256":digest(payload)})
    @contextmanager
    def lease(self,id):
        path=self.folder(id)/"lease"
        if path.is_symlink():raise ValueError("unsafe checkpoint lease")
        with path.open("r+b") as f:
            try:
                if os.name=="nt":
                    import msvcrt
                    f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
                else:
                    import fcntl
                    fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
            except OSError as exc:raise RuntimeError("checkpoint worker is active") from exc
            try:yield
            finally:
                if os.name=="nt":
                    f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
                else:fcntl.flock(f.fileno(),fcntl.LOCK_UN)
    def list(self):
        rows=[]
        for path in sorted(self.root.iterdir()):
            if path.is_symlink() or not path.is_dir() or not re.fullmatch(r"[a-f0-9]{32}",path.name):continue
            id=path.name
            try:
                c=self.config(id);raw=self.read(id);s=raw["payload"]["snapshot"] if raw else {}
                active=False
                try:
                    with self.lease(id):pass
                except RuntimeError:active=True
                b=s.get("budget",{});pending=s.get("pending")
                charged=b.get("charged_evaluations",0)+(pending["request"]["max_evaluations"] if pending else 0)
                seconds=b.get("charged_seconds",b.get("actual_seconds",0))+(pending["request"]["time_seconds"] if pending else 0)
                complete=sum(r.get("result") is not None and r["result"]["termination"]=="completed" and r["result"]["candidate_state"]=="feasible" for r in s.get("runs",[]))
                total=len(c["options"]["values"])
                exhausted=charged>=b.get("total_evaluations",float("inf")) or seconds>=b.get("total_seconds",float("inf"))
                state="active" if active else "complete" if complete==total else "budget_exhausted" if exhausted else "recoverable"
                rows.append(dict(id=id,model_id=c["model"]["id"],state=state,completed=complete,total=total,charged_evaluations=charged,charged_seconds=seconds,can_resume=state=="recoverable"))
            except (ValueError,KeyError,TypeError,OSError) as exc:rows.append(dict(id=id,state="invalid",error=str(exc),can_resume=False))
        return rows
