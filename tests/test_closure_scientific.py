import numpy as np
import pytest
from aetheroptimization import ProblemSpec, SolveRequest, solve, verify_result, Tolerances
from aetheroptimization.gallery import load_example
from aetheroptimization.evaluation import Evaluator,gradient
from aetheroptimization.expression import compile_expression,DomainError

def test_independent_derivative_oracles():
    rng=np.random.default_rng(42)
    for name in ("F07-scalar","F08-rosenbrock","F11-equality-qp"):
        p=load_example(name);e=Evaluator(p)
        for _ in range(25):
            x=rng.uniform(-1.5,1.5,len(p.variables))
            if name.startswith("F07"):expected=2*(x-2)
            elif name.startswith("F08"):
                a,b=x;expected=np.array([-400*a*(b-a*a)+2*(a-1),200*(b-a*a)])
            else:expected=x-np.array([1.,2.])
            np.testing.assert_allclose(gradient(p,x,e.value),expected,rtol=1e-5,atol=1e-5)

@pytest.mark.parametrize("expr",["log(-1)","sqrt(-1)","1/0","exp(1000)"])
def test_domain_failures(expr):
    with pytest.raises(DomainError):compile_expression(expr,set())({})

def test_seeded_threshold_monotonicity():
    p=load_example("F01-production");rng=np.random.default_rng(10)
    tight=Tolerances(abs_factor=1e-9,relative=1e-9)
    loose=Tolerances(abs_factor=1e-6,relative=1e-6)
    for delta in rng.uniform(-1e-5,1e-5,150):
        x=[2,2+delta]
        if verify_result(p,x,tight)["state"]=="feasible":assert verify_result(p,x,loose)["state"]=="feasible"

def test_nonlinear_equality_oracle():
    p=ProblemSpec.model_validate(dict(schema_version="1.0",id="eq",revision=1,title="Equality",variables=[dict(id="x",name="x",kind="continuous",lower=0,upper=2)],objectives=[dict(id="f",sense="min",kind="linear",coefficients=[1])],nonlinear_rows=[dict(id="r",expression="x*x",lower=1,upper=1)]))
    r=solve(p,SolveRequest(method_id="slsqp",initial_point=(0.5,)))
    assert r.candidate_state=="feasible"
    assert r.candidate.x[0]==pytest.approx(1,abs=1e-7)

def test_repeated_seed_quality():
    p=load_example("F13-rastrigin");q=SolveRequest(method_id="differential-evolution",seed=42,max_iterations=199,max_evaluations=4000)
    a=solve(p,q);b=solve(p,q)
    assert a["candidate"]==b["candidate"] and a["counts"]==b["counts"]
    assert a.candidate_state=="feasible" and a.candidate.objective_values[0]<=1
