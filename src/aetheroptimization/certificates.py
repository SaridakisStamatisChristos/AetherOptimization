"""Numerical LP dual and small strictly convex QP certificate checks."""
import math
import numpy as np
from .canonical import split_rows,numeric_bounds
from .verify import gap,verify

def _support(residual,lo,hi,origin=None):
    """Minimum of residual dot (y-origin) over the declared box; None if unbounded."""
    terms=[]
    for i,r in enumerate(residual):
        if r==0:continue
        bound=lo[i] if r>0 else hi[i]
        if not math.isfinite(float(bound)):return None
        terms.append(float(r)*(float(bound)-(0. if origin is None else float(origin[i]))))
    return math.fsum(terms)

def lp_dual(model,x,result,t):
    if verify(model,x,t)["state"]!="feasible":return dict(kind="lp_dual",verified=False,reason="original primal is not feasible")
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
        correction=_support(station,lo,hi)
        if correction is None:raise ValueError("nonzero stationarity residual has unbounded adverse direction")
        dual+=correction
        g=gap(sign*primal,sign*dual,o.sense,t.gap)
        sn=float(np.max(np.abs(station),initial=0)); cn=float(np.max(np.abs(comp),initial=0))
        ok=math.isfinite(sn) and math.isfinite(cn) and sn<=t.stationarity and cn<=t.stationarity and g is not None and g["relative"]<=t.gap
        return dict(kind="lp_dual",verified=bool(ok),source="HiGHS marginals, checked independently",stationarity=sn if math.isfinite(sn) else None,complementarity=cn if math.isfinite(cn) else None,primal=sign*primal if math.isfinite(primal) else None,dual=sign*dual if math.isfinite(dual) else None,gap=g,box_residual_correction=correction,inequalities=[dict(row=k[0],side=k[1],multiplier=float(v)) for k,v in zip(um,lam)],equalities=[dict(row=k,multiplier=float(v)) for k,v in zip(em,nu)],lower=ml.tolist(),upper=mu.tolist(),limitations="Numerical certificate at stated tolerances; not an exact arithmetic proof. RHS sensitivity is local.")
    except (AttributeError,TypeError,ValueError,ArithmeticError) as exc:
        return dict(kind="lp_dual",verified=False,reason=str(exc))

def qp_certificate(model,x,t):
    from scipy.optimize import lsq_linear
    if verify(model,x,t)["state"]!="feasible":return dict(kind="qp_kkt",verified=False,reason="original primal is not feasible")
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
        recovery=lsq_linear(M,-grad,bounds=(np.r_[np.zeros(k),np.full(len(e),-np.inf)],np.full(M.shape[1],np.inf)))
        if not recovery.success:return dict(kind="qp_kkt",verified=False,reason="multiplier recovery failed")
        w=recovery.x
    else:
        k=0; w=np.empty(0)
    lam=np.zeros(len(h)); lam[active]=w[:k]; nu=w[k:]
    station=float(np.max(np.abs(grad+G.T@lam+E.T@nu),initial=0))
    comp=float(np.max(np.abs(lam*(G@x-h)),initial=0))
    out=dict(kind="qp_kkt",source="active-set multiplier recovery and original-coordinate check",verified=False,min_eigenvalue=float(eigen[0]),stationarity=station if math.isfinite(station) else None,complementarity=comp if math.isfinite(comp) else None,inequality_multipliers=lam.tolist(),equality_multipliers=nu.tolist(),limitations="No global claim for ambiguous PSD, missing or invalid duality evidence.")
    if eigen[0]<0 or np.any(lam<0) or not np.all(np.isfinite(w)):
        return out
    primal=float(0.5*x@Q@x+c@x+c0)
    if eigen[0]>max(1.,float(np.max(np.abs(eigen))))*1e-12:
        # Positive definite Lagrangian has a finite unconstrained minimum.
        d=c+G.T@lam+E.T@nu
        dual=float(c0-h@lam-e@nu-0.5*d@np.linalg.solve(Q,d))
        out["bound_basis"]="positive definite Lagrangian minimum"
    elif np.array_equal(Q,np.diag(np.diag(Q))) and np.all(np.diag(Q)>=0):
        # Constructive diagonal PSD basis and supporting hyperplane over original box.
        residual=grad+G.T@lam+E.T@nu
        correction=_support(residual,lo,hi,x)
        if correction is None:return out
        dual=float(primal+lam@(G@x-h)+nu@(E@x-e)+correction)
        out["bound_basis"]="constructive diagonal PSD; convex Lagrangian support over original box"
        out["box_residual_correction"]=correction
    else:
        return out
    g=gap(sign*primal,sign*dual,o.sense,t.gap)
    out.update(dual=sign*dual if math.isfinite(dual) else None,gap=g,verified=bool(g is not None and g["relative"]<=t.gap and station<=t.stationarity and comp<=t.stationarity))
    return out

