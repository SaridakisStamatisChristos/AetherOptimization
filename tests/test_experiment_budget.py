import numpy as np
import pytest
from aetheroptimization import solve,SolveRequest,ProblemSpec
from aetheroptimization.gallery import load_example
from aetheroptimization.experiments import sweep_grid,compare
from aetheroptimization.sensitivity import rhs_sensitivity
from aetheroptimization.publication import publication_data

def test_local_sensitivity():
    p=load_example("F01-production");r=solve(p)
    s=rhs_sensitivity(p,r,"r0","upper",.01)
    assert s["predicted_local_slope"]==pytest.approx(2)
    assert s["observed_slope"]==pytest.approx(2)
    assert s["same_active_set_at_tested_endpoints"]

def test_grid_resume():
    d=load_example("F15-capacity").model_dump(mode="json")
    d["parameters"]["limit"]=2
    d["metadata"]["aether.parameter_bindings"]["limit"]=[dict(kind="row",id="r1",side="upper")]
    p=ProblemSpec.model_validate(d);req=SolveRequest(seed=42)
    axes={"capacity":[3,4],"limit":[1,2]}
    r=sweep_grid(p,axes,req,total_evaluations=1000)
    assert len(r["runs"])==4 and r["feasible_count"]==4
    assert r["budget"]["allocated_per_run"]==250
    q=sweep_grid(p,axes,req,total_evaluations=1000,resume=r)
    assert all(x["reused"] for x in q["runs"])
    assert [x["result"]["run_id"] for x in q["runs"]]==[x["result"]["run_id"] for x in r["runs"]]
    with pytest.raises(ValueError):sweep_grid(p,{"capacity":[9]},req,resume=r)

def test_compare_and_publication(tmp_path):
    p=load_example("F08-rosenbrock")
    r=compare(p,["bfgs","lbfgsb"],SolveRequest(seed=5),total_evaluations=4000)
    assert all(v["request"]["max_evaluations"]==2000 for v in r["runs"])
    m=publication_data(p,r["runs"][0],tmp_path/"pub")
    assert len(m["files"])==6
    with np.load(tmp_path/"pub"/"arrays.npz",allow_pickle=False) as data:
        assert data["x"].shape==(2,)
