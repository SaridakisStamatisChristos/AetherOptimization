import json
from fractions import Fraction
import numpy as np
import pytest
from aetheroptimization import ProblemSpec, solve, import_csr, export_csr, derivative_audit
from aetheroptimization.audit import exact_vertices
from aetheroptimization.gallery import load_example
from aetheroptimization.project import ProjectStore
from aetheroptimization.experiments import relaxation_evidence

def test_raw_csr_contract():
    p=load_example("F01-production");c=export_csr(p);q=import_csr(p,c)
    assert solve(q).candidate_state=="feasible"
    assert solve(q)["candidate"]["objective_values"]==pytest.approx([10])
    assert export_csr(q)==c
    bad=dict(c,indptr=[0]+[len(c["indices"])+1]*(len(c["indptr"])-1))
    with pytest.raises(ValueError):import_csr(p,bad)

def test_fraction_vertex_oracle():
    p=load_example("F01-production");d=p.model_dump(mode="json")
    for v in d["variables"]:v["upper"]=100
    q=ProblemSpec.model_validate(d);oracle=exact_vertices(q)
    assert ["2","2"] in oracle["vertices"]
    assert Fraction(oracle["objective"])==10
    assert solve(q)["candidate"]["objective_values"][0]==pytest.approx(10)

def test_raw_provenance(tmp_path):
    p=load_example("F01-production");store=ProjectStore(tmp_path/"project Δ")
    raw=p.model_dump_json().encode()
    a,one=store.import_model(raw);b,two=store.import_model(json.dumps(json.loads(raw),indent=2).encode())
    assert a.model_hash==b.model_hash and one["raw_sha256"]!=two["raw_sha256"]
    assert (store.root/"sources"/one["raw_sha256"]/"original.json").read_bytes()==raw
    d=p.model_dump(mode="json");d["revision"]+=1;d["objectives"][0]["constant"]+=1
    store.save_model(ProblemSpec.model_validate(d))
    assert len(store.revisions(p.id))==2

def test_scaled_derivative_100():
    rng=np.random.default_rng(42)
    for _ in range(100):
        a=rng.uniform(.25,4,2);x=rng.uniform(-2,2,2)
        p=ProblemSpec.model_validate(dict(schema_version="1.0",id="q",revision=1,title="Scaled QP",variables=[dict(id=f"x{i}",name=f"x{i}",kind="continuous",lower=-4,upper=4,scale=float(a[i])) for i in range(2)],objectives=[dict(id="f",sense="min",kind="quadratic",coefficients=[1,2],matrix=[[4,1],[1,3]])]))
        r=derivative_audit(p,x)
        assert r["passed"]
        assert r["scaled_gradient"]==pytest.approx((np.array([[4,1],[1,3]])@x+np.array([1,2]))*a,rel=1e-5,abs=1e-6)

def test_relaxation_rechecks_objective():
    p=ProblemSpec.model_validate(dict(schema_version="1.0",id="integer",revision=1,title="Integer",variables=[dict(id="x",name="x",kind="integer",lower=0,upper=3)],objectives=[dict(id="f",sense="max",kind="linear",coefficients=[1])],linear_rows=[dict(id="cap",coefficients=[1],lower=None,upper=1.5)]))
    r=solve(p);before=relaxation_evidence(p,r)
    forged=dict(r,candidate=dict(r["candidate"],objective_values=[999]))
    assert relaxation_evidence(p,forged)["gap"]==before["gap"]
