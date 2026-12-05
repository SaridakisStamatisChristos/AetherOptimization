import pytest
from aetheroptimization import SolveRequest,solve,capabilities
from aetheroptimization.gallery import load_example

def test_option_allowlist():
    p=load_example("F07-scalar")
    assert "xatol" in capabilities(p)["scalar-bounded"]["options"]
    with pytest.raises(ValueError):SolveRequest(method_id="scalar-bounded",options={"arbitrary":1})
    with pytest.raises(ValueError):SolveRequest(method_id="auto",options={"xatol":1e-6})
    r=solve(p,SolveRequest(method_id="scalar-bounded",options={"xatol":1e-7}))
    assert r.candidate_state=="feasible"
    assert r["request"]["options"]=={"xatol":1e-7}

def test_constraint_cap():
    p=load_example("F10-disk")
    r=solve(p,SolveRequest(method_id="slsqp",max_constraint_evaluations=1))
    assert r["counts"]["constraint"]<=1
    assert r.termination=="evaluation_limit"
    assert r.claim in ("none","feasible_only")
