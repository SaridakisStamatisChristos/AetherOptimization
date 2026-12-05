"""Exercise the installed wheel outside the checkout, including Unicode paths."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

def main():
    with tempfile.TemporaryDirectory(prefix="Aether test Ω ") as root:
        def run(*args):
            return subprocess.check_output([sys.executable,"-I","-m","aetheroptimization",*args],cwd=root,text=True,encoding="utf-8")
        subprocess.check_call([sys.executable,"-I","-c","import sys,aetheroptimization; assert not {'fastapi','matplotlib','uvicorn'} & set(sys.modules)"],cwd=root)
        assert json.loads(run("doctor","--json"))["capabilities"]
        assert "F01-production" in json.loads(run("examples","list"))
        run("examples","copy","F01-production","model.json")
        result=json.loads(run("solve","model.json","--method","highs-lp","--require-claim","numerical-global","--output","run"))
        assert result["candidate_state"]=="feasible"
        assert abs(result["candidate"]["objective_values"][0]-10)<1e-8
        assert Path(root,"run").exists()
        run("render","run","--plot","feasible-region","--format","svg","--output","figure.svg")
        assert "<svg" in Path(root,"figure.svg").read_text(encoding="utf-8")
if __name__=="__main__":main()
