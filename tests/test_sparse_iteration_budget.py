"""Regression: sparse LP correctness under explicit workload-sized budgets."""
import numpy as np
from scipy.optimize import linprog
from aetheroptimization import ProblemSpec, SolveRequest, solve
from aetheroptimization.canonical import split_rows

def test_independent_pair_covering_with_explicit_budget():
    n=2400
    p=ProblemSpec.model_validate(dict(schema_version="1.0",id="pair-cover",revision=1,title="Pair covering",variables=[dict(id=f"x{i}",name=f"x{i}",kind="continuous",lower=0,upper=1) for i in range(n)],objectives=[dict(id="f",sense="min",kind="linear",coefficients=[1]*n)],linear_rows=[dict(id=f"pair{i}",coefficients=dict(indices=[2*i,2*i+1],data=[1,1]),lower=1,upper=None) for i in range(n//2)]))
    q=SolveRequest(method_id="highs-lp",max_iterations=2*n,time_seconds=15)
    A,b,_,_,_,_=split_rows(p)
    direct=linprog(np.ones(n),A_ub=A,b_ub=b,bounds=(0,1),method="highs",options={"maxiter":q.max_iterations,"time_limit":q.time_seconds})
    assert direct.success and abs(direct.fun-n//2)<1e-7
    r=solve(p,q)
    assert r["termination"]=="completed"
    assert r["candidate_state"]=="feasible"
    assert abs(r["candidate"]["objective_values"][0]-n//2)<1e-7
    assert np.min(np.asarray(r["candidate"]["point"]).reshape(-1,2).sum(axis=1))>=1-1e-7
