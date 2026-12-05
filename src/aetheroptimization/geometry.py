"""Bounded visual affine polygon clipping; equality sets represented as lines."""
import math
from .model import SparseRow

def clip_polygon(p,box):
    if len(p.variables)!=2 or p.nonlinear_rows:raise ValueError("two-dimensional affine model required")
    x0,x1,y0,y1=map(float,box)
    if not all(map(math.isfinite,(x0,x1,y0,y1))) or not x0<x1 or not y0<y1:raise ValueError("finite display rectangle required")
    constraints=[];equalities=[]
    def add(a,b,lo,hi):
        if lo is not None and lo==hi:equalities.append((a,b,lo));return
        if lo is not None:constraints.append((-a,-b,-lo))
        if hi is not None:constraints.append((a,b,hi))
    for i,v in enumerate(p.variables):add(float(i==0),float(i==1),*v.bounds)
    for r in p.linear_rows:
        if isinstance(r.coefficients,SparseRow):
            c=dict(zip(r.coefficients.indices,r.coefficients.data));a,b=c.get(0,0.),c.get(1,0.)
        else:a,b=r.coefficients
        add(a,b,r.lower,r.upper)
    poly=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for a,b,c in constraints:
        result=[]
        for i,u in enumerate(poly):
            v=poly[(i+1)%len(poly)];du=a*u[0]+b*u[1]-c;dv=a*v[0]+b*v[1]-c
            if du<=0:result.append(u)
            if (du<=0)!=(dv<=0):
                t=du/(du-dv);result.append((u[0]+t*(v[0]-u[0]),u[1]+t*(v[1]-u[1])))
        poly=result
        if not poly:break
    if equalities:
        # Intersect the clipped polygon with equality lines, retaining points only.
        a,b,c=equalities[0];pts=[]
        if a==0 and b==0:
            return {"kind":"empty" if c!=0 else "unresolved-degenerate-equality","vertices":[]}
        for i,u in enumerate(poly):
            v=poly[(i+1)%len(poly)];du=a*u[0]+b*u[1]-c;dv=a*v[0]+b*v[1]-c
            if abs(du)<=1e-12:pts.append(u)
            if du*dv<0:
                t=du/(du-dv);pts.append((u[0]+t*(v[0]-u[0]),u[1]+t*(v[1]-u[1])))
        pts=list(dict.fromkeys(pts))
        if len(pts)>2:pts=[min(pts),max(pts)]
        for a,b,c in equalities[1:]:
            if len(pts)==2:
                u,v=pts;du=a*u[0]+b*u[1]-c;dv=a*v[0]+b*v[1]-c
                if abs(du)<=1e-12 and abs(dv)<=1e-12:continue
                if du==dv or du*dv>0:pts=[];break
                t=du/(du-dv);pts=[(u[0]+t*(v[0]-u[0]),u[1]+t*(v[1]-u[1]))]
            elif pts and abs(a*pts[0][0]+b*pts[0][1]-c)>1e-12:pts=[]
        return {"kind":"line" if len(pts)==2 else "point" if pts else "empty","vertices":[list(v) for v in pts],"clipped":True}
    return {"kind":"polygon" if len(poly)>=3 else "point-or-line" if poly else "empty","vertices":[list(v) for v in poly],"clipped":True}
