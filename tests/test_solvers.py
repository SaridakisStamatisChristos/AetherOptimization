from itertools import product
import numpy as np
import pytest
from aetheroptimization import ProblemSpec,SolveRequest,solve

def make(c,rows=(),bounds=None,kind="continuous",sense="min",constant=0):
    bounds=bounds or [(None,None)]*len(c)
    return ProblemSpec.model_validate(dict(schema_version="1.0",id="case",revision=1,title="Fixture",variables=[dict(id="x"+str(i),name="x"+str(i),kind=kind,lower=l,upper=u) for i,(l,u) in enumerate(bounds)],objectives=[dict(id="f",sense=sense,kind="linear",coefficients=c,constant=constant)],linear_rows=[dict(id="r"+str(i),coefficients=a,lower=l,upper=u) for i,(a,l,u) in enumerate(rows)]))

def test_f01():
    p=make([3,2],[([1,1],None,4),([1,0],None,2),([0,1],None,3)],[(0,None)]*2,sense="max")
    r=solve(p)
    assert r["candidate_state"]=="feasible"
    assert r["candidate"]["objective_values"]==pytest.approx([10])
    assert r["claim"]=="numerically_certified_global"
    assert [v["multiplier"] for v in r["certificate"]["inequalities"]]==pytest.approx([2,1,0])
    assert r["gap"]["absolute"]==pytest.approx(0)

def test_f02():
    p=make([1,2],[([1,1],1,1)],[(None,-1),(None,None)])
    r=solve(p)
    assert r["candidate"]["x"]==pytest.approx([-1,2])
    assert r["candidate"]["objective_values"]==pytest.approx([3])
    assert r["claim"]=="numerically_certified_global"

def test_f03_f04():
    r=solve(make([1],[([1],None,0),([-1],None,-1)]))
    assert r["termination"]=="infeasible_reported" and r["candidate"] is None
    r=solve(make([-1],bounds=[(0,None)]))
    assert r["termination"]=="unbounded_reported" and r["claim"]=="none"

def test_f05_f06():
    p=make([3,4,5],[([2,3,4],None,5)],[(0,1)]*3,kind="binary",sense="max")
    ref=max(sum(a*b for a,b in zip([3,4,5],x)) for x in product((0,1),repeat=3) if sum(a*b for a,b in zip([2,3,4],x))<=5)
    r=solve(p)
    assert r["candidate"]["objective_values"]==pytest.approx([ref])
    r=solve(make([1],bounds=[(0,1.5)],kind="integer",sense="max",constant=10))
    assert r["candidate"]["objective_values"]==pytest.approx([11])

def expression(expr,bounds,initial=None,rows=()):
    p=make([0]*len(bounds),bounds=bounds).model_dump(mode="json")
    p["objectives"]=[dict(id="f",sense="min",kind="expression",expression=expr)]
    p["nonlinear_rows"]=list(rows)
    if initial:
        for v,x in zip(p["variables"],initial):v["initial"]=x
    return ProblemSpec.model_validate(p)

def test_f07_f08_f09():
    r=solve(expression("(x0-2)**2+1",[(-2,5)]),SolveRequest(method_id="scalar-bounded"))
    assert r["candidate"]["objective_values"]==pytest.approx([1],abs=1e-8)
    r=solve(expression("100*(x1-x0**2)**2+(1-x0)**2",[(None,None)]*2,[-1.2,1]),SolveRequest(method_id="bfgs"))
    assert r["candidate"]["objective_values"][0]<=1e-8
    r=solve(expression("(x0-3)**2",[(0,1)]),SolveRequest(method_id="lbfgsb"))
    assert r["candidate"]["x"]==pytest.approx([1])
    assert r["candidate"]["objective_values"]==pytest.approx([4])

def test_f10_f11_f12():
    r=solve(expression("-x0",[(-2,2)]*2,[.5,0],[dict(id="disk",expression="x0*x0+x1*x1",lower=None,upper=1)]),SolveRequest(method_id="slsqp"))
    assert r["candidate_state"]=="feasible"
    assert r["candidate"]["objective_values"]==pytest.approx([-1],abs=1e-6)
    p=make([-1,-2],[([1,1],1,1)]).model_dump(mode="json")
    p["objectives"]=[dict(id="f",sense="min",kind="quadratic",coefficients=[-1,-2],matrix=[[1,0],[0,1]],constant=2.5)]
    r=solve(p,SolveRequest(method_id="qp-small"))
    assert r["candidate"]["objective_values"]==pytest.approx([1],abs=1e-7)
    p["objectives"][0]["matrix"][1][1]=-1
    assert solve(p,SolveRequest(method_id="qp-small"))["termination"]=="unsupported"

def test_f13_budget():
    p=expression("20+x0**2+x1**2-10*cos(6.283185307179586*x0)-10*cos(6.283185307179586*x1)",[(-5.12,5.12)]*2)
    req=SolveRequest(method_id="differential-evolution",seed=42,max_evaluations=4000,max_iterations=199)
    a=solve(p,req); b=solve(p,req)
    assert a["candidate_state"]=="feasible"
    assert a["candidate"]["objective_values"][0]<=1
    assert a["candidate"]==b["candidate"]
    assert a["counts"]["objective"]<=4000
    assert a["claim"]=="best_observed"

def test_f16():
    r=solve(make([1,1],[([1,1],1,1)],[(0,None)]*2))
    assert r["candidate"]["objective_values"]==pytest.approx([1])
