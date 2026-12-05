"""Public numerical adapter service; never infer feasibility from termination."""
from __future__ import annotations
import ast
import hashlib
import math
import platform
import secrets
import time
import uuid
import numpy as np
import scipy
from scipy import optimize
from .model import ProblemSpec,SolveRequest,canonical_bytes,METHOD_OPTIONS
from .canonical import split_rows,affine_matrix,numeric_bounds
from .evaluation import Evaluator,gradient,row_value
from .expression import DomainError
from .verify import verify,gap
from .certificates import lp_dual,qp_certificate,nonlinear_stationarity
from .result import SolveResult

METHODS=("highs-lp","highs-milp","scalar-bounded","bfgs","lbfgsb","slsqp","qp-small","multistart","differential-evolution")
class BudgetExceeded(Exception):
    pass

def capabilities(model=None):
    if model is None:
        return {m:{"available":True,"provider":"scipy "+scipy.__version__,"options":METHOD_OPTIONS.get(m,{})} for m in METHODS}
    return {m:{"available":compatible(model,m) is None,"reason":compatible(model,m),"options":METHOD_OPTIONS.get(m,{})} for m in METHODS}

def compatible(p,m):
    if m not in METHODS: return "unknown method"
    if len(p.objectives)!=1: return "scalar objective required"
    o=p.objectives[0]; discrete=any(v.kind!="continuous" for v in p.variables)
    constraints=bool(p.linear_rows or p.nonlinear_rows)
    box=all(v.bounds[0] is not None and v.bounds[1] is not None for v in p.variables)
    if m=="highs-lp":
        return None if o.kind=="linear" and not discrete and not p.nonlinear_rows else "continuous linear model required"
    if m=="highs-milp":
        return None if o.kind=="linear" and not p.nonlinear_rows else "linear objective and constraints required"
    if discrete: return "continuous model required"
    if m in ("bfgs","lbfgsb","scalar-bounded","multistart","differential-evolution") and constraints: return "method does not accept row constraints"
    if m=="bfgs" and any(v.lower is not None or v.upper is not None for v in p.variables): return "BFGS does not accept bounds"
    if m in ("scalar-bounded","multistart","differential-evolution") and not box: return "finite box required"
    if m=="scalar-bounded" and len(p.variables)!=1: return "one variable required"
    if m in ("slsqp","qp-small") and len(p.linear_rows)+len(p.nonlinear_rows)>1024:return "small constrained adapter row cap"
    if m=="qp-small":
        if o.kind!="quadratic" or p.nonlinear_rows: return "affine constrained quadratic required"
        s=1 if o.sense=="min" else -1
        if np.linalg.eigvalsh(s*np.asarray(o.matrix))[0]<0: return "normalized objective is not verified PSD"
    if m in ("bfgs","lbfgsb","slsqp","qp-small") and any(any(isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=="abs" for node in ast.walk(ast.parse(expr,mode="eval"))) for expr in [o.expression or "0"]+[r.expression for r in p.nonlinear_rows]):
        return "abs is not supported by smooth methods"
    return None

def auto(p):
    for m in ("highs-lp","highs-milp","qp-small","bfgs","lbfgsb","slsqp"):
        if compatible(p,m) is None: return m
    return "unsupported"

def _finite(value):
    try:
        f=float(value)
        return f if math.isfinite(f) else None
    except (TypeError,ValueError): return None

def _status(result,linear=False):
    if linear:
        if "infeasible or unbounded" in str(result.message).lower() or "unbounded or infeasible" in str(result.message).lower(): return "infeasible_or_unbounded"
        return {0:"completed",1:"time_limit" if "time" in str(result.message).lower() else "iteration_limit",2:"infeasible_reported",3:"unbounded_reported",4:"numerical_error"}.get(result.status,"backend_error")
    if result.success: return "completed"
    msg=str(result.message).lower()
    if "maximum number" in msg or "iteration limit" in msg or "iterations reached" in msg: return "iteration_limit"
    return "numerical_error"

