"""Analytic derivative comparison and independent exact bounded 2D LP oracle."""
from fractions import Fraction
from itertools import combinations
import numpy as np
from .evaluation import Evaluator,gradient,environment
from .autodiff import expression_gradient
from .expression import DomainError
from .model import SparseRow

def derivative_audit(p,x,index=0):
    x=np.asarray(x,dtype=float)
    if x.shape!=(len(p.variables),) or not np.all(np.isfinite(x)):raise ValueError("invalid audit point")
    if any((v.bounds[0] is not None and a<v.bounds[0]) or (v.bounds[1] is not None and a>v.bounds[1]) for a,v in zip(x,p.variables)):raise ValueError("audit outside bounds")
    ev=Evaluator(p);calls=0
    def f(z):
        nonlocal calls
        calls+=1
        return ev.value(z,index)
    o=p.objectives[index];g=gradient(p,x,f)
    scales=np.array([v.scale for v in p.variables])
    fixed=np.array([v.bounds[0] is not None and v.bounds[0]==v.bounds[1] for v in p.variables])
    if o.kind=="linear":ref=np.asarray(o.coefficients)
    elif o.kind=="quadratic":ref=np.asarray(o.matrix)@x+np.asarray(o.coefficients)
    else:
        try:ref=expression_gradient(o.expression,set(p.parameters)|{v.id for v in p.variables},[v.id for v in p.variables],environment(p,x))
        except DomainError:ref=None
    error=None if ref is None else np.abs(g-ref)
    sign=1 if o.sense=="min" else -1
    lo=np.array([-np.inf if v.bounds[0] is None else v.bounds[0]/v.scale for v in p.variables])
    hi=np.array([np.inf if v.bounds[1] is None else v.bounds[1]/v.scale for v in p.variables])
    z=x/scales;projected=z-np.clip(z-sign*g*scales,lo,hi)
    return dict(point=x.tolist(),gradient=g.tolist(),analytic=None if ref is None else ref.tolist(),absolute_error=None if error is None else error.tolist(),passed=None if error is None else bool(np.all(error[~fixed]<=1e-5*(1+np.abs(ref[~fixed])))),fixed=fixed.tolist(),scaled_gradient=(g*scales).tolist(),projected_gradient_inf=float(np.max(np.abs(projected))),objective_calls=calls,scope="finite differences against independent analytic derivative where available; fixed coordinates excluded",analytic_available=ref is not None)

def exact_vertices(p):
    if len(p.variables)!=2 or any(v.kind!="continuous" or None in v.bounds for v in p.variables) or p.nonlinear_rows or len(p.objectives)!=1 or p.objectives[0].kind!="linear":raise ValueError("bounded 2D continuous linear model required")
    if len(p.linear_rows)>100:raise ValueError("vertex reference row cap")
    lines=[]
    def add(a,b,lo,hi):
        a,b=Fraction(a),Fraction(b)
        if lo is not None:lines.append((-a,-b,-Fraction(lo)))
        if hi is not None:lines.append((a,b,Fraction(hi)))
    for i,v in enumerate(p.variables):add(int(i==0),int(i==1),*v.bounds)
    for r in p.linear_rows:
        if isinstance(r.coefficients,SparseRow):
            c=dict(zip(r.coefficients.indices,r.coefficients.data));a,b=c.get(0,0),c.get(1,0)
        else:a,b=r.coefficients
        add(a,b,r.lower,r.upper)
    vertices=set()
    for (a,b,c),(d,e,f) in combinations(lines,2):
        det=a*e-b*d
        if not det:continue
        x,y=(c*e-b*f)/det,(a*f-c*d)/det
        if all(j*x+k*y<=l for j,k,l in lines):vertices.add((x,y))
    o=p.objectives[0];values=[Fraction(o.constant)+sum(Fraction(c)*x for c,x in zip(o.coefficients,v)) for v in vertices]
    return {"vertices":[[str(x) for x in v] for v in sorted(vertices)],"objective":str((min if o.sense=="min" else max)(values)) if values else None}
