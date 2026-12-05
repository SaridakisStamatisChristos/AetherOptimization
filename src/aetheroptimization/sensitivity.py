"""Original-unit RHS sensitivity; a tested local perturbation, not extrapolation."""
from .experiments import derive
from .solver import solve
from .model import SolveRequest
import math

def rhs_sensitivity(p,r,row_id,side,delta,request=None):
    if r["model_hash"]!=p.model_hash or r["claim"]!="numerically_certified_global" or r["certificate"]["kind"]!="lp_dual":raise ValueError("verified LP dual required")
    if side not in ("lower","upper","equality") or not isinstance(delta,(int,float)) or not math.isfinite(delta) or delta==0:raise ValueError("invalid perturbation")
    row=next(x for x in p.linear_rows if x.id==row_id)
    sign=1 if p.objectives[0].sense=="min" else -1
    cert=r["certificate"]
    if side=="equality":
        if row.lower is None or row.lower!=row.upper:raise ValueError("not an equality")
        m=next(x["multiplier"] for x in cert["equalities"] if x["row"]==row_id)
        predicted=-sign*m
    else:
        if getattr(row,side) is None or row.lower==row.upper:raise ValueError("missing side or equality")
        m=next(x["multiplier"] for x in cert["inequalities"] if x["row"]==row_id and x["side"]==side)
        predicted=sign*m if side=="lower" else -sign*m
    def edit(d):
        target=next(x for x in d["linear_rows"] if x["id"]==row_id)
        for k in (("lower","upper") if side=="equality" else (side,)):target[k]+=delta
    q=derive(p,edit,"rhs-sensitivity");changed=solve(q,request or SolveRequest(method_id="highs-lp",tolerances=SolveRequest.model_validate(r["request"]).tolerances))
    slope=None;stable=False
    def active(v):
        return {(x["kind"],x["id"],x.get("side")) for x in v["feasibility"]["rows"] if x.get("limit") is not None and abs(x["value"]-x["limit"])<=x["tolerance"]}
    if changed["candidate_state"]=="feasible":
        slope=(changed["candidate"]["objective_values"][0]-r["candidate"]["objective_values"][0])/delta
        stable=active(r)==active(changed)
    return {"row":row_id,"side":side,"delta":delta,"predicted_local_slope":predicted,"observed_slope":slope,"same_active_set_at_tested_endpoints":stable,"result":changed,"limitations":"Local derivative only; unchanged endpoint activity does not certify the entire interval or nondegeneracy."}
