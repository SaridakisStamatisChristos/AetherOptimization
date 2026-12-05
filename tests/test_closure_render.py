import pytest
from aetheroptimization import ProblemSpec, solve
from aetheroptimization.render import plot_data,figure_bytes
from aetheroptimization.gallery import load_example

def test_explicit_slice_and_domain():
    p=ProblemSpec.model_validate(dict(schema_version="1.0",id="three",revision=1,title="Three dimensions",variables=[dict(id=f"x{i}",name=f"x{i}",kind="continuous",lower=0,upper=2) for i in range(3)],objectives=[dict(id="f",sense="min",kind="linear",coefficients=[1,2,3])]))
    r=solve(p)
    with pytest.raises(ValueError):plot_data(p,r,"landscape")
    with pytest.raises(ValueError):plot_data(p,r,"landscape",axes=["x0","x1"],fixed={})
    raw,d=figure_bytes(p,r,"landscape","svg",samples=5,axes=["x0","x1"],fixed={"x2":1})
    assert d["z"][0][0]==3
    assert d["z"][-1][-1]==9
    assert d["candidate"] is None
    assert d["fixed_coordinates"]=={"x2":1}
    assert d["render_evaluations"]==25
    assert b"<svg" in raw

def test_plot_no_fake_candidate():
    p=load_example("F03-infeasible");r=solve(p)
    d=plot_data(p,r,"landscape",samples=5)
    assert d["candidate"] is None
