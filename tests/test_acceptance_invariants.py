import json
from types import SimpleNamespace
import pytest
import numpy as np
from hypothesis import given,settings,strategies as st
from aetheroptimization import ProblemSpec,SolveRequest,solve,verify_result
from aetheroptimization.gallery import load_example
from aetheroptimization.model import strict_loads,canonical_bytes
from aetheroptimization.project import save_run,load_run,digest
from aetheroptimization import solver

def test_strict_json_overflow_and_budget_types():
    with pytest.raises(ValueError):strict_loads('{"x":1e999}')
    for value in (True,"100",1.5):
        with pytest.raises(ValueError):SolveRequest(max_evaluations=value)

@settings(max_examples=100,deadline=None)
@given(st.permutations([0,1]),st.permutations([0,1,2]),st.integers(-100,100))
def test_column_row_identity_permutation(cols,rows,offset):
    p=load_example("F01-production");d=p.model_dump(mode="json")
    d["variables"]=[d["variables"][i] for i in cols]
    d["objectives"][0]["coefficients"]=[p.objectives[0].coefficients[i] for i in cols]
    d["objectives"][0]["constant"]=offset
    d["linear_rows"]=[d["linear_rows"][i] for i in rows]
    for r in d["linear_rows"]:r["coefficients"]=[r["coefficients"][i] for i in cols]
    q=ProblemSpec.model_validate(d);r=solve(q)
    assert r.candidate_state=="feasible"
    assert r.candidate.objective_values[0]==pytest.approx(10+offset)
    back=[r.candidate.x[cols.index(i)] for i in range(2)]
    assert verify_result(p,back)["state"]=="feasible"
    assert ProblemSpec.model_validate_json(q.model_dump_json()).model_hash==q.model_hash

@pytest.mark.parametrize("status,expected",[(2,"infeasible_reported"),(3,"unbounded_reported")])
def test_provider_no_solution_status_does_not_publish_spurious_x(monkeypatch,status,expected):
    monkeypatch.setattr(solver.optimize,"linprog",lambda *a,**k:SimpleNamespace(status=status,success=False,message=expected,x=np.array([2.,2.])))
    r=solve(load_example("F01-production"))
    assert r.termination==expected and r.candidate is None and r.claim=="none"
    assert r["warnings"]

def test_rehashed_forged_result_is_not_valid_history(tmp_path):
    p=load_example("F01-production");r=solve(p);root=tmp_path/"run";save_run(root,p,r)
    r["candidate"]["x"]=[9,9]
    raw=canonical_bytes(r);(root/"result.json").write_bytes(raw)
    manifest=json.loads((root/"manifest.json").read_bytes());manifest["files"]["result.json"]=digest(raw)
    (root/"manifest.json").write_bytes(canonical_bytes(manifest))
    with pytest.raises(ValueError,match="original-model"):load_run(root)

def test_ill_conditioned_warning():
    d=load_example("F01-production").model_dump(mode="json")
    d["linear_rows"][0]["coefficients"]=[1e12,1e12]
    d["linear_rows"][0]["upper"]=4e12
    d["objectives"][0]["coefficients"]=[3,2e-6]
    r=solve(d)
    assert any("ill-conditioned" in w for w in r["warnings"])
    if r.candidate_state!="feasible":assert r.claim=="none"
