import pytest
from aetheroptimization.model import ProblemSpec
from aetheroptimization.expression import compile_expression,DomainError
from aetheroptimization.verify import verify,gap

def problem():
    return dict(schema_version="1.0",id="test",revision=1,title="Test",variables=[dict(id="x",name="X",kind="integer",lower=-2,upper=2)],objectives=[dict(id="f",sense="max",kind="linear",coefficients=[2],constant=3)])

def test_model_and_verification():
    p=ProblemSpec.model_validate(problem())
    assert verify(p,[-1])["objective_values"]==[1]
    assert verify(p,[1.5])["state"]=="infeasible"
    assert verify(p,[float("nan")])["state"]=="invalid"
    assert verify(p,None)["state"]=="absent"
    assert p.model_hash==p.snapshot().model_hash
    assert gap(10,12,"max")["absolute"]==2
    assert gap(10,9,"max") is None

@pytest.mark.parametrize("source",["__import__('os')","x.__class__","[x]","(lambda: 1)()","x[0]"])
def test_ast(source):
    with pytest.raises(ValueError):
        compile_expression(source,{"x"})

def test_domain():
    f=compile_expression("log(x)+2*x**2",{"x"})
    assert f({"x":1})==2
    with pytest.raises(DomainError):
        f({"x":-1})
