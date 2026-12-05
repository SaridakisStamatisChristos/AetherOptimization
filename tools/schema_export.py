"""Export runtime model and request schemas for verification and interchange."""
import json
from pathlib import Path
import sys
from importlib.resources import files
from aetheroptimization import ProblemSpec,SolveRequest
from aetheroptimization.result import ResultContract,TraceContract
def main():
    root=Path(sys.argv[1] if len(sys.argv)>1 else "schemas");root.mkdir(parents=True,exist_ok=True)
    for name,model in [("model",ProblemSpec),("request",SolveRequest),("result",ResultContract),("trace",TraceContract)]:
        schema=model.model_json_schema()
        packaged=json.loads(files("aetheroptimization").joinpath("schemas",name+".schema.json").read_text(encoding="utf-8"))
        if schema!=packaged:raise ValueError("packaged schema drift: "+name)
        (root/(name+".schema.json")).write_text(json.dumps(schema,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":main()
