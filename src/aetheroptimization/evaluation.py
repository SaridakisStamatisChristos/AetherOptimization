import math
import numpy as np
from .expression import compile_expression, checked, DomainError
from .model import SparseRow

def environment(model, x):
    return dict(model.parameters) | {v.id: float(t) for v,t in zip(model.variables,x,strict=True)}

def row_value(row,x):
    c = row.coefficients
    if isinstance(c,SparseRow):
        return checked(math.fsum(a*float(x[i]) for i,a in zip(c.indices,c.data,strict=True)))
    return checked(math.fsum(a*float(b) for a,b in zip(c,x,strict=True)))

class Evaluator:
    def __init__(self, model):
        self.model=model
        symbols=set(model.parameters)|{v.id for v in model.variables}
        self.objectives=[compile_expression(o.expression,symbols) if o.kind=="expression" else None for o in model.objectives]
        self.rows=[compile_expression(r.expression,symbols) for r in model.nonlinear_rows]

    def value(self,x,index=0):
        o=self.model.objectives[index]
        if o.kind=="expression":
            return checked(self.objectives[index](environment(self.model,x))+o.constant)
        linear=math.fsum(a*float(b) for a,b in zip(o.coefficients,x,strict=True))
        if o.kind=="quadratic":
            linear+=0.5*math.fsum(float(x[i])*q*float(x[j]) for i,r in enumerate(o.matrix) for j,q in enumerate(r))
        return checked(linear+o.constant)

    def analytic_gradient(self,x,index=0):
        from .autodiff import expression_gradient
        x=np.asarray(x,dtype=float)
        if x.shape!=(len(self.model.variables),) or not np.all(np.isfinite(x)):raise DomainError("invalid derivative point")
        o=self.model.objectives[index]
        if o.kind=="linear":g=np.array(o.coefficients)
        elif o.kind=="quadratic":g=np.asarray(o.matrix)@x+np.asarray(o.coefficients)
        else:return expression_gradient(o.expression,set(self.model.parameters)|{v.id for v in self.model.variables},[v.id for v in self.model.variables],environment(self.model,x))
        if not np.all(np.isfinite(g)):raise DomainError("nonfinite analytic derivative")
        g.setflags(write=False);return g

    def nonlinear(self,index,x):
        return self.rows[index](environment(self.model,x))

def gradient(model, x, function):
    x=np.asarray(x,dtype=float)
    out=np.zeros(len(x))
    for i,v in enumerate(model.variables):
        lo,hi=v.bounds
        if lo is not None and hi is not None and lo==hi:
            continue
        h=np.finfo(float).eps**(1/3)*max(v.scale,abs(x[i]))
        xp=x.copy(); xm=x.copy()
        xp[i]=min(x[i]+h,hi) if hi is not None else x[i]+h
        xm[i]=max(x[i]-h,lo) if lo is not None else x[i]-h
        if xp[i]==xm[i]:
            raise DomainError("finite difference step collapsed")
        if xp[i]>x[i] and xm[i]<x[i]:
            try:
                out[i]=(function(xp)-function(xm))/(xp[i]-xm[i])
                continue
            except DomainError:
                pass
        f=function(x)
        if xp[i]>x[i]:
            try:
                out[i]=(function(xp)-f)/(xp[i]-x[i]); continue
            except DomainError:
                pass
        if xm[i]<x[i]:
            out[i]=(f-function(xm))/(x[i]-xm[i])
        else:
            raise DomainError("no valid derivative step")
    if not np.all(np.isfinite(out)):
        raise DomainError("nonfinite gradient")
    out.setflags(write=False)
    return out
