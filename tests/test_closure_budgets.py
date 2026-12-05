import pytest
from aetheroptimization import ProblemSpec, SolveRequest, solve
from aetheroptimization.gallery import load_example
from aetheroptimization.experiments import sweep,pareto

def test_de_population_budget_preflight():
    p=load_example("F13-rastrigin")
    r=solve(p,SolveRequest(method_id="differential-evolution",seed=3,max_evaluations=3))
    assert r.termination=="evaluation_limit"
    assert r["counts"]["objective"]==3
    assert any("partial initialization" in w for w in r["warnings"])
    assert r.claim in ("best_observed","none")

def test_multistart_per_attempt_budget_and_trace():
    p=load_example("F13-rastrigin")
    r=solve(p,SolveRequest(method_id="multistart",seed=3,max_evaluations=64,max_iterations=4,max_trace_rows=3))
    assert sum(a["iteration_budget"] for a in r["attempts"])<=4
    assert sum(a["objective_calls"] for a in r["attempts"])<=64
    assert all(a["objective_calls"]<=a["evaluation_budget"] for a in r["attempts"])
    assert len(r["trace"])<=3
    assert r["trace"][0]["seq"]==1 and r["trace"][-1]["kind"]=="status"
    if r.candidate_state=="feasible":assert any(e["kind"]=="incumbent" for e in r["trace"])

def test_resume_does_not_renew_native_allocation():
    p=load_example("F15-capacity")
    r=sweep(p,"capacity",[1,2],SolveRequest(seed=2,max_evaluations=10),total_evaluations=20)
    s=sweep(p,"capacity",[1,2],SolveRequest(seed=2,max_evaluations=10),total_evaluations=20,resume=r)
    assert s["budget"]["charged_evaluations"]==20
    assert all(c["reused"] for c in s["runs"])
    assert s["budget"]["actual_seconds"]>=r["budget"]["actual_seconds"]
