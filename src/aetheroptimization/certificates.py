"""Numerical LP dual and small strictly convex QP certificate checks."""
import math
import numpy as np
from .canonical import split_rows,numeric_bounds
from .verify import gap

def lp_dual(model,x,result,t):
    A,b,E,e,um,em=split_rows(model)
    o=model.objectives[0]; sign=1 if o.sense=="min" else -1
    c=sign*np.asarray(o.coefficients); c0=sign*o.constant
    lo,hi=numeric_bounds(model)
    try:
        lam=-np.asarray(result.ineqlin.marginals,dtype=float)
        nu=-np.asarray(result.eqlin.marginals,dtype=float)
        ml=np.asarray(result.lower.marginals,dtype=float)
        mu=-np.asarray(result.upper.marginals,dtype=float)
        if lam.shape!=b.shape or nu.shape!=e.shape or ml.shape!=c.shape or mu.shape!=c.shape:
            raise ValueError("dual shape mismatch")
        if not all(np.all(np.isfinite(v)) for v in (lam,nu,ml,mu)):
            raise ValueError("nonfinite dual")
        if np.any(lam<0) or np.any(ml<0) or np.any(mu<0) or np.any(ml[~np.isfinite(lo)]!=0) or np.any(mu[~np.isfinite(hi)]!=0):
            raise ValueError("dual sign or absent-bound violation")
        station=c+A.T@lam+E.T@nu-ml+mu
        comp=np.concatenate([lam*(A@x-b),ml[np.isfinite(lo)]*(lo[np.isfinite(lo)]-x[np.isfinite(lo)]),mu[np.isfinite(hi)]*(x[np.isfinite(hi)]-hi[np.isfinite(hi)])])
        primal=float(c@x+c0)
        dual=float(c0-b@lam-e@nu+lo[np.isfinite(lo)]@ml[np.isfinite(lo)]-hi[np.isfinite(hi)]@mu[np.isfinite(hi)])
        g=gap(sign*primal,sign*dual,o.sense,t.gap)
        sn=float(np.max(np.abs(station),initial=0)); cn=float(np.max(np.abs(comp),initial=0))
        ok=math.isfinite(sn) and math.isfinite(cn) and sn<=t.stationarity and cn<=t.stationarity and g is not None and g["relative"]<=t.gap
        return dict(kind="lp_dual",verified=bool(ok),source="HiGHS marginals, checked independently",stationarity=sn if math.isfinite(sn) else None,complementarity=cn if math.isfinite(cn) else None,primal=sign*primal if math.isfinite(primal) else None,dual=sign*dual if math.isfinite(dual) else None,gap=g,inequalities=[dict(row=k[0],side=k[1],multiplier=float(v)) for k,v in zip(um,lam)],equalities=[dict(row=k,multiplier=float(v)) for k,v in zip(em,nu)],lower=ml.tolist(),upper=mu.tolist(),limitations="Numerical certificate at stated tolerances; not an exact arithmetic proof. RHS sensitivity is local.")
    except (AttributeError,TypeError,ValueError,ArithmeticError) as exc:
        return dict(kind="lp_dual",verified=False,reason=str(exc))

def qp_certificate(model,x,t):
    from scipy.optimize import lsq_linear
    A,b,E,e,_,_=split_rows(model); A=A.toarray(); E=E.toarray()
    o=model.objectives[0]; sign=1 if o.sense=="min" else -1
    Q=sign*np.asarray(o.matrix); c=sign*np.asarray(o.coefficients); c0=sign*o.constant
    eigen=np.linalg.eigvalsh(Q)
    lo,hi=numeric_bounds(model); n=len(x)
    rows=list(A); rhs=list(b)
    for i in range(n):
        eye=np.zeros(n); eye[i]=1
        if np.isfinite(lo[i]): rows.append(-eye); rhs.append(-lo[i])
        if np.isfinite(hi[i]): rows.append(eye); rhs.append(hi[i])
    G=np.asarray(rows).reshape(-1,n); h=np.asarray(rhs)
    active=np.abs(G@x-h)<=t.stationarity
    M=np.concatenate([G[active].T,E.T],axis=1)
    grad=Q@x+c
    if M.shape[1]:
        k=int(active.sum())
        w=lsq_linear(M,-grad,bounds=(np.r_[np.zeros(k),np.full(len(e),-np.inf)],np.full(M.shape[1],np.inf))).x
    else:
        k=0; w=np.empty(0)
    lam=np.zeros(len(h)); lam[active]=w[:k]; nu=w[k:]
    station=float(np.max(np.abs(grad+G.T@lam+E.T@nu),initial=0))
    comp=float(np.max(np.abs(lam*(G@x-h)),initial=0))
    out=dict(kind="qp_kkt",source="active-set multiplier recovery and original-coordinate check",verified=False,min_eigenvalue=float(eigen[0]),stationarity=station if math.isfinite(station) else None,complementarity=comp if math.isfinite(comp) else None,inequality_multipliers=lam.tolist(),equality_multipliers=nu.tolist(),limitations="No global claim for ambiguous PSD, missing or invalid duality evidence.")
    if eigen[0]<=max(1.,float(np.max(np.abs(eigen))))*1e-12 or np.any(lam<0):
        return out
    # Positive definite Lagrangian has a finite unconstrained minimum.
    d=c+G.T@lam+E.T@nu
    dual=float(c0-h@lam-e@nu-0.5*d@np.linalg.solve(Q,d))
    primal=float(0.5*x@Q@x+c@x+c0)
    g=gap(sign*primal,sign*dual,o.sense,t.gap)
    out.update(dual=sign*dual if math.isfinite(dual) else None,gap=g,verified=bool(g is not None and g["relative"]<=t.gap and station<=t.stationarity and comp<=t.stationarity))
    return out
