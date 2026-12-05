import pytest
from aetheroptimization import solve
from aetheroptimization.gallery import load_example,examples
from aetheroptimization.experiments import pareto,sweep,enumerate_discrete,relaxation_evidence
from aetheroptimization.project import save_run,load_run,export_exchange,import_exchange

def test_f14():
    p=load_example("F14-tradeoff");r=pareto(p,epsilons=[0,.5,1])
    assert len(r["nondominated"])==3
    assert [v["original_feasibility"]["objective_values"][0] for v in r["points"]]==pytest.approx([1,.5,0])

def test_f15():
    p=load_example("F15-capacity");r=sweep(p,"capacity",[1,2,3,4,5])
    assert [v["result"]["candidate"]["objective_values"][0] for v in r["runs"]]==pytest.approx([3,6,8,10,12])
    assert len({v["result"]["model_hash"] for v in r["runs"]})==5

def test_relaxation():
    p=load_example("F06-integer-gap");r=solve(p)
    assert enumerate_discrete(p)["objective"]=="1"
    assert relaxation_evidence(p,r)["gap"]["absolute"]==pytest.approx(.5)

def test_storage(tmp_path):
    p=load_example("F01-production");r=solve(p);root=tmp_path/"space α"
    save_run(root,p,r)
    assert load_run(root)[0].model_hash==p.model_hash
    assert load_run(root)[1]==r
    with pytest.raises(FileExistsError):save_run(root,p,r)
    (root/"result.json").write_text("{}")
    with pytest.raises(ValueError):load_run(root)
    ex=tmp_path/"exchange";export_exchange(ex,p,r)
    assert import_exchange(ex)[1]==r

def test_gallery():
    assert len(examples())>=15
    for name in examples():assert load_example(name).id