def nonlinear_stationarity(model,x,t,objective_gradient,row_gradient,row_value):
    """Recover a local first-order witness. Never certify global or local minimality."""
    from scipy.optimize import lsq_linear
    A,b,E,e,um,em=split_rows(model);n=len(x)
    lo,hi=numeric_bounds(model)
    G=[];h=[];labels=[];H=list(E.toarray());equal=list(em)
    for row,rhs,key in zip(A.toarray(),b,um):
        G.append(row);h.append(float(row@x-rhs));labels.append(list(key))
    for j in range(n):
        eye=np.zeros(n);eye[j]=1
        if np.isfinite(lo[j]) and lo[j]==hi[j]:
            H.append(eye);equal.append("fixed:"+model.variables[j].id);continue
        if np.isfinite(lo[j]):G.append(-eye);h.append(float(lo[j]-x[j]));labels.append(["bound:"+model.variables[j].id,"lower"])
        if np.isfinite(hi[j]):G.append(eye);h.append(float(x[j]-hi[j]));labels.append(["bound:"+model.variables[j].id,"upper"])
    for i,r in enumerate(model.nonlinear_rows):
        value=row_value(i,x);g=np.asarray(row_gradient(i,x),dtype=float)
        if r.lower is not None and r.lower==r.upper:
            H.append(g);equal.append(r.id);continue
        if r.lower is not None:G.append(-g);h.append(float(r.lower-value));labels.append([r.id,"lower"])
        if r.upper is not None:G.append(g);h.append(float(value-r.upper));labels.append([r.id,"upper"])
    G=np.asarray(G).reshape(-1,n);H=np.asarray(H).reshape(-1,n);h=np.asarray(h)
    active=np.abs(h)<=t.stationarity
    M=np.concatenate([G[active].T,H.T],axis=1);k=int(active.sum())
    grad=np.asarray(objective_gradient(x),dtype=float)
    if not all(np.all(np.isfinite(v)) for v in (M,grad,h)):raise ValueError("nonfinite local derivative")
    if M.shape[1]:
        res=lsq_linear(M,-grad,bounds=(np.r_[np.zeros(k),np.full(len(H),-np.inf)],np.full(M.shape[1],np.inf)))
        if not res.success:raise ValueError("multiplier recovery failed")
        w=res.x
    else:w=np.empty(0)
    lam=np.zeros(len(G));lam[active]=w[:k];nu=w[k:]
    station=float(np.max(np.abs(grad+G.T@lam+H.T@nu),initial=0))
    comp=float(np.max(np.abs(lam*h),initial=0))
    rank=int(np.linalg.matrix_rank(M)) if M.shape[1] else 0
    licq=rank==M.shape[1]
    return dict(kind="nonlinear_kkt",source="active-set recovery using independent original-coordinate derivatives",verified=bool(licq and np.all(lam>=0) and station<=t.stationarity and comp<=t.stationarity),stationarity=station,complementarity=comp,active_gradient_rank=rank,active_gradient_count=M.shape[1],licq_numerical=licq,inequalities=[dict(row=z[0],side=z[1],multiplier=float(v)) for z,v in zip(labels,lam)],equalities=[dict(row=z,multiplier=float(v)) for z,v in zip(equal,nu)],limitations="Numerical first-order stationarity only, not a local minimum or global proof. Rank deficiency prevents a verified claim; other constraint qualifications are not established.")
