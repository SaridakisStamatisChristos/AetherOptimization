"""Sparse affine row expansion with stable original-side mapping."""
import numpy as np
from scipy.sparse import csr_matrix
from .model import SparseRow

def affine_matrix(model):
    data=[]; indices=[]; indptr=[0]
    for r in model.linear_rows:
        if isinstance(r.coefficients,SparseRow):
            data.extend(r.coefficients.data); indices.extend(r.coefficients.indices)
        else:
            for i,v in enumerate(r.coefficients):
                if v:
                    indices.append(i); data.append(v)
        indptr.append(len(data))
    return csr_matrix((np.asarray(data,dtype=float),np.asarray(indices,dtype=np.int32),np.asarray(indptr,dtype=np.int32)),shape=(len(model.linear_rows),len(model.variables)))

def split_rows(model):
    from scipy.sparse import vstack
    A=affine_matrix(model)
    ub=[]; eq=[]; b=[]; e=[]; ubmap=[]; eqmap=[]
    for i,r in enumerate(model.linear_rows):
        if r.lower is not None and r.lower==r.upper:
            eq.append(A[i]); e.append(r.lower); eqmap.append(r.id)
        else:
            if r.upper is not None:
                ub.append(A[i]); b.append(r.upper); ubmap.append((r.id,"upper"))
            if r.lower is not None:
                ub.append(-A[i]); b.append(-r.lower); ubmap.append((r.id,"lower"))
    n=len(model.variables)
    return (vstack(ub,format="csr") if ub else csr_matrix((0,n)), np.asarray(b),vstack(eq,format="csr") if eq else csr_matrix((0,n)),np.asarray(e),ubmap,eqmap)

def numeric_bounds(model):
    lo,hi=zip(*(v.bounds for v in model.variables))
    return np.array([-np.inf if x is None else x for x in lo]),np.array([np.inf if x is None else x for x in hi])
