"""Versioned neutral coefficient CSV, including model identity, units and sparse rows."""
import csv
import io
import math
from .model import ProblemSpec,SparseRow,canonical_bytes,strict_loads

LEGACY=("record","id","name","domain","lower","upper","scale","unit","sense","constant","variable","coefficient")
HEADER=LEGACY+("initial","owner","payload")
MAX_BYTES=16*1024**2
def _number(x):
    if x=="":return None
    v=float(x)
    if not math.isfinite(v):raise ValueError("nonfinite table value")
    return v
def _escape(s):
    if s.startswith("'") or s.lstrip().startswith(("=","+","-","@","\t","\r")):return "'"+s
    return s
def _unescape(s):
    return s[1:] if s.startswith("'") else s
def export_table(p):
    if len(p.objectives)!=1 or p.objectives[0].kind!="linear" or p.nonlinear_rows:raise ValueError("scalar linear table only")
    count=len(p.variables)+sum(len(r.coefficients.data) if isinstance(r.coefficients,SparseRow) else len(r.coefficients) for r in p.linear_rows)
    if count>250000:raise ValueError("CSV record cap; use JSON or CSR interchange")
    output=io.StringIO(newline="");w=csv.DictWriter(output,fieldnames=HEADER);w.writeheader()
    meta={k:v for k,v in p.model_dump(mode="json").items() if k not in ("variables","objectives","linear_rows","nonlinear_rows")}
    w.writerow(dict(record="model",id=p.id,payload=canonical_bytes(meta).decode()))
    for v in p.variables:w.writerow(dict(record="variable",id=v.id,name=_escape(v.name),domain=v.kind,lower=v.lower,upper=v.upper,scale=v.scale,unit=_escape(v.unit),initial=v.initial))
    o=p.objectives[0];w.writerow(dict(record="objective",id=o.id,sense=o.sense,constant=o.constant,unit=_escape(o.unit)))
    for v,c in zip(p.variables,o.coefficients):w.writerow(dict(record="coefficient",owner="objective",id=o.id,variable=v.id,coefficient=c))
    for r in p.linear_rows:
        c=r.coefficients;sparse=isinstance(c,SparseRow)
        w.writerow(dict(record="row",id=r.id,domain="sparse" if sparse else "dense",lower=r.lower,upper=r.upper,scale=r.scale,unit=_escape(r.unit)))
        for i,v in (zip(c.indices,c.data) if sparse else enumerate(c)):
            w.writerow(dict(record="coefficient",owner="row",id=r.id,variable=p.variables[i].id,coefficient=v))
    raw=output.getvalue()
    if len(raw.encode("utf-8"))>MAX_BYTES:raise ValueError("table size cap")
    return raw
def import_table(raw,id=None,title=None):
    if not isinstance(raw,str) or len(raw.encode("utf-8"))>MAX_BYTES:raise ValueError("table size cap")
    reader=csv.DictReader(io.StringIO(raw));header=tuple(reader.fieldnames or ())
    if header not in (HEADER,LEGACY):raise ValueError("incorrect or duplicate table columns")
    v2=header==HEADER;decode=_unescape if v2 else lambda s:s
    variables=[];rows=[];objective=None;coeff={};meta=None
    ids=set();encodings={}
    for i,line in enumerate(reader):
        if i>250000+200000:raise ValueError("table record cap")
        if None in line or None in line.values():raise ValueError("ragged CSV")
        tag=line["record"];key=line["id"]
        if tag in ("variable","objective","row"):
            token=(tag,key) if v2 else key
            if token in ids:raise ValueError("duplicate table ID")
            ids.add(token)
        if tag=="model" and v2:
            if meta is not None:raise ValueError("duplicate model record")
            meta=strict_loads(line["payload"])
            if not isinstance(meta,dict) or set(meta)!={"schema_version","id","revision","title","parameters","metadata"} or meta["id"]!=key:raise ValueError("invalid table model header")
        elif tag=="variable":
            variables.append(dict(id=key,name=decode(line["name"]),kind=line["domain"],lower=_number(line["lower"]),upper=_number(line["upper"]),scale=_number(line["scale"]),unit=decode(line["unit"]),initial=_number(line.get("initial",""))))
        elif tag=="row":
            rows.append(dict(id=key,lower=_number(line["lower"]),upper=_number(line["upper"]),scale=_number(line["scale"]),unit=decode(line["unit"])))
            encodings[key]=line["domain"] if v2 else "dense"
            if encodings[key] not in ("dense","sparse"):raise ValueError("invalid row encoding")
        elif tag=="objective":
            if objective is not None:raise ValueError("multiple objectives")
            objective=dict(id=key,sense=line["sense"],kind="linear",constant=_number(line["constant"]),unit=decode(line["unit"]))
        elif tag=="coefficient":
            k=(line["owner"],key,line["variable"]) if v2 else (key,line["variable"])
            if k in coeff:raise ValueError("duplicate coefficient")
            value=_number(line["coefficient"])
            if value is None:raise ValueError("missing coefficient")
            coeff[k]=value
        else:raise ValueError("unknown record type")
    if objective is None or not variables or (v2 and meta is None):raise ValueError("missing model, objective or variables")
    index={v["id"]:i for i,v in enumerate(variables)}
    sparse_entries={}
    if v2:
        for (owner,key,var),value in coeff.items():
            if owner=="row" and encodings.get(key)=="sparse":
                if var not in index:raise ValueError("unknown sparse variable")
                sparse_entries.setdefault(key,[]).append((index[var],var,value))
    if sum(len(variables) for r in rows if encodings[r["id"]]=="dense")>2000000:raise ValueError("matrix resource limit")
    for owner,r in [("objective",objective)]+[("row",r) for r in rows]:
        k=r["id"]
        if owner=="row" and encodings[k]=="sparse":
            values=[]
            for i,var,value in sorted(sparse_entries.get(k,[])):
                coeff.pop((owner,k,var));values.append((i,value))
            r["coefficients"]={"indices":[i for i,_ in values],"data":[v for _,v in values]}
        else:
            keys=[(owner,k,v["id"]) if v2 else (k,v["id"]) for v in variables]
            if any(k not in coeff for k in keys):raise ValueError("missing coefficient")
            r["coefficients"]=[coeff.pop(k) for k in keys]
    if coeff:raise ValueError("unexpected coefficient")
    d=meta if v2 else dict(schema_version="1.0",id="table-import",revision=1,title="Imported coefficients")
    if id is not None:d=dict(d,id=id)
    if title is not None:d=dict(d,title=title)
    return ProblemSpec.model_validate(dict(d,variables=variables,objectives=[objective],linear_rows=rows))
