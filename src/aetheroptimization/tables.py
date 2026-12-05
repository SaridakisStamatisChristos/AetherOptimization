"""Lossless neutral coefficient CSV for scalar linear models."""
import csv
import io
import math
from .model import ProblemSpec,SparseRow

HEADER=("record","id","name","domain","lower","upper","scale","unit","sense","constant","variable","coefficient")
def _number(x):
    if x=="":return None
    v=float(x)
    if not math.isfinite(v):raise ValueError("nonfinite table value")
    return v
def export_table(p):
    if len(p.objectives)!=1 or p.objectives[0].kind!="linear" or p.nonlinear_rows:raise ValueError("scalar linear table only")
    output=io.StringIO(newline="");w=csv.DictWriter(output,fieldnames=HEADER);w.writeheader()
    for v in p.variables:w.writerow(dict(record="variable",id=v.id,name=v.name,domain=v.kind,lower=v.lower,upper=v.upper,scale=v.scale,unit=v.unit))
    o=p.objectives[0];w.writerow(dict(record="objective",id=o.id,sense=o.sense,constant=o.constant,unit=o.unit))
    for v,c in zip(p.variables,o.coefficients):w.writerow(dict(record="coefficient",id=o.id,variable=v.id,coefficient=c))
    for r in p.linear_rows:
        w.writerow(dict(record="row",id=r.id,lower=r.lower,upper=r.upper,scale=r.scale,unit=r.unit))
        c=r.coefficients
        vals=dict(zip(c.indices,c.data)) if isinstance(c,SparseRow) else dict(enumerate(c))
        for i,v in enumerate(p.variables):w.writerow(dict(record="coefficient",id=r.id,variable=v.id,coefficient=vals.get(i,0.)))
    return output.getvalue()
def import_table(raw,id="table-import",title="Imported coefficients"):
    if len(raw.encode("utf-8"))>16*1024**2:raise ValueError("table size cap")
    reader=csv.DictReader(io.StringIO(raw))
    if tuple(reader.fieldnames or ())!=HEADER:raise ValueError("incorrect or duplicate table columns")
    variables=[];rows=[];objective=None;coeff={}
    ids=set()
    for line in reader:
        if None in line or None in line.values():raise ValueError("ragged CSV")
        tag=line["record"];key=line["id"]
        if tag in ("variable","objective","row"):
            if key in ids:raise ValueError("duplicate table ID")
            ids.add(key)
        if tag=="variable":
            variables.append(dict(id=key,name=line["name"],kind=line["domain"],lower=_number(line["lower"]),upper=_number(line["upper"]),scale=_number(line["scale"]),unit=line["unit"]))
        elif tag=="row":
            rows.append(dict(id=key,lower=_number(line["lower"]),upper=_number(line["upper"]),scale=_number(line["scale"]),unit=line["unit"]))
        elif tag=="objective":
            if objective is not None:raise ValueError("multiple objectives")
            objective=dict(id=key,sense=line["sense"],kind="linear",constant=_number(line["constant"]),unit=line["unit"])
        elif tag=="coefficient":
            k=(key,line["variable"])
            if k in coeff:raise ValueError("duplicate coefficient")
            value=_number(line["coefficient"])
            if value is None:raise ValueError("missing coefficient")
            coeff[k]=value
        else:raise ValueError("unknown record type")
    if objective is None or not variables:raise ValueError("missing objective or variables")
    expected={(r["id"],v["id"]) for r in [objective]+rows for v in variables}
    if set(coeff)!=expected:raise ValueError("missing or unexpected coefficient")
    for r in [objective]+rows:r["coefficients"]=[coeff[(r["id"],v["id"])] for v in variables]
    return ProblemSpec.model_validate(dict(schema_version="1.0",id=id,revision=1,title=title,variables=variables,objectives=[objective],linear_rows=rows))
