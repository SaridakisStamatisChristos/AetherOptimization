import numpy as np
import pytest
from types import SimpleNamespace
from aetheroptimization import ProblemSpec,SolveRequest,solve,verify_report,verify_result
from aetheroptimization.gallery import load_example
from aetheroptimization.certificates import lp_dual
from aetheroptimization.model import Tolerances
from aetheroptimization import solver
from aetheroptimization.experiments import enumerate_discrete,relaxation_evidence

def test_immutable_verification_and_bound_errors():
    p=load_example("F01-production");r=verify_report(p,[2,2])
    assert r.state=="feasible"
    with pytest.raises(TypeError):r.rows[0]["passed"]=False
    assert verify_result(p,[True,2])["state"]=="invalid"
    d=p.model_dump(mode="json");d["variables"][0].update(lower=2,upper=1)
    with pytest.raises(ValueError):ProblemSpec.model_validate(d)
    d=p.model_dump(mode="json");d["linear_rows"][0].update(lower=5,upper=4)
    with pytest.raises(ValueError):ProblemSpec.model_validate(d)

def test_dual_offset_and_missing_marginals(monkeypatch):
    p=load_example("F01-production");d=p.model_dump(mode="json")
    d["objectives"][0]["constant"]=123
    p=ProblemSpec.model_validate(d);r=solve(p)
    assert r.claim=="numerically_certified_global" and r["bound"]==pytest.approx(133)
    monkeypatch.setattr(solver.optimize,"linprog",lambda *a,**k:SimpleNamespace(status=0,success=True,message="missing dual",x=np.array([2.,2.])))
    q=solve(p)
    assert q.claim=="solver_reported_optimum" and q["certificate"]["verified"] is False
    assert q["bound"] is None

def test_mixed_domain_and_fixed_coordinate():
    p=ProblemSpec.model_validate(dict(schema_version="1.0",id="mixed",revision=1,title="Mixed",variables=[dict(id="x",name="x",kind="integer",lower=1,upper=1),dict(id="y",name="y",kind="binary",lower=.2,upper=1),dict(id="z",name="z",kind="continuous",lower=0,upper=3)],objectives=[dict(id="f",sense="max",kind="linear",coefficients=[1,2,3],constant=-4)],linear_rows=[dict(id="cap",coefficients=[1,1,1],lower=None,upper=4)]))
    r=solve(p)
    assert r.candidate_state=="feasible" and r.candidate.x==pytest.approx([1,1,2])
    assert r.candidate.objective_values==pytest.approx([5])
    d=p.model_dump(mode="json");d["objectives"][0].update(kind="expression",coefficients=[],expression="x*x")
    q=solve(d,SolveRequest(method_id="highs-milp"))
    assert q.termination=="unsupported"
    with pytest.raises(ValueError):relaxation_evidence(p,dict(r,model_hash="0"*64))
    with pytest.raises(ValueError):enumerate_discrete(load_example("F05-knapsack"),cap=2)

def test_injected_nonlinear_infeasibility(monkeypatch):
    p=load_example("F10-disk")
    monkeypatch.setattr(solver.optimize,"minimize",lambda *a,**k:SimpleNamespace(status=0,success=True,message="bad",x=np.array([2.,2.]),nit=1))
    r=solve(p,SolveRequest(method_id="slsqp"))
    assert r.candidate_state=="infeasible" and r.claim=="none"
    assert r["feasibility"]["max_violation"]>1

def test_fixed_scale_projection():
    d=load_example("F11-equality-qp").model_dump(mode="json")
    d["linear_rows"]=[]
    d["variables"][0].update(lower=0,upper=0,scale=.1)
    d["variables"][1].update(lower=-5,upper=5,scale=3)
    r=solve(d,SolveRequest(method_id="lbfgsb"))
    assert r.candidate_state=="feasible" and r.candidate.x==pytest.approx([0,2],abs=1e-7)
    bad=solve(d,SolveRequest(method_id="lbfgsb",initial_point=(1,)))
    assert bad.termination=="invalid_model"
