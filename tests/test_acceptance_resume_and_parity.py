import json
import pytest
import numpy as np
from aetheroptimization import SolveRequest,solve,capabilities
from aetheroptimization.gallery import load_example
from aetheroptimization import experiments,audit
from aetheroptimization.cli import main
from aetheroptimization.project import save_run,load_run

def test_interrupted_child_resume_keeps_prior_attempt(monkeypatch):
    p=load_example("F15-capacity");q=SolveRequest(seed=12,max_evaluations=10)
    real=experiments.solve
    def interrupted(model,req):
        r=real(model,req)
        if model.parameters["capacity"]==2:
            r["termination"]="time_limit";r["claim"]="feasible_only";r["certificate"]=None;r["bound"]=None;r["gap"]=None
        return r
    monkeypatch.setattr(experiments,"solve",interrupted)
    first=experiments.sweep(p,"capacity",[1,2,3],q,total_evaluations=40)
    assert first["budget"]["charged_evaluations"]==30
    monkeypatch.setattr(experiments,"solve",real)
    second=experiments.sweep(p,"capacity",[1,2,3],q,total_evaluations=40,resume=first)
    assert second["budget"]["charged_evaluations"]==40
    assert second["runs"][0]["reused"] and second["runs"][2]["reused"]
    retry=second["runs"][1]
    assert retry["result"]["run_id"]!=first["runs"][1]["result"]["run_id"]
    assert retry["previous_attempts"][0]["result"]["run_id"]==first["runs"][1]["result"]["run_id"]
    assert retry["result"]["termination"]=="completed"

def test_derivative_falsification(monkeypatch):
    p=load_example("F11-equality-qp")
    monkeypatch.setattr(audit,"gradient",lambda *a:np.array([100.,100.]))
    assert audit.derivative_audit(p,[0.,1.])["passed"] is False

def test_registry_positive_negative_capabilities():
    fixtures={"highs-lp":"F01-production","highs-milp":"F05-knapsack","scalar-bounded":"F07-scalar","bfgs":"F08-rosenbrock","lbfgsb":"F09-boundary","slsqp":"F10-disk","qp-small":"F11-equality-qp","multistart":"F13-rastrigin","differential-evolution":"F13-rastrigin"}
    bad=load_example("F14-tradeoff")
    for method,fixture in fixtures.items():
        assert capabilities(load_example(fixture))[method]["available"]
        assert not capabilities(bad)[method]["available"]
        assert solve(bad,SolveRequest(method_id=method)).termination=="unsupported"

def test_exchange_and_experiment_render(tmp_path,capsys):
    p=load_example("F01-production");r=solve(p);root=tmp_path/"run";save_run(root,p,r)
    ex=tmp_path/"exchange";restored=tmp_path/"restored"
    assert main(["exchange","export",str(root),"--output",str(ex)])==0;capsys.readouterr()
    assert main(["exchange","import",str(ex),"--output",str(restored)])==0;capsys.readouterr()
    assert load_run(restored)[1]==r
    p=load_example("F08-rosenbrock");model=tmp_path/"model.json";model.write_text(p.model_dump_json(),encoding="utf-8")
    experiment=tmp_path/"compare.json";out=tmp_path/"comparison.svg"
    assert main(["compare",str(model),"--methods","bfgs,lbfgsb","--seed","42","--output",str(experiment)])==0;capsys.readouterr()
    assert main(["render",str(experiment),"--child","0","--output",str(out)])==0
    assert "<svg" in out.read_text(encoding="utf-8")
