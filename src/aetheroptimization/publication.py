"""Publication data in numeric, non-executable exchange formats."""
import csv
import hashlib
import io
from pathlib import Path
import numpy as np
from .model import canonical_bytes
from .project import write_atomic,json_write
from .result import ResultContract

def _safe(v):
    if isinstance(v,str) and v.lstrip().startswith(("=","+","-","@","\t","\r")):return "'"+v
    return v
def _csv(header,rows):
    stream=io.StringIO(newline="");w=csv.writer(stream);w.writerow(header)
    for row in rows:w.writerow([_safe(x) for x in row])
    return stream.getvalue().encode("utf-8")
def publication_data(p,r,directory):
    ResultContract.model_validate(r)
    if r["model_hash"]!=p.model_hash:raise ValueError("model mismatch")
    root=Path(directory);root.mkdir(parents=True,exist_ok=False)
    c=r["candidate"];decision=[] if c is None else [(v.id,v.name,v.unit,x) for v,x in zip(p.variables,c["x"])]
    residual=[(v["kind"],v["id"],v.get("side"),v.get("value"),v.get("limit"),v["violation"],v["tolerance"],v["passed"]) for v in r["feasibility"]["rows"]]
    trace=[(v["seq"],v["elapsed"],v["kind"],v["objective"],v["provenance"]) for v in r["trace"]]
    files={"decisions.csv":_csv(["id","name","unit","value"],decision),"residuals.csv":_csv(["kind","id","side","value","limit","violation","tolerance","passed"],residual),"trace.csv":_csv(["seq","elapsed","kind","objective","provenance"],trace),"result.json":canonical_bytes(r),"model.json":canonical_bytes(p.model_dump(mode="json"))}
    stream=io.BytesIO()
    np.savez_compressed(stream,x=np.array([] if c is None else c["x"],dtype=float),objectives=np.array([] if c is None else c["objective_values"],dtype=float),trace_seq=np.asarray([v["seq"] for v in r["trace"]],dtype=np.int64),trace_objective=np.asarray([np.nan if v["objective"] is None else v["objective"] for v in r["trace"]],dtype=float),trace_objective_valid=np.asarray([v["objective"] is not None for v in r["trace"]],dtype=bool))
    files["arrays.npz"]=stream.getvalue()
    for name,raw in files.items():write_atomic(root/name,raw)
    manifest={"schema":"aether.optimization.publication/v1","model_hash":p.model_hash,"run_id":r["run_id"],"claim":r["claim"],"files":{k:hashlib.sha256(v).hexdigest() for k,v in files.items()},"csv_policy":"Numeric values preserved; formula-like strings escaped for spreadsheets.","npz_policy":"Numeric arrays only; missing trace objective has validity mask. Load with allow_pickle=False."}
    json_write(root/"publication.json",manifest);return manifest
