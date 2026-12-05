"""Explicit transformations and independent reference enumeration."""
from itertools import product
from fractions import Fraction
import hashlib
import math
import secrets
import time
from .model import ProblemSpec,SolveRequest,canonical_bytes,SparseRow
from .solver import solve
from .verify import verify,gap

def derive(p,change,origin):
    d=p.model_dump(mode="json");d["revision"]+=1
    d["metadata"]["aether.derivation"]={"parent_hash":p.model_hash,"kind":origin}
    change(d)
    return ProblemSpec.model_validate(d)

def relax(p):
    def edit(d):
        for v,original in zip(d["variables"],p.variables):
            v["lower"],v["upper"]=original.bounds;v["kind"]="continuous"
    return derive(p,edit,"integrality-relaxation")

def relaxation_evidence(p,incumbent,request=None):
    if incumbent["model_hash"]!=p.model_hash or incumbent["candidate_state"]!="feasible" or verify(p,incumbent["candidate"]["x"])["state"]!="feasible":raise ValueError("invalid incumbent")
    q=relax(p);r=solve(q,request or SolveRequest(method_id="highs-lp"))
    actual=verify(p,incumbent["candidate"]["x"])["objective_values"][0]
    bound=r["bound"] if r["claim"]=="numerically_certified_global" else None
    return {"parent_hash":p.model_hash,"relaxation_hash":q.model_hash,"result":r,"bound":bound,"gap":gap(actual,bound,p.objectives[0].sense)}

def enumerate_discrete(p,cap=100000):
    if len(p.objectives)!=1 or p.objectives[0].kind!="linear" or p.nonlinear_rows:raise ValueError("linear scalar required")
    if any(v.kind=="continuous" or None in v.bounds for v in p.variables):raise ValueError("finite discrete domain required")
    domains=[];size=1
    for v in p.variables:
        lo,hi=v.bounds;a,b=math.ceil(lo),math.floor(hi);size*=b-a+1
        if size>cap:raise ValueError("enumeration cap")
        domains.append(range(a,b+1))
    o=p.objectives[0];best=None;bestx=None
    for x in product(*domains):
        ok=True
        for r in p.linear_rows:
            c=r.coefficients
            value=sum((Fraction(a)*x[i] for i,a in zip(c.indices,c.data)),Fraction(0)) if isinstance(c,SparseRow) else sum((Fraction(a)*b for a,b in zip(c,x)),Fraction(0))
            if (r.lower is not None and value<Fraction(r.lower)) or (r.upper is not None and value>Fraction(r.upper)):
                ok=False;break
        if ok:
            value=sum((Fraction(a)*b for a,b in zip(o.coefficients,x)),Fraction(o.constant))
            if best is None or (value<best if o.sense=="min" else value>best):best,bestx=value,x
    return {"x":bestx,"objective":None if best is None else str(best),"enumerated":size}

def child_seed(seed,key):return int.from_bytes(hashlib.sha256(canonical_bytes([seed,key])).digest()[:8],"big")

