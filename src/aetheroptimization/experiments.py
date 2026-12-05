"""Explicit transformations and independent reference enumeration."""
from itertools import product
from fractions import Fraction
import hashlib
import math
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
    bound=r["bound"] if r["claim"]=="numerically_certified_global" else None
    return {"parent_hash":p.model_hash,"relaxation_hash":q.model_hash,"result":r,"bound":bound,"gap":gap(incumbent["candidate"]["objective_values"][0],bound,p.objectives[0].sense)}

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

def compare(p,methods,request=None):
    req=request or SolveRequest()
    if not methods or len(methods)>32:raise ValueError("method count limit")
    runs=[]
    for i,m in enumerate(methods):
        q=req.model_copy(update={"method_id":m,"seed":child_seed(req.seed,[i,m]) if req.seed is not None else None})
        runs.append(solve(p,q))
    return {"kind":"compare","model_hash":p.model_hash,"runs":runs}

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

def sweep(p,parameter,values,request=None):
    req=request or SolveRequest();values=list(values)
    if not values or len(values)>1000:raise ValueError("sweep size")
    runs=[]
    for i,value in enumerate(values):
        q=parameter_model(p,parameter,float(value))
        r=solve(q,req.model_copy(update={"seed":child_seed(req.seed,i) if req.seed is not None else None}))
        runs.append({"coordinate":value,"model":q.model_dump(mode="json"),"result":r})
    return {"kind":"sweep","parent_hash":p.model_hash,"parameter":parameter,"runs":runs,"feasible_count":sum(x["result"]["candidate_state"]=="feasible" for x in runs)}

def nondominated(points,senses):
    normalized=[]
    for p in points:
        if len(p)!=len(senses) or not all(math.isfinite(x) for x in p):raise ValueError("invalid objective vector")
        normalized.append(tuple(x if s=="min" else -x for x,s in zip(p,senses)))
    return [i for i,a in enumerate(normalized) if a not in normalized[:i] and not any(b!=a and all(x<=y for x,y in zip(b,a)) for b in normalized)]

def pareto(p,weights=None,scales=None,epsilons=None,request=None):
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
    for config in configs:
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
        q=derive(p,edit,"weighted" if weights is not None else "epsilon");r=solve(q,req)
        report=verify(p,r["candidate"]["x"],req.tolerances) if r["candidate_state"]=="feasible" else verify(p,None)
        points.append({"configuration":config,"result":r,"original_feasibility":report})
    feasible=[i for i,v in enumerate(points) if v["original_feasibility"]["state"]=="feasible"]
    indices=nondominated([points[i]["original_feasibility"]["objective_values"] for i in feasible],[a.sense,b.sense])
    return {"kind":"pareto","model_hash":p.model_hash,"points":points,"nondominated":[feasible[i] for i in indices],"limitations":"Nondominated among observed feasible candidates only; not global coverage."}
