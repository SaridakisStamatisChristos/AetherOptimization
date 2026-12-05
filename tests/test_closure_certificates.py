from types import SimpleNamespace
import numpy as np
import pytest
from aetheroptimization import ProblemSpec, SolveRequest, Tolerances, solve
from aetheroptimization.certificates import lp_dual, qp_certificate
from aetheroptimization.gallery import load_example

def test_free_direction_dual_residual_cannot_certify():
    p=ProblemSpec.model_validate(dict(schema_version="1.0",id="free",revision=1,title="Free tiny slope",variables=[dict(id="x",name="x",kind="continuous",lower=None,upper=None)],objectives=[dict(id="f",sense="min",kind="linear",coefficients=[1e-9])]))
    raw=SimpleNamespace(ineqlin=SimpleNamespace(marginals=[]),eqlin=SimpleNamespace(marginals=[]),lower=SimpleNamespace(marginals=[0]),upper=SimpleNamespace(marginals=[0]))
    r=lp_dual(p,np.array([0.]),raw,Tolerances())
    assert not r["verified"] and "unbounded" in r["reason"]

def test_dual_rejects_infeasible_primal():
    p=load_example("F01-production")
    assert not lp_dual(p,np.array([9.,9.]),None,Tolerances())["verified"]

def test_rank_deficient_diagonal_qp():
    p=ProblemSpec.model_validate(dict(schema_version="1.0",id="flat",revision=1,title="Flat QP",variables=[dict(id=f"x{i}",name=f"x{i}",kind="continuous",lower=-2,upper=2) for i in range(2)],objectives=[dict(id="f",sense="min",kind="quadratic",coefficients=[0,0],matrix=[[2,0],[0,0]])]))
    r=solve(p,SolveRequest(method_id="qp-small",initial_point=(1,1)))
    assert r.candidate_state=="feasible"
    assert r["candidate"]["objective_values"][0]==pytest.approx(0,abs=1e-10)
    assert qp_certificate(p,np.array([0.,1.]),Tolerances())["verified"]
    assert not qp_certificate(p,np.array([9.,1.]),Tolerances())["verified"]

def test_near_negative_qp_not_certified():
    p=load_example("F11-equality-qp").model_dump(mode="json")
    p["objectives"][0]["matrix"]=[[1,0],[0,-1e-13]]
    r=solve(p,SolveRequest(method_id="qp-small"))
    assert r.termination=="unsupported" and r.claim=="none"
