"""Export runtime model and request schemas for verification and interchange."""
import json
from pathlib import Path
import sys
from aetheroptimization import ProblemSpec,SolveRequest
from aetheroptimization.result import ResultContract,TraceContract
def main():
    root=Path(sys.argv[1] if len(sys.argv)>1 else "schemas");root.mkdir(parents=True,exist_ok=True)
    for name,model in [("model",ProblemSpec),("request",SolveRequest),("result",ResultContract),("trace",TraceContract)]:
        (root/(name+".schema.json")).write_text(json.dumps(model.model_json_schema(),indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":main()
