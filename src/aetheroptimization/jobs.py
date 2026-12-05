"""Spawn-safe local job lifecycle with a hard process boundary."""
import json
import multiprocessing as mp
import os
from pathlib import Path
import tempfile
import threading
import time
import uuid
from .model import ProblemSpec,SolveRequest,strict_loads
from .project import json_write
from .verify import verify

def _worker(model,request,kind,options,path):
    # Spawned worker only; do not mutate SDK caller environment.
    for name in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):os.environ[name]="1"
    from threadpoolctl import threadpool_limits
    from .solver import solve
    from .experiments import pareto,sweep,compare
    try:
        p=ProblemSpec.model_validate(model);req=SolveRequest.model_validate(request)
        with threadpool_limits(limits=1):
            if kind=="solve":r=solve(p,req)
            elif kind=="pareto":r=pareto(p,request=req,**options)
            elif kind=="sweep":r=sweep(p,request=req,**options)
            elif kind=="compare":r=compare(p,request=req,**options)
            else:raise ValueError("unknown job kind")
        json_write(path,{"result":r})
    except Exception as exc:
        json_write(path,{"error":type(exc).__name__+": "+str(exc)})

class JobManager:
    def __init__(self):
        self.temp=tempfile.TemporaryDirectory(prefix="aetheropt-")
        self.ctx=mp.get_context("spawn")
        self.jobs={};self.lock=threading.RLock()
    def submit(self,p,req,kind="solve",options=None):
        with self.lock:
            self.refresh()
            if any(j["state"]=="running" for j in self.jobs.values()):raise RuntimeError("compute worker busy")
            if len(self.jobs)>=64:raise RuntimeError("session job limit; restart local session")
            id=uuid.uuid4().hex;path=Path(self.temp.name)/(id+".json")
            process=self.ctx.Process(target=_worker,args=(p.model_dump(mode="json"),req.model_dump(mode="json"),kind,options or {},str(path)))
            job=dict(id=id,state="running",model=p,request=req,kind=kind,path=path,process=process,start=time.monotonic(),result=None,error=None)
            process.start();self.jobs[id]=job
            return id
    def _stop(self,j,state):
        p=j["process"]
        if p.is_alive():p.terminate();p.join(1)
        if p.is_alive():p.kill();p.join()
        else:p.join()
        j["state"]=state
        j["error"]="No committed candidate; unflushed worker evidence unavailable."
    def refresh(self):
        with self.lock:
            for j in self.jobs.values():
                if j["state"]!="running":continue
                p=j["process"]
                if not p.is_alive():
                    p.join()
                    if not j["path"].is_file():
                        j["state"]="failed";j["error"]="worker exited without result";continue
                    try:
                        if j["path"].stat().st_size>64*1024**2:raise ValueError("result size cap")
                        packet=strict_loads(j["path"].read_bytes())
                        if "error" in packet:raise ValueError(packet["error"])
                        r=packet["result"]
                        if j["kind"]=="solve":
                            if r["model_hash"]!=j["model"].model_hash:raise ValueError("model hash mismatch")
                            if r["candidate_state"]=="feasible":
                                v=verify(j["model"],r["candidate"]["x"],j["request"].tolerances)
                                if v["state"]!="feasible" or v["objective_values"]!=r["candidate"]["objective_values"]:raise ValueError("worker candidate mismatch")
                        j["result"]=r;j["state"]="finished"
                    except (ValueError,KeyError,TypeError,OSError) as exc:j["state"]="failed";j["error"]=str(exc)
                elif time.monotonic()-j["start"]>j["request"].time_seconds+2:self._stop(j,"time_limit")
    def get(self,id):
        with self.lock:
            self.refresh();j=self.jobs[id]
            return {k:j[k] for k in ("id","state","result","error","kind")}
    def cancel(self,id):
        with self.lock:
            self.refresh();j=self.jobs[id]
            if j["state"]=="running":self._stop(j,"cancelled")
            return self.get(id)
    def close(self):
        with self.lock:
            for j in self.jobs.values():
                if j["state"]=="running":self._stop(j,"cancelled")
            self.temp.cleanup()
