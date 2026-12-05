import pytest
from aetheroptimization import ProblemSpec, SolveRequest, solve
from aetheroptimization.gallery import load_example
from aetheroptimization.render import plot_data,figure_bytes
from aetheroptimization import solver
from types import SimpleNamespace
import numpy as np

def test_discrete_plot_samples_only_integers():
    p=load_example("F06-integer-gap");r=solve(p)
    raw,d=figure_bytes(p,r,"feasible-region","png",samples=81)
    assert d["x"]==[0,1] and d["render_evaluations"]==2
    assert raw.startswith(bytes.fromhex("89504e470d0a1a0a"))

def test_invalid_candidate_never_plotted_as_feasible(monkeypatch):
    p=load_example("F01-production")
    monkeypatch.setattr(solver.optimize,"linprog",lambda *a,**k:SimpleNamespace(status=0,success=True,message="bad",x=np.array([9.,9.])))
    r=solve(p)
    assert r.candidate_state=="infeasible"
    assert plot_data(p,r,"landscape",samples=5)["candidate"] is None

def test_masked_domain():
    p=ProblemSpec.model_validate(dict(schema_version="1.0",id="log",revision=1,title="Log domain",variables=[dict(id="x",name="x",kind="continuous",lower=-1,upper=2)],objectives=[dict(id="f",sense="min",kind="expression",expression="log(x)")]))
    r=solve(p,SolveRequest(method_id="scalar-bounded"))
    d=plot_data(p,r,"landscape",samples=7)
    assert d["z"][0] is None and not d["feasible"][0]
    assert d["z"][-1]==pytest.approx(np.log(2))
