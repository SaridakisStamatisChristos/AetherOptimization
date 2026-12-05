"""Spawn-safe local job lifecycle with a hard process boundary."""
import hashlib
import math
import json
import platform
import secrets
import multiprocessing as mp
import os
from pathlib import Path
import tempfile
import threading
import time
import uuid
from .model import ProblemSpec,SolveRequest,strict_loads,canonical_bytes
from .result import SolveResult
from .project import json_write
from .verify import verify
from .checkpoints import CheckpointStore

def _worker(model,request,kind,options,path):
    # Spawned worker only; do not mutate SDK caller environment.
    for name in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):os.environ[name]="1"
    from threadpoolctl import threadpool_limits
    from .solver import solve
    from .experiments import pareto,sweep,compare
    try:
        p=ProblemSpec.model_validate(model);req=SolveRequest.model_validate(request)
        trace_path=Path(path).with_suffix(".events.jsonl")
        with trace_path.open("ab",buffering=0) as stream, threadpool_limits(limits=1):
            size=0
            def flush(event):
                nonlocal size
                raw=canonical_bytes(event)+b"\n"
                if size+len(raw)<=16*1024**2:
                    stream.write(raw);size+=len(raw)
            if kind=="solve":r=solve(p,req,on_event=flush)
            elif kind=="pareto":r=pareto(p,request=req,**options)
            elif kind=="sweep":
                recovery=options.pop("_checkpoint")
                store=CheckpointStore(recovery["root"]);id=recovery["id"]
                with store.lease(id):
                    raw=store.read(id)
                    if (raw["sha256"] if raw else None)!=recovery["expected"]:raise ValueError("checkpoint advanced before worker start")
                    config=store.config(id)
                    if config["model"]!=p.model_dump(mode="json") or config["request"]!=req.model_dump(mode="json") or config["options"]!=options:raise ValueError("checkpoint input mismatch")
                    r=sweep(p,request=req,resume=raw["payload"]["snapshot"] if raw else None,on_checkpoint=lambda s:store.write(id,s),**options)
                    r["checkpoint_id"]=id
            elif kind=="compare":r=compare(p,request=req,**options)
            elif kind=="animation":
                from .render import animate
                from .project import _checked_model_run
                import zipfile
                original=options["original_result"]
                _checked_model_run(p,original)
                directory=Path(path).with_suffix(".animation");directory.mkdir(exist_ok=False)
                marker=Path(path).with_suffix(".cancel")
                r=animate(p,original,directory/"trajectory.mp4",options["fps"],options["duration"],resolution=options["resolution"],cancelled=marker.exists)
                with zipfile.ZipFile(directory/"frames.zip","w",compression=zipfile.ZIP_STORED) as archive:
                    for member in sorted((directory/"trajectory.frames").iterdir()):
                        if marker.exists():raise RuntimeError("animation cancelled")
                        archive.write(member,member.name)
            elif kind=="sensitivity":
                from .sensitivity import rhs_sensitivity
                r=rhs_sensitivity(p,options["original_result"],options["row"],options["side"],options["delta"],request=req)
            else:raise ValueError("unknown job kind")
        json_write(path,{"result":r})
    except Exception as exc:
        json_write(path,{"error":type(exc).__name__+": "+str(exc)})

