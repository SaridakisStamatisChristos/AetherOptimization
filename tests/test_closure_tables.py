import pytest
from aetheroptimization import ProblemSpec,solve
from aetheroptimization.gallery import load_example
from aetheroptimization.tables import export_table,import_table

def test_full_coefficient_roundtrip():
    d=load_example("F15-capacity").model_dump(mode="json")
    d["variables"][0]["name"]="=malicious()";d["variables"][0]["initial"]=0
    d["variables"][0]["unit"]="'mass"
    d["linear_rows"][0]["coefficients"]={"indices":[0,1],"data":[1,1]}
    p=ProblemSpec.model_validate(d);raw=export_table(p)
    assert "'=malicious()" in raw
    assert import_table(raw).model_hash==p.model_hash
    assert solve(import_table(raw))["candidate"]["objective_values"]==solve(p)["candidate"]["objective_values"]

def test_transport_reference():
    p=load_example("T01-transport")
    assert solve(p)["candidate"]["objective_values"]==pytest.approx([115])
    assert import_table(export_table(p)).model_hash==p.model_hash
