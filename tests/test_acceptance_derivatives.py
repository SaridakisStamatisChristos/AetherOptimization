import math
import numpy as np
import pytest
from aetheroptimization import ProblemSpec,derivative_audit,SolveRequest,solve
from aetheroptimization.evaluation import Evaluator,gradient
from aetheroptimization.expression import DomainError,compile_expression
from aetheroptimization.gallery import load_example

def test_expression_gradient_analytic_oracle():
    p=load_example("F08-rosenbrock");ev=Evaluator(p)
    for x,y in np.random.default_rng(42).uniform(-2,2,(30,2)):
        expected=[-400*x*(y-x*x)+2*(x-1),200*(y-x*x)]
        g=ev.analytic_gradient([x,y])
        np.testing.assert_allclose(g,expected,rtol=1e-10,atol=1e-10)
        assert not g.flags.writeable
        assert derivative_audit(p,[x,y])["passed"]

def model(expr):
    d=load_example("F07-scalar").model_dump(mode="json");d["objectives"][0]["expression"]=expr
    return ProblemSpec.model_validate(d)

def test_declared_builtins_and_boundary():
    p=model("sin(x0)+cos(x0)+exp(x0)+log(x0)+sqrt(x0)+x0**3+abs(x0)")
    x=1.3;g=Evaluator(p).analytic_gradient([x])
    assert g[0]==pytest.approx(math.cos(x)-math.sin(x)+math.exp(x)+1/x+.5/math.sqrt(x)+3*x*x+1)
    assert derivative_audit(p,[x])["passed"]
    p=load_example("F09-boundary")
    r=derivative_audit(p,[1.])
    assert r["analytic"]==pytest.approx([-4])
    assert r["projected_gradient_inf"]==pytest.approx(0)
    with pytest.raises(DomainError):Evaluator(model("abs(x0)")).analytic_gradient([0])

def test_endpoint_scalar_and_hostile_expression(tmp_path):
    p=model("x0");r=solve(p,SolveRequest(method_id="scalar-bounded"))
    assert r.candidate.x==(-2.,)
    sentinel=tmp_path/"sentinel";sentinel.write_text("unchanged")
    for expr in ("__import__('os')", "x0.__class__", "unknown", "open('sentinel')", "-"*40+"x0"):
        with pytest.raises(ValueError):compile_expression(expr,{"x0"})
    assert sentinel.read_text()=="unchanged"
