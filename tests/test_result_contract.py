import pytest
from aetheroptimization import solve,SolveRequest,SolveResult
from aetheroptimization.gallery import load_example
from aetheroptimization.result import ResultContract

def test_public_sdk_and_immutable_model():
    p=load_example("F15-capacity")
    with pytest.raises(TypeError):p.parameters["capacity"]=100
    with pytest.raises(TypeError):p.metadata["aether.parameter_bindings"]["capacity"][0]["side"]="lower"
    r=solve(p)
    assert isinstance(r,SolveResult)
    assert r.candidate_state=="feasible" and r.candidate.objective_values==pytest.approx((10,))
    assert r.candidate.x==pytest.approx((2,2))
    broken=dict(r);broken["candidate_state"]="absent"
    with pytest.raises(ValueError):ResultContract.model_validate(broken)

def test_trace_retention():
    p=load_example("F13-rastrigin")
    r=solve(p,SolveRequest(method_id="differential-evolution",seed=42,max_evaluations=100,max_trace_rows=3))
    assert len(r["trace"])==3
    assert r["trace"][0]["seq"]==1
    assert r["trace"][-1]["kind"]=="status"
    assert any(e["kind"]=="incumbent" and e["x"]==r["candidate"]["x"] for e in r["trace"])
