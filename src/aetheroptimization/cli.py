import argparse
import platform
import json
from pathlib import Path
import shutil
import sys
from .model import ProblemSpec,SolveRequest,canonical_bytes
from .solver import solve,capabilities
from .experiments import compare,sweep,sweep_grid,pareto
from .gallery import examples,load_example
from .project import save_run,load_run,export_exchange,import_exchange,json_write,_checked_model_run

def main(argv=None):
    parser=argparse.ArgumentParser(prog="aetheropt")
    sub=parser.add_subparsers(dest="command",required=True)
    d=sub.add_parser("doctor");d.add_argument("--json",action="store_true")
    x=sub.add_parser("examples");x.add_argument("action",choices=["list","copy"]);x.add_argument("id",nargs="?");x.add_argument("path",nargs="?")
    v=sub.add_parser("validate");v.add_argument("model")
    for cmd in ("solve","compare","sweep","pareto","replay"):
        q=sub.add_parser(cmd);q.add_argument("model");q.add_argument("--output",required=True);q.add_argument("--method",default="auto");q.add_argument("--seed",type=int);q.add_argument("--max-evaluations",type=int,default=10000);q.add_argument("--max-iterations",type=int,default=1000);q.add_argument("--max-constraint-evaluations",type=int,default=1000000);q.add_argument("--options",default="{}");q.add_argument("--time-limit",type=float,default=30);q.add_argument("--json",action="store_true")
        q.add_argument("--allow-no-candidate",action="store_true");q.add_argument("--require-claim",choices=["numerical-global","feasible","solver-reported"])
        if cmd in ("compare","sweep","pareto"):
            q.add_argument("--total-evaluations",type=int);q.add_argument("--total-seconds",type=float)
        if cmd=="compare":q.add_argument("--methods",required=True)
        if cmd=="sweep":
            q.add_argument("--parameter");q.add_argument("--values");q.add_argument("--axes");q.add_argument("--resume")
        if cmd=="pareto":
            g=q.add_mutually_exclusive_group(required=True);g.add_argument("--epsilons");g.add_argument("--weights")
            q.add_argument("--scales")
    audit=sub.add_parser("audit");audit.add_argument("model");audit.add_argument("--point",required=True)
    pub=sub.add_parser("publish");pub.add_argument("run");pub.add_argument("--output",required=True)
    e=sub.add_parser("exchange");e.add_argument("action",choices=["export","import"]);e.add_argument("run");e.add_argument("--output",required=True)
    s=sub.add_parser("serve");s.add_argument("--host",choices=["127.0.0.1"],default="127.0.0.1");s.add_argument("--port",type=int,default=8767);s.add_argument("--checkpoint-dir")
    for cmd in ("render","animate"):
        r=sub.add_parser(cmd);r.add_argument("run");r.add_argument("--output",required=True);r.add_argument("--child",type=int,default=0)
        if cmd=="render":r.add_argument("--plot",choices=["convergence","feasible-region","landscape","solution"],default="convergence");r.add_argument("--format",choices=["svg","png"],default="svg")
        if cmd=="render":r.add_argument("--axes");r.add_argument("--fixed")
        else:r.add_argument("--fps",type=int,default=30);r.add_argument("--duration",type=float,default=6);r.add_argument("--resolution",choices=["720p","1080p"],default="720p")
    a=parser.parse_args(argv)
    def selected_run(path,index):
        if Path(path).is_dir():return load_run(path)
        from .model import strict_loads
        if index<0:raise ValueError("child index must be nonnegative")
        packet=strict_loads(Path(path).read_bytes())
        kind=packet.get("kind")
        if kind=="compare":model=packet["model"];result=packet["runs"][index]
        elif kind=="sweep":entry=packet["runs"][index];model=entry["model"];result=entry["result"]
        elif kind=="pareto":entry=packet["points"][index];model=entry["model"];result=entry["result"]
        else:raise ValueError("expected run directory or experiment JSON")
        if result is None:raise ValueError("selected child has no recorded result")
        return _checked_model_run(ProblemSpec.model_validate(model),result)
    def emit(x):print(canonical_bytes(x).decode())
    try:
        if a.command=="doctor":
            emit(dict(python=platform.python_version(),platform=platform.platform(),capabilities=capabilities(),ffmpeg=shutil.which("ffmpeg"),ffprobe=shutil.which("ffprobe")));return 0
        if a.command=="examples":
            if a.action=="list":emit(examples())
            else:json_write(a.path,load_example(a.id).model_dump(mode="json"))
            return 0
        if a.command=="validate":
            p=ProblemSpec.load(a.model);emit(dict(model_hash=p.model_hash,methods=capabilities(p)));return 0
        if a.command=="serve":
            import uvicorn
            from .web import create_app
            uvicorn.run(create_app(a.port,a.checkpoint_dir),host=a.host,port=a.port);return 0
        if a.command in ("render","animate"):
            from .render import render,animate
            p,r=selected_run(a.run,a.child);emit(render(p,r,a.output,a.plot,a.format,axes=a.axes.split(",") if a.axes else None,fixed=json.loads(a.fixed) if a.fixed else None) if a.command=="render" else animate(p,r,a.output,a.fps,a.duration,resolution=a.resolution));return 0
        if a.command=="audit":
            from .audit import derivative_audit
            emit(derivative_audit(ProblemSpec.load(a.model),json.loads(a.point)));return 0
        if a.command=="publish":
            from .publication import publication_data
            p,r=load_run(a.run);emit(publication_data(p,r,a.output));return 0
        if a.command=="exchange":
            if a.action=="import":
                p,r=import_exchange(a.run);emit(save_run(a.output,p,r))
            else:
                p,r=load_run(a.run);emit(export_exchange(a.output,p,r))
            return 0
        if a.command=="replay":
            p,old=load_run(a.model);req=SolveRequest.model_validate(old["request"])
        else:
            p=ProblemSpec.load(a.model);req=SolveRequest(method_id=a.method,seed=a.seed,max_evaluations=a.max_evaluations,max_iterations=a.max_iterations,time_seconds=a.time_limit,max_constraint_evaluations=a.max_constraint_evaluations,options=json.loads(a.options))
        if a.command in ("solve","replay"):
            r=solve(p,req);save_run(a.output,p,r);emit(r)
            if r["termination"] in ("unsupported","backend_unavailable"):return 3
            if r["termination"]=="invalid_model":return 2
            if r["termination"]=="backend_error":return 6
            if a.require_claim=="numerical-global" and r["claim"]!="numerically_certified_global":return 4
            if a.require_claim=="solver-reported" and r["claim"]!="solver_reported_optimum":return 4
            if r["candidate_state"]=="feasible":return 0
            if a.allow_no_candidate and a.require_claim is None:return 0
            return 5 if r["termination"] in ("cancelled","iteration_limit","evaluation_limit","time_limit") else 4
        budget=dict(total_evaluations=a.total_evaluations,total_seconds=a.total_seconds)
        if a.command=="compare":r=compare(p,a.methods.split(","),req,**budget)
        elif a.command=="sweep":
            from .model import strict_loads
            resume=strict_loads(Path(a.resume).read_bytes()) if a.resume else None
            if a.axes:
                if a.parameter or a.values:raise ValueError("choose axes JSON or parameter/values")
                r=sweep_grid(p,strict_loads(a.axes),req,resume=resume,**budget)
            else:
                if not a.parameter or not a.values:raise ValueError("parameter and values required")
                r=sweep(p,a.parameter,[float(x) for x in a.values.split(",")],req,resume=resume,**budget)
        else:
            r=pareto(p,epsilons=[float(x) for x in a.epsilons.split(",")] if a.epsilons else None,weights=json.loads(a.weights) if a.weights else None,scales=json.loads(a.scales) if a.scales else None,request=req,**budget)
        json_write(a.output,r);emit(r);return 0
    except (ValueError,TypeError,KeyError,IndexError) as exc:
        print(str(exc),file=sys.stderr);return 2
    except (OSError,ImportError) as exc:
        print(str(exc),file=sys.stderr);return 6
if __name__=="__main__":raise SystemExit(main())
