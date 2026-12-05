import json
import subprocess
import sys
import pytest

def run(*args):
    return subprocess.run([sys.executable,"-m","aetheroptimization",*map(str,args)],capture_output=True,text=True,timeout=60)
def test_cli_installed(tmp_path):
    p=tmp_path/"model α.json";r=tmp_path/"run space"
    assert run("examples","copy","F01-production",p).returncode==0
    a=run("solve",p,"--method","highs-lp","--output",r,"--require-claim","numerical-global")
    assert a.returncode==0,a.stderr
    assert json.loads(a.stdout)["candidate"]["objective_values"]==pytest.approx([10])
    assert run("solve",p,"--output",r).returncode==6
    p=tmp_path/"infeasible.json"
    assert run("examples","copy","F03-infeasible",p).returncode==0
    a=run("solve",p,"--output",tmp_path/"failed")
    assert a.returncode==4 and json.loads(a.stdout)["termination"]=="infeasible_reported"
