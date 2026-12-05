"""Raw CSR interchange; validate before sparse allocation."""
from .model import ProblemSpec, SparseRow

def import_csr(model, csr):
    if set(csr)!={"shape","indptr","indices","data"}:raise ValueError("CSR requires shape, indptr, indices and data")
    d=model.model_dump(mode="json") if isinstance(model,ProblemSpec) else dict(model)
    rows=d.get("linear_rows",[]);n=len(d["variables"]);m=len(rows)
    shape=csr["shape"];ptr=csr["indptr"];idx=csr["indices"];data=csr["data"]
    if not isinstance(shape,(list,tuple)) or len(shape)!=2 or any(type(v) is not int for v in shape) or tuple(shape)!=(m,n):raise ValueError("CSR shape mismatch")
    if len(idx)!=len(data) or len(idx)>2000000 or len(ptr)!=m+1:raise ValueError("CSR resource or dimension limit")
    if any(type(x) is not int for x in ptr) or ptr[0]!=0 or ptr[-1]!=len(idx) or any(a>b or a<0 for a,b in zip(ptr,ptr[1:])):raise ValueError("invalid CSR pointers")
    converted=[]
    for i,r in enumerate(rows):
        c=SparseRow(indices=idx[ptr[i]:ptr[i+1]],data=data[ptr[i]:ptr[i+1]])
        if c.indices and c.indices[-1]>=n:raise ValueError("CSR column out of range")
        converted.append(dict(r,coefficients=c.model_dump(mode="json")))
    return ProblemSpec.model_validate(dict(d,linear_rows=converted))

def export_csr(model):
    ptr=[0];indices=[];data=[]
    for row in model.linear_rows:
        c=row.coefficients
        for i,v in (zip(c.indices,c.data) if isinstance(c,SparseRow) else enumerate(c)):
            if v!=0:indices.append(i);data.append(v)
        ptr.append(len(indices))
    return dict(shape=[len(model.linear_rows),len(model.variables)],indptr=ptr,indices=indices,data=data)