def solve(problem,request=None,*,on_event=None):
    if not isinstance(problem,ProblemSpec):
        problem=ProblemSpec.model_validate(problem)
    p=problem.snapshot()
    req=request or SolveRequest()
    req=SolveRequest.model_validate(req.model_dump(mode="json") if isinstance(req,SolveRequest) else req)
    start=time.monotonic(); method=auto(p) if req.method_id=="auto" else req.method_id
    seed=req.seed if req.seed is not None else (secrets.randbits(64) if method in ("multistart","differential-evolution") else None)
    if seed!=req.seed: req=req.model_copy(update={"seed":seed})
    out=dict(schema_version="1.0",run_id=uuid.uuid4().hex,model_hash=p.model_hash,request_hash=hashlib.sha256(canonical_bytes(req.model_dump(mode="json"))).hexdigest(),method=method,request=req.model_dump(mode="json"),provider="scipy",provider_version=scipy.__version__,termination="unsupported",raw_status=None,raw_message="",candidate=None,candidate_state="absent",claim="none",certificate=None,bound=None,gap=None,provider_gap=None,feasibility=verify(p,None),counts=dict(objective=None,constraint=None,jac=None,hess=None,iterations=None,nodes=None,verification_objective=0,verification_constraint=0),seed=seed,trace=[],warnings=[],environment=dict(python=platform.python_version(),numpy=np.__version__,platform=platform.platform()))
    def finish():
        out["count_policy"]="objective counts adapter-owned solver and diagnostic evaluations; final original-model verification is separately counted; native provider evaluation counts are unavailable."
        out["runtime_seconds"]=time.monotonic()-start
        return SolveResult.checked(out)
    reason=compatible(p,method)
    if reason:
        out["raw_message"]=reason; return finish()
    o=p.objectives[0]; s=1 if o.sense=="min" else -1
    lo,hi=numeric_bounds(p); n=len(lo)
    ev=Evaluator(p); best=None; bestval=np.inf; best_report=None; seq=0
    trace=out["trace"];best_event=None;last_value=None;last_x=None;trace_bytes=0;last_event=None;local_eval_ceiling=req.max_evaluations
    def event(kind,x=None,value=None):
        nonlocal seq,best_event,trace_bytes,last_event
        seq+=1
        coords=None if x is None else np.asarray(x,dtype=float)
        v=dict(seq=seq,elapsed=time.monotonic()-start,kind=kind,x=None if coords is None or not np.all(np.isfinite(coords)) else coords.tolist(),objective=_finite(value),provenance="adapter")
        last_event=v
        if kind=="incumbent":best_event=v
        size=len(canonical_bytes(v))
        if len(trace)<req.max_trace_rows and trace_bytes+size<=8*1024**2:
            trace.append(v);trace_bytes+=size
        # Keep the first recorded events; mandatory best/last are reconciled at finish.
        if on_event is not None:
            import copy
            on_event(copy.deepcopy(v))
    def budget():
        if time.monotonic()-start>=req.time_seconds: raise BudgetExceeded("time_limit")
        if out["counts"]["objective"] is not None and out["counts"]["objective"]>=local_eval_ceiling: raise BudgetExceeded("evaluation_limit")
    def constraint_budget():
        if time.monotonic()-start>=req.time_seconds:raise BudgetExceeded("time_limit")
        if out["counts"]["constraint"]>=req.max_constraint_evaluations:
            out["warnings"].append("Explicit nonlinear constraint evaluation budget reached.")
            raise BudgetExceeded("evaluation_limit")
        out["counts"]["constraint"]+=1
    def checked_candidate(x):
        out["counts"]["verification_objective"]+=len(p.objectives)
        out["counts"]["verification_constraint"]+=len(p.linear_rows)+len(p.nonlinear_rows)
        return verify(p,x,req.tolerances)
    def record(x,report=None):
        nonlocal best,bestval,best_report
        report=checked_candidate(x) if report is None else report
        if report["state"]=="feasible":
            value=s*report["objective_values"][0]
            if value<bestval:
                best=np.asarray(x).copy(); bestval=value; best_report=report
                event("incumbent",best,s*value)
    def objective(x):
        nonlocal last_value,last_x
        budget(); out["counts"]["objective"]+=1
        # One original objective evaluation for each counted solver call.
        report=verify(p,x,req.tolerances)
        out["counts"]["verification_constraint"]+=len(p.linear_rows)+len(p.nonlinear_rows)
        if report["objective_values"] is None:
            event("invalid_evaluation",x); raise DomainError(report.get("error","invalid trial"))
        val=report["objective_values"][0]
        last_x=np.asarray(x).copy();last_value=val
        event("evaluation",x,val)
        record(x,report)
        return s*val
    def jac(x):
        out["counts"]["jac"]+=1
        budget()
        if o.kind=="linear": return s*np.asarray(o.coefficients)
        if o.kind=="quadratic": return s*(np.asarray(o.matrix)@x+np.asarray(o.coefficients))
        return gradient(p,x,objective)
    def callback(x,*args):
        event("accepted_iterate",x,last_value if last_x is not None and np.array_equal(x,last_x) else None)
        if time.monotonic()-start>=req.time_seconds: raise BudgetExceeded("time_limit")
    result=None; rawx=None
    try:
        if method in ("highs-lp","highs-milp"):
            magnitude=[abs(v) for v in o.coefficients if v!=0]
            for row in p.linear_rows:
                c=row.coefficients
                magnitude.extend(abs(v) for v in (c.data if hasattr(c,"indices") else c) if v!=0)
            if magnitude and (max(magnitude)>1e12 or min(magnitude)<1e-9 or max(magnitude)/min(magnitude)>1e12):
                out["warnings"].append("Coefficient dynamic range / magnitude may be ill-conditioned; numerical certificates are conditional on original-coordinate checks.")
        if method=="highs-lp":
            A,b,E,e,_,_=split_rows(p)
            result=optimize.linprog(s*np.asarray(o.coefficients),A_ub=A if A.shape[0] else None,b_ub=b if len(b) else None,A_eq=E if E.shape[0] else None,b_eq=e if len(e) else None,bounds=[v.bounds for v in p.variables],method="highs",options={"time_limit":req.time_seconds,"maxiter":req.max_iterations})
        elif method=="highs-milp":
            A=affine_matrix(p)
            constraint=optimize.LinearConstraint(A,[r.lower if r.lower is not None else -np.inf for r in p.linear_rows],[r.upper if r.upper is not None else np.inf for r in p.linear_rows]) if p.linear_rows else None
            result=optimize.milp(s*np.asarray(o.coefficients),integrality=np.array([v.kind!="continuous" for v in p.variables],dtype=int),bounds=optimize.Bounds(lo,hi),constraints=constraint,options={"time_limit":req.time_seconds,"node_limit":req.max_iterations,"mip_rel_gap":req.tolerances.gap})
        else:
            out["counts"].update(objective=0,constraint=0,jac=0)
            scale=np.asarray([v.scale for v in p.variables])
            if req.initial_point is not None:
                x0=np.asarray(req.initial_point,dtype=float)
            else:
                x0=np.clip(np.array([v.initial if v.initial is not None else 0. for v in p.variables]),lo,hi)
            if x0.shape!=(n,) or np.any(x0<lo) or np.any(x0>hi): 
                out["termination"]="invalid_model";out["raw_message"]="invalid initial point";return finish()
            if method=="scalar-bounded":
                objective(lo.copy())
                if hi[0]!=lo[0]:
                    objective(hi.copy())
                    result=optimize.minimize_scalar(lambda x:objective(np.array([x])),bounds=(lo[0],hi[0]),method="bounded",options={"maxiter":req.max_iterations,"xatol":req.options.get("xatol",1e-5)})
                    rawx=np.array([result.x])
                else:
                    out["termination"]="completed"
            elif method=="differential-evolution":
                popsize=req.options.get("popsize",10)
                minimum_population=max(5,popsize*max(1,int(np.count_nonzero(lo!=hi))))
                if req.max_evaluations<minimum_population:
                    out["warnings"].append(f"Minimum initial population requires {minimum_population} objective evaluations; budget permits only partial initialization, no generation completed.")
                result=optimize.differential_evolution(objective,list(zip(lo,hi)),seed=np.random.Generator(np.random.PCG64(seed)),popsize=popsize,maxiter=req.max_iterations,polish=False,workers=1,updating="immediate",tol=req.options.get("tol",1e-8))
            else:
                def run(x,alg,maxiter):
                    cons=[]
                    if p.linear_rows:
                        A=affine_matrix(p).multiply(scale).tocsr()
                        cons.append(optimize.LinearConstraint(A,[r.lower if r.lower is not None else -np.inf for r in p.linear_rows],[r.upper if r.upper is not None else np.inf for r in p.linear_rows]))
                    for i,row in enumerate(p.nonlinear_rows):
                        def fun(z,i=i):
                            constraint_budget()
                            return ev.nonlinear(i,z*scale)
                        def row_jac(z,i=i):
                            def evaluated(x):
                                constraint_budget()
                                return ev.nonlinear(i,x)
                            return gradient(p,z*scale,evaluated)*scale
                        cons.append(optimize.NonlinearConstraint(fun,-np.inf if row.lower is None else row.lower,np.inf if row.upper is None else row.upper,jac=row_jac))
                    opts={"maxiter":maxiter}
                    if alg=="SLSQP": opts["ftol"]=req.options.get("ftol",1e-12)
                    if alg in ("BFGS","L-BFGS-B"): opts["gtol"]=req.options.get("gtol",min(req.tolerances.stationarity,1e-7))
                    r=optimize.minimize(lambda z:objective(z*scale),x/scale,method=alg,jac=lambda z:jac(z*scale)*scale,bounds=None if alg=="BFGS" else list(zip(lo/scale,hi/scale)),constraints=cons,callback=lambda z:callback(z*scale),options=opts)
                    r.x=r.x*scale
                    return r
                if method=="multistart":
                    count=min(req.options.get("starts",8),req.max_iterations,req.max_evaluations)
                    seeds=[int.from_bytes(hashlib.sha256(canonical_bytes([seed,"start",i])).digest()[:8],"big") for i in range(count)]
                    starts=[x0]+[np.random.Generator(np.random.PCG64(z)).uniform(lo,hi) for z in seeds[1:]]
                    out["attempts"]=[]
                    for i,x in enumerate(starts):
                        begin=out["counts"]["objective"]
                        local_eval_ceiling=min(req.max_evaluations,begin+req.max_evaluations//len(starts))
                        allotted_iterations=req.max_iterations//len(starts)
                        attempt=dict(id=i,seed=seeds[i],start=x.tolist(),evaluation_budget=local_eval_ceiling-begin,iteration_budget=allotted_iterations)
                        try:
                            result=run(x,"L-BFGS-B",allotted_iterations)
                            attempt.update(status=int(result.status),message=str(result.message),iterations=int(result.nit))
                        except (DomainError,BudgetExceeded) as exc:
                            attempt.update(status=str(exc),iterations=None)
                            if isinstance(exc,BudgetExceeded) and str(exc)=="time_limit":raise
                        finally:
                            attempt["objective_calls"]=out["counts"]["objective"]-begin
                            out["attempts"].append(attempt)
                    local_eval_ceiling=req.max_evaluations
                    if result is None:out["termination"]="evaluation_limit" if any(a["status"]=="evaluation_limit" for a in out["attempts"]) else "numerical_error"
                else:
                    result=run(x0,{"bfgs":"BFGS","lbfgsb":"L-BFGS-B","slsqp":"SLSQP","qp-small":"SLSQP"}[method],req.max_iterations)
        if result is not None:
            out["termination"]=_status(result,method.startswith("highs"))
            out["raw_status"]=int(result.status) if getattr(result,"status",None) is not None else None
            out["raw_message"]=str(result.message)
            out["counts"]["iterations"]=int(result.nit) if getattr(result,"nit",None) is not None else None
            if rawx is None:rawx=getattr(result,"x",None)
            if method=="highs-milp":
                b=_finite(getattr(result,"mip_dual_bound",None))
                out["bound"]=None if b is None else s*b+o.constant
                out["provider_gap"]=_finite(getattr(result,"mip_gap",None))
                out["counts"]["nodes"]=int(result.mip_node_count) if getattr(result,"mip_node_count",None) is not None else None
    except BudgetExceeded as exc:
        out["termination"]=str(exc);out["raw_message"]="adapter budget reached"
    except (DomainError,FloatingPointError,OverflowError) as exc:
        out["termination"]="numerical_error";out["raw_message"]=str(exc)
    except Exception as exc:
        out["termination"]="backend_error";out["raw_message"]=type(exc).__name__+": "+str(exc)
    if out["termination"] in ("infeasible_reported","unbounded_reported","infeasible_or_unbounded") and rawx is not None:
        out["warnings"].append("Provider returned coordinates with a no-solution status; coordinates suppressed, no candidate inferred.")
        rawx=None
    if method=="multistart" and "attempts" in out:
        iterations=[a["iterations"] for a in out["attempts"]]
        out["counts"]["iterations"]=sum(iterations) if all(v is not None for v in iterations) else None
    if rawx is not None:
        report=checked_candidate(rawx)
        if report["state"]=="feasible": record(rawx,report)
        elif best is None:
            out["feasibility"]=report
            out["candidate_state"]=report["state"]
            if report["objective_values"] is not None:
                out["candidate"]=dict(x=np.asarray(rawx).tolist(),objective_values=report["objective_values"])
    if best is not None:
        out["candidate"]=dict(x=best.tolist(),objective_values=best_report["objective_values"],normalized_objective=bestval)
        out["candidate_state"]="feasible";out["feasibility"]=best_report
        out["claim"]="best_observed" if method in ("multistart","differential-evolution","scalar-bounded") else "feasible_only"
        if method=="highs-lp" and result is not None and out["termination"]=="completed":
            cert=lp_dual(p,best,result,req.tolerances);out["certificate"]=cert
            out["claim"]="numerically_certified_global" if cert["verified"] else "solver_reported_optimum"
            if cert["verified"]:out["bound"]=cert["dual"]
        if method=="highs-milp":
            out["gap"]=gap(best_report["objective_values"][0],out["bound"],o.sense,req.tolerances.gap)
            if out["gap"] is None:out["bound"]=None
            elif out["termination"]=="completed":out["claim"]="solver_reported_optimum"
            else:out["claim"]="gap_bounded"
        if method=="qp-small" and out["termination"]=="completed":
            try:
                cert=qp_certificate(p,best,req.tolerances);out["certificate"]=cert
                if cert["verified"]:
                    out["claim"]="numerically_certified_global";out["bound"]=cert["dual"]
            except (ValueError,ArithmeticError,np.linalg.LinAlgError) as exc:
                out["warnings"].append("QP certificate unavailable: "+str(exc))
        if method=="slsqp" and out["termination"]=="completed":
            try:
                def diagnostic(x):
                    budget();out["counts"]["objective"]+=1
                    return s*ev.value(x)
                def diag_jac(x):
                    out["counts"]["jac"]+=1;budget()
                    if o.kind=="linear":return s*np.asarray(o.coefficients)
                    if o.kind=="quadratic":return s*(np.asarray(o.matrix)@x+np.asarray(o.coefficients))
                    return gradient(p,x,diagnostic)
                def row_eval(i,x):
                    constraint_budget()
                    return ev.nonlinear(i,x)
                cert=nonlinear_stationarity(p,best,req.tolerances,diag_jac,lambda i,x:gradient(p,x,lambda z:row_eval(i,z)),row_eval)
                out["certificate"]=cert
                if cert["verified"]:out["claim"]="local_stationary"
                if not cert["licq_numerical"]:out["warnings"].append("Numerical active-gradient rank deficiency; constraint qualification uncertain.")
            except (BudgetExceeded,DomainError,ValueError,ArithmeticError,np.linalg.LinAlgError) as exc:
                out["warnings"].append("Nonlinear stationarity unavailable: "+str(exc))
        if method in ("bfgs","lbfgsb") and out["termination"]=="completed":
            try:
                # Final diagnostic is separate, never changes the chosen incumbent.
                def diagnostic(x):
                    budget();out["counts"]["objective"]+=1
                    return s*ev.value(x)
                out["counts"]["jac"]+=1
                if o.kind=="linear":g=s*np.asarray(o.coefficients)*scale
                elif o.kind=="quadratic":g=s*(np.asarray(o.matrix)@best+np.asarray(o.coefficients))*scale
                else:g=gradient(p,best,diagnostic)*scale
                z=best/scale
                residual=float(np.max(np.abs(z-np.clip(z-g,lo/scale,hi/scale))))
                out["certificate"]=dict(kind="projected_stationarity",verified=residual<=req.tolerances.stationarity,residual=residual,limitations="Necessary stationarity only, not a local minimum proof.")
                if residual<=req.tolerances.stationarity:out["claim"]="local_stationary"
            except (BudgetExceeded,DomainError):
                out["warnings"].append("Stationarity unavailable within budget")
        if out["bound"] is not None:
            out["gap"]=gap(best_report["objective_values"][0],out["bound"],o.sense,req.tolerances.gap)
    event("status")
    if seq>len(trace):
        out["warnings"].append("Trace truncated: first, best incumbent and terminal event retained with original sequence IDs.")
        mandatory={e["seq"]:e for e in [trace[0] if trace else None,last_event,best_event] if e is not None}
        selected=list(mandatory.values());used=sum(len(canonical_bytes(e)) for e in selected)
        for e in trace:
            if e["seq"] in mandatory:continue
            size=len(canonical_bytes(e))
            if len(selected)>=req.max_trace_rows or used+size>8*1024**2:break
            selected.append(e);used+=size
        out["trace"]=sorted(selected,key=lambda e:e["seq"])
    return finish()
