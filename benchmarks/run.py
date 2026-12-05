"""Measured, synthetic benchmark cases; no unmeasured speed claims."""
import argparse
import csv
import json
import math
import os
import platform
from pathlib import Path
import statistics
import subprocess
import sys
import time
for name in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):os.environ[name]="1"
import numpy as np
import scipy
from scipy import optimize
from threadpoolctl import threadpool_info,threadpool_limits
from aetheroptimization import ProblemSpec,SolveRequest,solve
from aetheroptimization.gallery import load_example
from aetheroptimization.canonical import split_rows
from aetheroptimization.experiments import sweep
from aetheroptimization.render import figure_bytes

def sparse_case(n=10000):
    return ProblemSpec.model_validate(dict(schema_version="1.0",id="sparse-pairs",revision=1,title="Independent pair covering",variables=[dict(id="x"+str(i),name="x"+str(i),kind="continuous",lower=0,upper=1) for i in range(n)],objectives=[dict(id="f",sense="min",kind="linear",coefficients=[1]*n)],linear_rows=[dict(id="pair"+str(i),coefficients=dict(indices=[2*i,2*i+1],data=[1,1]),lower=1,upper=None) for i in range(n//2)]))

def knapsack():
    rng=np.random.default_rng(42);n=100;weights=rng.integers(1,21,n).tolist();profits=rng.integers(1,51,n).tolist();cap=sum(weights)//3
    dp=[0]*(cap+1)
    for w,v in zip(weights,profits):
        for j in range(cap,w-1,-1):dp[j]=max(dp[j],dp[j-w]+v)
    p=ProblemSpec.model_validate(dict(schema_version="1.0",id="knapsack100",revision=1,title="Seeded binary knapsack",variables=[dict(id="x"+str(i),name="x"+str(i),kind="binary",lower=0,upper=1) for i in range(n)],objectives=[dict(id="profit",sense="max",kind="linear",coefficients=profits)],linear_rows=[dict(id="capacity",coefficients=weights,lower=None,upper=cap)]))
    return p,dp[-1]
def rss():
    try:
        import resource
        x=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return int(x*(1 if sys.platform=="darwin" else 1024))
    except ImportError:
        try:
            import psutil
            m=psutil.Process().memory_info()
            return getattr(m,"peak_wset",m.rss)
        except ImportError:return None

def measure(name,fn,check,reps,rows):
    fn() # warmup, never included in measured sample
    for i in range(reps):
        begin=time.perf_counter();cpu=time.process_time();error=None
        try:
            value=fn();ok,diagnostics=check(value)
        except Exception as exc:
            ok=False;diagnostics={};error=type(exc).__name__+": "+str(exc)
        rows.append(dict(workload=name,repetition=i,wall_seconds=time.perf_counter()-begin,cpu_seconds=time.process_time()-cpu,process_peak_rss_bytes=rss(),correct=bool(ok),error=error,diagnostics=diagnostics))

def check_solve(expected,tol=1e-7):
    def check(r):
        value=r["candidate"]["objective_values"][0] if r["candidate_state"]=="feasible" else None
        return value is not None and abs(value-expected)<=tol*max(1,abs(expected)),dict(objective=value,termination=r["termination"],raw_message=r["raw_message"],claim=r["claim"],counts=r["counts"],gap=r["gap"],iteration_budget=r["request"]["max_iterations"],time_budget=r["request"]["time_seconds"])
    return check

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--output",type=Path,required=True);parser.add_argument("--repetitions",type=int,default=5);parser.add_argument("--small",action="store_true");a=parser.parse_args()
    if a.repetitions<5:raise ValueError("at least five measured repetitions")
    a.output.mkdir(parents=True,exist_ok=False);rows=[]
    with threadpool_limits(limits=1):
        p=sparse_case(100 if a.small else 10000);q=SolveRequest(method_id="highs-lp",time_seconds=15,max_iterations=2*len(p.variables))
        expected=len(p.variables)//2
        measure("sparse-lp-sdk",lambda:solve(p,q),check_solve(expected),a.repetitions,rows)
        def direct():
            A,b,E,e,_,_=split_rows(p)
            return optimize.linprog(np.asarray(p.objectives[0].coefficients),A_ub=A,b_ub=b,bounds=[v.bounds for v in p.variables],method="highs",options={"time_limit":q.time_seconds,"maxiter":q.max_iterations})
        measure("sparse-lp-direct-scipy-with-canonicalization",direct,lambda r:(r.success and abs(r.fun-expected)<1e-6,dict(status=int(r.status),message=str(r.message),iterations=int(r.nit),objective=float(r.fun) if r.fun is not None else None,iteration_budget=q.max_iterations,time_budget=q.time_seconds)),a.repetitions,rows)
        p,k=knapsack();measure("binary-knapsack-sdk",lambda:solve(p,SolveRequest(method_id="highs-milp",time_seconds=10,max_iterations=100000)),check_solve(k),a.repetitions,rows)
        p=load_example("F08-rosenbrock");measure("rosenbrock-sdk",lambda:solve(p,SolveRequest(method_id="bfgs")),check_solve(0,1e-8),a.repetitions,rows)
        p=load_example("F13-rastrigin");measure("rastrigin-seed42",lambda:solve(p,SolveRequest(method_id="differential-evolution",seed=42,max_evaluations=4000,max_iterations=199)),lambda r:(r["candidate_state"]=="feasible" and r["candidate"]["objective_values"][0]<=1 and r["counts"]["objective"]<=4000,dict(counts=r["counts"],candidate=r["candidate"],termination=r["termination"])),a.repetitions,rows)
        p=load_example("F15-capacity");values=[1,2,3,4,5]*5
        measure("sweep-25",lambda:sweep(p,"capacity",values),lambda r:([x["result"]["candidate"]["objective_values"][0] for x in r["runs"]]==[3,6,8,10,12]*5,dict(feasible=r["feasible_count"])),a.repetitions,rows)
        p=load_example("F01-production");r=solve(p)
        measure("landscape-200x200-svg",lambda:figure_bytes(p,r,"landscape","svg",samples=200),lambda v:(len(v[0])>100 and v[1]["render_evaluations"]==40000,dict(bytes=len(v[0]))),a.repetitions,rows)
        env=dict(platform=platform.platform(),processor=platform.processor(),machine=platform.machine(),logical_cpus=os.cpu_count(),python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,threadpools=threadpool_info(),commit=os.environ.get("GITHUB_SHA"),rss_policy="process lifetime peak; not incremental per-workload",baseline_scope="direct SciPy includes row canonicalization, excludes SDK model validation and evidence")
    summaries=[]
    for name in sorted({r["workload"] for r in rows}):
        rr=[r for r in rows if r["workload"]==name];samples=sorted(r["wall_seconds"] for r in rr)
        summaries.append(dict(workload=name,n=len(rr),median_seconds=statistics.median(samples),p95_seconds=samples[math.ceil(.95*len(samples))-1],failures=sum(not r["correct"] for r in rr)))
    (a.output/"benchmark.json").write_text(json.dumps(dict(environment=env,rows=rows,summaries=summaries),indent=2,allow_nan=False),encoding="utf-8")
    with (a.output/"benchmark.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(summaries[0]));w.writeheader();w.writerows(summaries)
    print(json.dumps(summaries,indent=2))
    for row in rows:
        if not row["correct"]:print(json.dumps(row,allow_nan=False))
    if any(not r["correct"] for r in rows):raise SystemExit(1)
if __name__=="__main__":main()
