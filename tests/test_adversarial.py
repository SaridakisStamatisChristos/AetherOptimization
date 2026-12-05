import numpy as np
import pytest
from types import SimpleNamespace
from aetheroptimization import solve,SolveRequest,ProblemSpec,verify_result
from aetheroptimization.gallery import load_example
from aetheroptimization.model import strict_loads
from aetheroptimization import solver

def test_invalid_provider_candidate(monkeypatch):
    p=load_example("F01-production")
    monkeypatch.setattr(solver.optimize,"linprog",lambda *a,**k:SimpleNamespace(status=0,success=True,message="fabricated provider success",x=np.array([9.,9.]),nit=1))
    r=solve(p)
    assert r["termination"]=="completed"
    assert r["candidate_state"]=="infeasible"
    assert r["claim"]=="none"

def test_mip_limit(monkeypatch):
    p=load_example("F05-knapsack")
    monkeypatch.setattr(solver.optimize,"milp",lambda *a,**k:SimpleNamespace(status=1,success=False,message="Time limit",x=None))
    r=solve(p)
    assert r["termination"]=="time_limit" and r["candidate"] is None
    monkeypatch.setattr(solver.optimize,"milp",lambda *a,**k:SimpleNamespace(status=1,success=False,message="Time limit",x=np.array([1.,1.,0.]),mip_dual_bound=-8.,mip_gap=.14))
    r=solve(p)
    assert r["termination"]=="time_limit" and r["candidate_state"]=="feasible"
    assert r["claim"]=="gap_bounded" and r["gap"]["absolute"]==pytest.approx(1.)

def test_bad_sparse_and_json():
    with pytest.raises(ValueError):strict_loads('{"x":1,"x":2}')
    with pytest.raises(ValueError):strict_loads('{"x":NaN}')
    p=load_example("F01-production").model_dump(mode="json")
    p["linear_rows"][0]["coefficients"]={"indices":[0,0],"data":[1.,1.]}
    with pytest.raises(ValueError):ProblemSpec.model_validate(p)

def test_budget_and_no_global_claim():
    p=load_example("F13-rastrigin")
    r=solve(p,SolveRequest(method_id="differential-evolution",seed=42,max_evaluations=3))
    assert r["counts"]["objective"]==3
    assert r["termination"]=="evaluation_limit"
    assert r["claim"] in ("best_observed","none")

def test_abs_and_saddle():
    p=load_example("F08-rosenbrock").model_dump(mode="json")
    p["objectives"][0]["expression"]="x0*x0-x1*x1"
    r=solve(p,SolveRequest(method_id="bfgs",initial_point=(0.,0.)))
    assert r["claim"]!="numerically_certified_global"
    p["objectives"][0]["expression"]="abs(x0)+x1*x1"
    assert solve(p,SolveRequest(method_id="bfgs"))["termination"]=="unsupported"
