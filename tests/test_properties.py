import math
from itertools import product
import numpy as np
import pytest
from hypothesis import given,settings,strategies as st
from aetheroptimization import ProblemSpec,SolveRequest,solve,verify_result
from aetheroptimization.gallery import load_example
from aetheroptimization.experiments import enumerate_discrete,relax,nondominated
from aetheroptimization.tables import export_table,import_table
from aetheroptimization.geometry import clip_polygon
from aetheroptimization.evaluation import Evaluator,gradient
from aetheroptimization.certificates import lp_dual
from types import SimpleNamespace

@settings(max_examples=100,deadline=None)
@given(st.integers(-100,100),st.integers(1,100),st.integers(0,100))
def test_lp_sign_offset_and_row_order(offset,scale,extra):
    p=load_example("F01-production");d=p.model_dump(mode="json")
    d["objectives"][0]["constant"]=offset
    d["linear_rows"][0]["coefficients"]=[scale,scale];d["linear_rows"][0]["upper"]=4*scale
    if extra%2:d["linear_rows"].reverse()
    r=solve(d)
    assert r["candidate_state"]=="feasible"
    assert r["candidate"]["objective_values"]==pytest.approx([10+offset])
    d["objectives"][0]["sense"]="min";d["objectives"][0]["coefficients"]=[-3,-2];d["objectives"][0]["constant"]=-offset
    r=solve(d)
    assert r["candidate"]["objective_values"]==pytest.approx([-10-offset])

@settings(max_examples=100,deadline=None)
@given(st.lists(st.integers(1,10),min_size=4,max_size=4),st.lists(st.integers(-8,12),min_size=4,max_size=4),st.integers(0,30))
def test_binary_exhaustive(weights,profits,capacity):
    p=load_example("F05-knapsack").model_dump(mode="json")
    p["variables"].append(dict(id="x3",name="x3",kind="binary",lower=0,upper=1))
    p["objectives"][0]["coefficients"]=profits;p["linear_rows"][0]["coefficients"]=weights;p["linear_rows"][0]["upper"]=capacity
    p=ProblemSpec.model_validate(p);ref=enumerate_discrete(p);r=solve(p)
    assert r["candidate_state"]=="feasible"
    assert r["candidate"]["objective_values"][0]==pytest.approx(float(ref["objective"]))

@settings(max_examples=100,deadline=None)
@given(st.floats(min_value=-1e-4,max_value=1e-4,allow_nan=False,allow_infinity=False))
def test_tolerance_monotone(delta):
    from aetheroptimization.model import Tolerances
    p=load_example("F06-integer-gap")
    loose=verify_result(p,[1+delta],Tolerances(integrality=1e-4))
    tight=verify_result(p,[1+delta],Tolerances(integrality=1e-7))
    assert tight["state"]!="feasible" or loose["state"]=="feasible"

@settings(max_examples=100,deadline=None)
@given(st.lists(st.tuples(st.integers(-5,5),st.integers(-5,5)),min_size=1,max_size=20))
def test_dominance(points):
    out=nondominated(points,["min","max"])
    expected=[]
    for i,(a,b) in enumerate(points):
        if (a,b) in points[:i]:continue
        if not any(x<=a and y>=b and (x<a or y>b) for x,y in points):expected.append(i)
    assert out==expected

def test_derivative_independent():
    p=load_example("F08-rosenbrock");ev=Evaluator(p)
    for x,y in np.random.default_rng(42).uniform(-2,2,(30,2)):
        g=gradient(p,[x,y],ev.value)
        ref=np.array([-400*x*(y-x*x)+2*(x-1),200*(y-x*x)])
        assert np.allclose(g,ref,rtol=1e-5,atol=1e-5)

def test_dual_falsification():
    p=load_example("F01-production")
    raw=SimpleNamespace(ineqlin=SimpleNamespace(marginals=[2,1,0]),eqlin=SimpleNamespace(marginals=[]),lower=SimpleNamespace(marginals=[0,0]),upper=SimpleNamespace(marginals=[0,0]))
    from aetheroptimization.model import Tolerances
    assert not lp_dual(p,np.array([2.,2.]),raw,Tolerances())["verified"]

def test_table_geometry_sparse():
    p=load_example("F01-production")
    q=import_table(export_table(p))
    assert solve(q)["candidate"]["objective_values"]==pytest.approx([10])
    geometry=clip_polygon(p,[0,4,0,4])
    assert geometry["kind"]=="polygon" and [2.,2.] in geometry["vertices"]
    p=load_example("F16-degenerate")
    assert clip_polygon(p,[0,2,0,2])["kind"]=="line"
    d=p.model_dump(mode="json");d["linear_rows"][0]["coefficients"]={"indices":[0,1],"data":[1.,1.]}
    assert solve(d)["candidate"]["objective_values"]==pytest.approx([1])
