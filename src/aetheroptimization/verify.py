"""Original-coordinate verifier, independent of provider success flags."""
import math
from .evaluation import Evaluator,row_value
from .model import Tolerances

def verify(model,x,tolerances=None):
    t=tolerances or Tolerances()
    if x is None:
        return {"state":"absent","rows":[],"objective_values":None,"max_violation":None}
    residuals=[]
    try:
        x=tuple(float(v) for v in x)
        if len(x)!=len(model.variables) or not all(math.isfinite(v) for v in x):
            raise ValueError("invalid candidate shape or nonfinite value")
        ev=Evaluator(model)
        values=[ev.value(x,i) for i in range(len(model.objectives))]
        def add(kind,id,value,lo,hi,scale):
            for side,b in (("lower",lo),("upper",hi)):
                if b is None:
                    continue
                violation=max(0.,b-value if side=="lower" else value-b)
                threshold=t.abs_factor*scale+t.relative*max(scale,abs(b),abs(value))
                normalized=violation/max(scale,abs(b),abs(value))
                if not all(map(math.isfinite,(violation,threshold,normalized))):
                    raise ValueError("unverifiable residual")
                residuals.append(dict(kind=kind,id=id,side=side,value=value,limit=b,violation=violation,normalized=normalized,tolerance=threshold,passed=violation<=threshold))
        for v,value in zip(model.variables,x,strict=True):
            add("bound",v.id,value,*v.bounds,v.scale)
            if v.kind!="continuous":
                d=abs(value-round(value))
                residuals.append(dict(kind="integrality",id=v.id,violation=d,normalized=d,tolerance=t.integrality,passed=d<=t.integrality))
        for r in model.linear_rows:
            add("linear",r.id,row_value(r,x),r.lower,r.upper,r.scale)
        for i,r in enumerate(model.nonlinear_rows):
            add("nonlinear",r.id,ev.nonlinear(i,x),r.lower,r.upper,r.scale)
        return {"state":"feasible" if all(r["passed"] for r in residuals) else "infeasible","rows":residuals,"objective_values":values,"max_violation":max((r["violation"] for r in residuals),default=0.)}
    except (ArithmeticError,ValueError,TypeError) as e:
        return {"state":"invalid","rows":residuals,"objective_values":None,"max_violation":None,"error":str(e)}

def gap(incumbent,bound,sense,tolerance=1e-7):
    if incumbent is None or bound is None or not all(map(math.isfinite,(incumbent,bound))):
        return None
    delta=incumbent-bound if sense=="min" else bound-incumbent
    scale=max(1.,abs(incumbent),abs(bound))
    if not math.isfinite(delta) or delta < -tolerance*scale:
        return None
    return {"absolute":max(0.,delta),"relative":max(0.,delta)/scale}
