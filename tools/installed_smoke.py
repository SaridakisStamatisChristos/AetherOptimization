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
        from aetheroptimization import solve,SolveRequest
        from aetheroptimization.gallery import load_example
        from aetheroptimization.experiments import pareto,sweep
        from importlib.resources import files
        for name in ("model","request","result","trace"):
            assert files("aetheroptimization").joinpath("schemas",name+".schema.json").is_file()
        for fixture,method,value,code in [
            ("F02-free-equality","highs-lp",3,0),("F03-infeasible","highs-lp",None,4),("F04-unbounded","highs-lp",None,4),
            ("F05-knapsack","highs-milp",7,0),("F06-integer-gap","highs-milp",1,0),("F07-scalar","scalar-bounded",1,0),
            ("F08-rosenbrock","bfgs",0,0),("F09-boundary","lbfgsb",4,0),("F10-disk","slsqp",-1,0),
            ("F11-equality-qp","qp-small",1,0),("F12-indefinite-qp","qp-small",None,3),("F13-rastrigin","differential-evolution","quality",0),
            ("F16-degenerate","highs-lp",1,0),("T01-transport","highs-lp",115,0)]:
            run("examples","copy",fixture,fixture+".json")
            args=["--method",method,"--seed","42","--max-iterations","199" if value=="quality" else "1000","--max-evaluations","4000" if value=="quality" else "10000"]
            completed=subprocess.run([sys.executable,"-I","-m","aetheroptimization","solve",fixture+".json","--output",fixture,*args],cwd=root,text=True,encoding="utf-8",capture_output=True)
            assert completed.returncode==code,(fixture,completed.stderr,completed.stdout)
            actual=json.loads(completed.stdout)
            sdk=solve(load_example(fixture),SolveRequest(method_id=method,seed=42,max_iterations=199 if value=="quality" else 1000,max_evaluations=4000 if value=="quality" else 10000))
            assert (actual["termination"],actual["candidate_state"],actual["claim"])==(sdk.termination,sdk.candidate_state,sdk.claim)
            if value is None:assert actual["candidate"] is None
            elif value=="quality":assert actual["candidate"]["objective_values"][0]<=1 and actual["counts"]["objective"]<=4000
            else:assert abs(actual["candidate"]["objective_values"][0]-value)<=1e-8+1e-7*abs(value)
        run("examples","copy","F14-tradeoff","pareto.json")
        actual=json.loads(run("pareto","pareto.json","--epsilons","0,.5,1","--seed","42","--output","pareto-result.json"))
        sdk=pareto(load_example("F14-tradeoff"),epsilons=[0,.5,1],request=SolveRequest(seed=42))
        assert actual["nondominated"]==sdk["nondominated"]==[0,1,2]
        run("examples","copy","F15-capacity","sweep.json")
        actual=json.loads(run("sweep","sweep.json","--parameter","capacity","--values","1,2,3,4,5","--seed","42","--output","sweep-result.json"))
        assert [x["result"]["candidate"]["objective_values"][0] for x in actual["runs"]]==[3,6,8,10,12]
if __name__=="__main__":main()