def _allocation(req,n,total_evaluations,total_seconds):
    evaluations=req.max_evaluations*n if total_evaluations is None else total_evaluations
    seconds=req.time_seconds*n if total_seconds is None else total_seconds
    if type(evaluations) is not int or evaluations<n or not math.isfinite(seconds) or seconds<=0:raise ValueError("invalid experiment budget")
    return min(req.max_evaluations,evaluations//n),float(seconds),evaluations

def compare(p,methods,request=None,*,total_evaluations=None,total_seconds=None):
    req=request or SolveRequest()
    if not methods or len(methods)>32:raise ValueError("method count limit")
    allocated,seconds,total=_allocation(req,len(methods),total_evaluations,total_seconds)
    seed=req.seed if req.seed is not None else secrets.randbits(64)
    start=time.monotonic();runs=[];not_started=[]
    for i,m in enumerate(methods):
        remaining=seconds-(time.monotonic()-start)
        if remaining<=0:not_started.append({"index":i,"method":m,"reason":"experiment_time_limit"});continue
        q=SolveRequest.model_validate(dict(req.model_dump(mode="json"),method_id=m,seed=child_seed(seed,[i,m]),max_evaluations=allocated,time_seconds=min(req.time_seconds,remaining)))
        runs.append(solve(p,q))
    return {"kind":"compare","model_hash":p.model_hash,"model":p.model_dump(mode="json"),"runs":runs,"not_started":not_started,"seed":seed,"budget":{"allocated_per_run":allocated,"total_evaluations":total,"total_seconds":seconds,"actual_seconds":time.monotonic()-start,"native_evaluation_counts":"unavailable; fixed allocation, not zero"}}

def parameter_model(p,parameter,value):
    if parameter not in p.parameters or not math.isfinite(value):raise ValueError("unknown or invalid parameter")
    bindings=p.metadata.get("aether.parameter_bindings",{}).get(parameter,[])
    def edit(d):
        d["parameters"][parameter]=value
        for target in bindings:
            if target["kind"]=="row":
                if target["side"] not in ("lower","upper"):raise ValueError("invalid row binding")
                row=next(r for r in d["linear_rows"] if r["id"]==target["id"])
                row[target["side"]]=value
            elif target["kind"]=="objective_coefficient":
                o=next(r for r in d["objectives"] if r["id"]==target["id"])
                o["coefficients"][target["index"]]=value
            else:raise ValueError("unsupported parameter binding")
    return derive(p,edit,"parameter-substitution")

def sweep(p,parameter,values,request=None,**options):
    r=sweep_grid(p,{parameter:list(values)},request,**options)
    r["parameter"]=parameter
    for child in r["runs"]:child["coordinate"]=child["coordinates"][parameter]
    return r

def sweep_grid(p,axes,request=None,*,total_evaluations=None,total_seconds=None,resume=None):
    """Ordered one/two-dimensional grid, allocated per-child budgets and explicit resume."""
    from .result import ResultContract
    req=request or SolveRequest()
    if not 1<=len(axes)<=2 or any(k not in p.parameters for k in axes):raise ValueError("one or two declared parameter axes required")
    names=list(axes);values=[list(axes[k]) for k in names]
    size=math.prod(map(len,values))
    if not 1<=size<=1000 or any(not all(math.isfinite(float(x)) for x in v) for v in values):raise ValueError("invalid sweep grid")
    allocated,seconds,total=_allocation(req,size,total_evaluations,total_seconds)
    seed=req.seed if req.seed is not None else (resume.get("seed") if resume is not None else secrets.randbits(64))
    if type(seed) is not int or not 0<=seed<2**64:raise ValueError("invalid experiment seed")
    identity={"parent_hash":p.model_hash,"axes":[[k,v] for k,v in zip(names,values)],"request":req.model_dump(mode="json"),"seed":seed,"total_evaluations":total,"total_seconds":seconds}
    experiment_hash=hashlib.sha256(canonical_bytes(identity)).hexdigest()
    prior={}
    if resume is not None:
        if resume.get("experiment_hash")!=experiment_hash:raise ValueError("resume experiment identity mismatch")
        prior={x["index"]:x for x in resume.get("runs",[])}
    prior_seconds=0.;charged=0
    if resume is not None:
        prior_seconds=float(resume["budget"]["actual_seconds"])
        if not math.isfinite(prior_seconds) or prior_seconds<0:raise ValueError("invalid cumulative time")
        for item in prior.values():
            for attempt in [*item.get("previous_attempts",[]),item]:
                old=attempt.get("result")
                if old is not None:
                    ResultContract.model_validate(old)
                    expected=hashlib.sha256(canonical_bytes({"model":attempt["model"],"result":old})).hexdigest()
                    if expected!=attempt.get("manifest_sha256"):raise ValueError("resume attempt hash mismatch")
                    count=old["counts"].get("objective")
                    charged+=old["request"]["max_evaluations"] if count is None else count
        if charged>total:raise ValueError("resume exceeds experiment budget")
    start=time.monotonic();runs=[]
    for i,coords in enumerate(product(*values)):
        coordinates=dict(zip(names,coords));q=p
        for name,value in coordinates.items():q=parameter_model(q,name,float(value))
        previous=prior.get(i)
        if previous is not None and previous.get("result") is not None:
            old=previous["result"];manifest=previous.get("manifest_sha256")
            expected=hashlib.sha256(canonical_bytes({"model":previous["model"],"result":old})).hexdigest()
            if manifest!=expected or old.get("model_hash")!=q.model_hash:raise ValueError("resume child identity/hash mismatch")
            ResultContract.model_validate(old)
            if old["termination"]=="completed" and old["candidate_state"]=="feasible":
                v=verify(q,old["candidate"]["x"],SolveRequest.model_validate(old["request"]).tolerances)
                if v["state"]!="feasible" or v["objective_values"]!=old["candidate"]["objective_values"]:raise ValueError("resume candidate invalid")
                runs.append(dict(previous,reused=True));continue
        remaining=seconds-prior_seconds-(time.monotonic()-start)
        child_budget=min(allocated,total-charged)
        if remaining<=0 or child_budget<=0:
            record={"index":i,"coordinates":coordinates,"model":q.model_dump(mode="json"),"result":None,"state":"not_started_budget"}
            if previous is not None:record["previous_attempts"]=[*previous.get("previous_attempts",[]),{k:v for k,v in previous.items() if k!="previous_attempts"}]
            runs.append(record);continue
        child=req.model_copy(update={"seed":child_seed(seed,["sweep",i,coordinates]),"max_evaluations":child_budget,"time_seconds":min(req.time_seconds,remaining)})
        r=solve(q,child)
        count=r["counts"].get("objective");charged+=child_budget if count is None else count
        record={"index":i,"coordinates":coordinates,"model":q.model_dump(mode="json"),"result":r,"state":"executed","reused":False}
        record["manifest_sha256"]=hashlib.sha256(canonical_bytes({"model":record["model"],"result":r})).hexdigest()
        if previous is not None:record["previous_attempts"]=[*previous.get("previous_attempts",[]),{k:v for k,v in previous.items() if k!="previous_attempts"}]
        runs.append(record)
    status={}
    for x in runs:
        k=x["result"]["termination"] if x.get("result") is not None else x["state"]
        status[k]=status.get(k,0)+1
    return {"kind":"sweep","parent_hash":p.model_hash,"experiment_hash":experiment_hash,"seed":seed,"axes":identity["axes"],"runs":runs,"status_histogram":status,"feasible_count":sum(x.get("result") is not None and x["result"]["candidate_state"]=="feasible" for x in runs),"budget":{"allocated_per_run":allocated,"total_evaluations":total,"total_seconds":seconds,"actual_seconds":prior_seconds+time.monotonic()-start,"charged_evaluations":charged,"native_evaluation_counts":"unavailable; allocated budget charged, not zero"}}

def nondominated(points,senses):
    if not senses or any(s not in ("min","max") for s in senses):raise ValueError("invalid objective sense")
    normalized=[]
    for p in points:
        if len(p)!=len(senses) or not all(math.isfinite(x) for x in p):raise ValueError("invalid objective vector")
        normalized.append(tuple(x if s=="min" else -x for x,s in zip(p,senses)))
    return [i for i,a in enumerate(normalized) if a not in normalized[:i] and not any(b!=a and all(x<=y for x,y in zip(b,a)) for b in normalized)]

def pareto(p,weights=None,scales=None,epsilons=None,request=None,*,total_evaluations=None,total_seconds=None):
    if len(p.objectives)!=2 or any(o.kind!="linear" for o in p.objectives) or p.nonlinear_rows or any(v.kind!="continuous" for v in p.variables):raise ValueError("continuous linear biobjective model required")
    req=request or SolveRequest(method_id="highs-lp")
    if req.method_id not in ("auto","highs-lp"):raise ValueError("LP method required")
    a,b=p.objectives
    if (weights is None)==(epsilons is None):raise ValueError("choose weights or epsilon constraints")
    points=[]
    if weights is not None:
        if scales is None or len(scales)!=2 or not all(math.isfinite(s) and s>0 for s in scales):raise ValueError("explicit positive objective scales required")
        configs=list(weights)
    else:configs=list(epsilons)
    if not configs or len(configs)>1000:raise ValueError("trade-off size")
    allocated,seconds,total=_allocation(req,len(configs),total_evaluations,total_seconds)
    started=time.monotonic();charged=0;seed=req.seed if req.seed is not None else secrets.randbits(64)
    for i,config in enumerate(configs):
        def edit(d):
            if weights is not None:
                w=config
                if len(w)!=2 or not all(math.isfinite(x) and x>=0 for x in w) or abs(sum(w)-1)>1e-12:raise ValueError("invalid weights")
                factors=[w[i]*(1 if o.sense=="min" else -1)/scales[i] for i,o in enumerate((a,b))]
                d["objectives"]=[dict(id="scalarized",sense="min",kind="linear",coefficients=[factors[0]*x+factors[1]*y for x,y in zip(a.coefficients,b.coefficients)],constant=factors[0]*a.constant+factors[1]*b.constant)]
            else:
                if not math.isfinite(config):raise ValueError("invalid epsilon")
                d["objectives"]=[a.model_dump(mode="json")]
                rowid="pareto-epsilon"
                while any(r["id"]==rowid for r in d["linear_rows"]):rowid+="x"
                d["linear_rows"].append(dict(id=rowid,coefficients=list(b.coefficients),lower=config-b.constant if b.sense=="max" else None,upper=config-b.constant if b.sense=="min" else None,unit=b.unit))
        q=derive(p,edit,"weighted" if weights is not None else "epsilon")
        remaining=seconds-(time.monotonic()-started)
        child_seed_value=child_seed(seed,["pareto",i,config])
        if remaining<=0 or charged>=total:
            points.append({"configuration":config,"model_hash":q.model_hash,"state":"not_started_budget","seed":child_seed_value,"result":None,"original_feasibility":verify(p,None)});continue
        child=req.model_copy(update={"seed":child_seed_value,"max_evaluations":min(allocated,total-charged),"time_seconds":min(req.time_seconds,remaining)})
        r=solve(q,child)
        count=r["counts"].get("objective");charged+=child.max_evaluations if count is None else count
        report=verify(p,r["candidate"]["x"],req.tolerances) if r["candidate_state"]=="feasible" else verify(p,None)
        points.append({"configuration":config,"model_hash":q.model_hash,"model":q.model_dump(mode="json"),"state":"executed","seed":child_seed_value,"result":r,"original_feasibility":report})
    feasible=[i for i,v in enumerate(points) if v["original_feasibility"]["state"]=="feasible"]
    indices=nondominated([points[i]["original_feasibility"]["objective_values"] for i in feasible],[a.sense,b.sense])
    duplicates={}
    for i in feasible:
        key=tuple(points[i]["original_feasibility"]["objective_values"]);duplicates.setdefault(key,[]).append(i)
    return {"kind":"pareto","model_hash":p.model_hash,"points":points,"duplicate_groups":[v for v in duplicates.values() if len(v)>1],"nondominated":[feasible[i] for i in indices],"normalization_scales":scales,"objective_senses":[a.sense,b.sense],"seed":seed,"budget":{"allocated_per_run":allocated,"total_evaluations":total,"charged_evaluations":charged,"total_seconds":seconds,"actual_seconds":time.monotonic()-started},"limitations":"Nondominated among observed feasible candidates only; weighted sums may miss unsupported points, zero-weight ties may be weakly efficient; not global coverage."}