class JobManager:
    def __init__(self,checkpoint_dir=None):
        self.temp=tempfile.TemporaryDirectory(prefix="aetheropt-")
        self.checkpoints=CheckpointStore(checkpoint_dir if checkpoint_dir is not None else Path(self.temp.name)/"checkpoints")
        self.ctx=mp.get_context("spawn")
        self.jobs={};self.lock=threading.RLock()
    def submit(self,p,req,kind="solve",options=None,*,checkpoint_id=None):
        with self.lock:
            self.refresh()
            if any(j["state"]=="running" for j in self.jobs.values()):raise RuntimeError("compute worker busy")
            if len(self.jobs)>=64:raise RuntimeError("session job limit; restart local session")
            options=dict(options or {})
            if any(k.startswith("_") or k in ("resume","on_checkpoint") for k in options):raise ValueError("reserved worker option")
            wall=req.time_seconds
            if kind in ("compare","sweep","pareto"):
                values=options.get("methods") if kind=="compare" else options.get("values") if kind=="sweep" else (options.get("weights") if options.get("weights") is not None else options.get("epsilons"))
                if not isinstance(values,(list,tuple)) or not values:raise ValueError("experiment requires nonempty configurations")
                n=len(values)
                if n>(32 if kind=="compare" else 1000):raise ValueError("experiment configuration cap")
                wall=options.get("total_seconds") if options.get("total_seconds") is not None else min(3600.,req.time_seconds*n)
                if type(wall) not in (int,float) or not math.isfinite(wall) or not 0<wall<=3600:raise ValueError("invalid experiment wall limit")
                options["total_seconds"]=wall
            id=uuid.uuid4().hex;path=Path(self.temp.name)/(id+".json")
            if req.seed is None and (req.method_id in ("multistart","differential-evolution") or kind!="solve"):
                req=req.model_copy(update={"seed":secrets.randbits(64)})
            if kind=="sweep":
                if set(options)-{"parameter","values","total_evaluations","total_seconds"}:raise ValueError("unsupported sweep options")
                if options.get("parameter") not in p.parameters or any(type(v) not in (int,float) or not math.isfinite(v) for v in options["values"]):raise ValueError("invalid sweep parameter or values")
                from .experiments import _allocation
                _allocation(req,len(options["values"]),options.get("total_evaluations"),options.get("total_seconds"))
                if checkpoint_id is None:checkpoint_id=self.checkpoints.create(p,req,options)
                else:
                    config=self.checkpoints.config(checkpoint_id)
                    if config["model"]!=p.model_dump(mode="json") or config["request"]!=req.model_dump(mode="json") or config["options"]!=options:raise ValueError("resume input mismatch")
                with self.checkpoints.lease(checkpoint_id):
                    raw=self.checkpoints.read(checkpoint_id)
                options["_checkpoint"]={"root":str(self.checkpoints.root.resolve()),"id":checkpoint_id,"expected":raw["sha256"] if raw else None}
            process=self.ctx.Process(target=_worker,args=(p.model_dump(mode="json"),req.model_dump(mode="json"),kind,options or {},str(path)))
            job=dict(id=id,state="running",model=p,request=req,kind=kind,path=path,process=process,start=time.monotonic(),wall_seconds=wall,result=None,error=None,checkpoint_id=checkpoint_id)
            # Spawn inherits thread caps before importing NumPy. Restore server env immediately.
            names=("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS")
            old={k:os.environ.get(k) for k in names}
            try:
                for k in names:os.environ[k]="1"
                process.start()
            finally:
                for k,v in old.items():
                    if v is None:os.environ.pop(k,None)
                    else:os.environ[k]=v
            self.jobs[id]=job
            return id
    def resume_sweep(self,id):
        with self.lock:
            c=self.checkpoints.config(id)
            info=next(x for x in self.checkpoints.list() if x["id"]==id)
            if not info["can_resume"]:raise ValueError("checkpoint not recoverable: "+info["state"])
            p=ProblemSpec.model_validate(c["model"]);req=SolveRequest.model_validate(c["request"])
            job=self.submit(p,req,"sweep",c["options"],checkpoint_id=id)
            return job,p
    def _recover_partial(self,j):
        if j["kind"]!="sweep" or j.get("checkpoint_id") is None:return
        try:
            raw=self.checkpoints.read(j["checkpoint_id"])
            if raw is not None:
                j["result"]=dict(raw["payload"]["snapshot"],checkpoint_id=j["checkpoint_id"])
                j["error"]=(j["error"] or "")+" Durable completed children retained; in-flight allocation conservatively charged on resume."
        except (ValueError,KeyError,TypeError,OSError) as exc:j["error"]=(j["error"] or "")+" Checkpoint rejected: "+str(exc)
    def _stop(self,j,state):
        p=j["process"]
        if p.is_alive() and j["kind"]=="animation":
            j["path"].with_suffix(".cancel").touch();p.join(5)
        if p.is_alive():p.terminate();p.join(1)
        if p.is_alive():p.kill();p.join()
        else:p.join()
        j["state"]=state
        j["error"]="Worker stopped; only flushed events are retained."
        if j["kind"]=="solve":
            j["result"]=self._interrupted(j,state)
        else:self._recover_partial(j)
    def _read_events(self,j):
        path=j["path"].with_suffix(".events.jsonl")
        if not path.is_file():return []
        raw=path.read_bytes()
        if len(raw)>16*1024**2:return []
        events=[]
        for line in raw.splitlines(keepends=True):
            if not line.endswith(b"\n"):continue
            try:
                event=strict_loads(line)
                if not events or event["seq"]>events[-1]["seq"]:events.append(event)
            except (ValueError,KeyError,TypeError):continue
        return events
    def events(self,id,after=0):
        with self.lock:
            self.refresh();j=self.jobs[id]
            events=self._read_events(j)
            remaining=[e for e in events if e["seq"]>after]
            page=remaining[:1000]
            return {"events":page,"state":j["state"],"next_after":page[-1]["seq"] if page else after,"has_more":len(remaining)>len(page),"sequence_gap":any(b["seq"]!=a+1 for a,b in zip([after]+[e["seq"] for e in page],page)),"retention":"bounded flushed trace; terminal result retains selected events"}
    def _interrupted(self,j,state):
        from .solver import auto
        import scipy,numpy
        events=self._read_events(j);p=j["model"];req=j["request"];candidate=None;report=verify(p,None)
        incumbent=next((e for e in reversed(events) if e["kind"]=="incumbent"),None)
        if incumbent is not None:
            v=verify(p,incumbent["x"],req.tolerances)
            if v["state"]=="feasible":
                report=v;candidate={"x":incumbent["x"],"objective_values":v["objective_values"]}
        cap=req.max_trace_rows
        retained=events[:max(0,cap-3)]
        if events:retained.extend([events[0],events[-1]])
        if incumbent:retained.append(incumbent)
        retained=sorted({e["seq"]:e for e in retained}.values(),key=lambda e:e["seq"])
        r=dict(schema_version="1.0",run_id=j["id"],model_hash=p.model_hash,request_hash=hashlib.sha256(canonical_bytes(req.model_dump(mode="json"))).hexdigest(),method=auto(p) if req.method_id=="auto" else req.method_id,request=req.model_dump(mode="json"),provider="scipy",provider_version=scipy.__version__,termination=state,raw_status=None,raw_message=j["error"],candidate=candidate,candidate_state=report["state"],claim="feasible_only" if candidate else "none",certificate=None,bound=None,gap=None,provider_gap=None,feasibility=report,counts={"objective":None,"constraint":None,"jac":None,"iterations":None,"nodes":None},seed=req.seed,trace=retained,warnings=["Partial trace only; no inferred provider termination or optimality."],environment={"python":platform.python_version(),"numpy":numpy.__version__,"platform":platform.platform()},runtime_seconds=time.monotonic()-j["start"],count_policy="Native or interrupted counts unavailable.")
        return SolveResult.checked(r)
    def refresh(self):
        with self.lock:
            for j in self.jobs.values():
                if j["state"]!="running":continue
                p=j["process"]
                if not p.is_alive():
                    p.join()
                    if not j["path"].is_file():
                        j["state"]="failed";j["error"]="worker exited without result";self._recover_partial(j);continue
                    try:
                        if j["path"].stat().st_size>64*1024**2:raise ValueError("result size cap")
                        packet=strict_loads(j["path"].read_bytes())
                        if "error" in packet:raise ValueError(packet["error"])
                        r=packet["result"]
                        if j["kind"]=="solve":
                            from .result import ResultContract
                            ResultContract.model_validate(r)
                            if r["model_hash"]!=j["model"].model_hash:raise ValueError("model hash mismatch")
                            if r["candidate_state"]=="feasible":
                                v=verify(j["model"],r["candidate"]["x"],j["request"].tolerances)
                                if v["state"]!="feasible" or v["objective_values"]!=r["candidate"]["objective_values"]:raise ValueError("worker candidate mismatch")
                        j["result"]=r;j["state"]="finished"
                    except (ValueError,KeyError,TypeError,OSError) as exc:j["state"]="failed";j["error"]=str(exc);self._recover_partial(j)
                elif time.monotonic()-j["start"]>j["wall_seconds"]+2:self._stop(j,"time_limit")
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
