import json
import pytest
from aetheroptimization import SolveRequest,solve
from aetheroptimization.gallery import load_example
from aetheroptimization.experiments import pareto,sweep,child_seed,nondominated
from aetheroptimization.cli import main
from aetheroptimization.sensitivity import rhs_sensitivity

def test_pareto_total_budget_and_duplicates():
    p=load_example("F14-tradeoff")
    r=pareto(p,epsilons=[0,.5,.5,1],request=SolveRequest(seed=3,max_evaluations=100),total_evaluations=12)
    assert r["budget"]["charged_evaluations"]==12
    assert r["duplicate_groups"]==[[1,2]]
    assert r["nondominated"]==[0,1,3]
    assert len({x["seed"] for x in r["points"]})==4
    for i,x in enumerate(r["points"]):
        assert x["seed"]==child_seed(3,["pareto",i,x["configuration"]])
        assert x["result"]["request"]["max_evaluations"]==3
    with pytest.raises(ValueError):pareto(p,epsilons=[0,.5,1],total_evaluations=2)
    for scales in ([0,1],[-1,1]):
        with pytest.raises(ValueError):pareto(p,weights=[[.5,.5]],scales=scales)

def test_unsupported_nondominated_reference():
    points=[(0,2),(1,1.5),(2,0),(2,2)]
    assert nondominated(points,["min","min"])==[0,1,2]
    for i in range(1001):
        w=i/1000;values=[w*x+(1-w)*y for x,y in points]
        assert values[1]>min(values[0],values[2])
    assert nondominated([(0,2),(1,3),(1,1)],["min","max"])==[0,1]

def test_sweep_all_infeasible():
    p=load_example("F15-capacity");r=sweep(p,"capacity",[-3,-2,-1],SolveRequest(seed=3))
    assert r["feasible_count"]==0 and r["status_histogram"]=={"infeasible_reported":3}
    assert all(x["result"]["candidate"] is None for x in r["runs"])

def test_cli_pareto_and_resume(tmp_path,capsys):
    path=tmp_path/"model.json";p=load_example("F14-tradeoff");path.write_text(p.model_dump_json(),encoding="utf-8")
    out=tmp_path/"pareto.json"
    assert main(["pareto",str(path),"--weights","[[1,0],[0,1]]","--scales","[1,1]","--seed","3","--total-evaluations","20","--output",str(out)])==0
    data=json.loads(capsys.readouterr().out)
    assert data["nondominated"]==[0,1] and data["budget"]["charged_evaluations"]==20
    p=load_example("F15-capacity");path.write_text(p.model_dump_json(),encoding="utf-8")
    out=tmp_path/"sweep.json";again=tmp_path/"resume.json"
    args=["sweep",str(path),"--parameter","capacity","--values","1,2,3","--seed","3","--total-evaluations","30"]
    assert main(args+["--output",str(out)])==0;capsys.readouterr()
    assert main(args+["--resume",str(out),"--output",str(again)])==0
    data=json.loads(capsys.readouterr().out)
    assert all(r["reused"] for r in data["runs"]) and data["budget"]["charged_evaluations"]==30

def test_sensitivity_active_set_transition():
    p=load_example("F01-production");r=solve(p)
    local=rhs_sensitivity(p,r,"r0","upper",.01)
    assert local["predicted_local_slope"]==pytest.approx(2)
    assert local["observed_slope"]==pytest.approx(2)
    assert local["same_active_set_at_tested_endpoints"]
    changed=rhs_sensitivity(p,r,"r0","upper",4)
    assert not changed["same_active_set_at_tested_endpoints"]
