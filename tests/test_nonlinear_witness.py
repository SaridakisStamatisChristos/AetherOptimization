import numpy as np
from aetheroptimization.model import ProblemSpec,SolveRequest
from aetheroptimization.solver import solve
from aetheroptimization.gallery import load_example
from aetheroptimization.certificates import nonlinear_stationarity
from aetheroptimization.model import Tolerances
def test_disk_first_order_only():
    from aetheroptimization.gallery import examples
    p=load_example(next(x for x in examples() if x.startswith("F10-")))
    r=solve(p,SolveRequest(method_id="slsqp"))
    assert r.candidate_state=="feasible"
    assert r.claim in ("local_stationary","feasible_only")
    assert r["certificate"]["kind"]=="nonlinear_kkt"
    assert r.claim!="numerically_certified_global"
def test_degenerate_active_constraint():
    p=ProblemSpec.model_validate(dict(schema_version="1.0",id="degenerate",revision=1,title="Degenerate",variables=[dict(id="x",name="x",kind="continuous",lower=None,upper=None)],objectives=[dict(id="f",sense="min",kind="expression",expression="x*x")],nonlinear_rows=[dict(id="r",expression="x*x",lower=None,upper=0)]))
    cert=nonlinear_stationarity(p,np.array([0.]),Tolerances(),lambda x:np.array([0.]),lambda i,x:np.array([0.]),lambda i,x:0.)
    assert not cert["verified"] and not cert["licq_numerical"]
