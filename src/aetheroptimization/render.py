"""Scientific figure data from original models and actual run events."""
from __future__ import annotations
import csv
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import numpy as np
from .evaluation import Evaluator
from .verify import verify
from .project import json_write,write_atomic
from .model import canonical_bytes,SolveRequest
from .expression import DomainError

def frame_map(n,frames):
    if n<1 or frames<1:raise ValueError("empty timeline")
    return [0] if frames==1 else [k*(n-1)//(frames-1) for k in range(frames)]

def _extent(p,r,i):
    v=p.variables[i];lo,hi=v.bounds
    center=r["candidate"]["x"][i] if r.get("candidate") else (v.initial or 0.)
    a=lo if lo is not None else center-5*v.scale
    b=hi if hi is not None else center+5*v.scale
    if lo is None and a>=b:a=b-10*v.scale
    if hi is None and b<=a:b=a+10*v.scale
    if a==b:a-=v.scale;b+=v.scale
    if not math.isfinite(a) or not math.isfinite(b) or a>=b:raise ValueError("unrepresentable display extent")
    return a,b,lo is None or hi is None

def plot_data(p,r,kind="convergence",samples=81,*,axes=None,fixed=None):
    if r["model_hash"]!=p.model_hash:raise ValueError("plot model mismatch")
    if not 3<=samples<=201:raise ValueError("grid size cap")
    if kind=="convergence":
        events=[e for e in r["trace"] if e["objective"] is not None]
        return dict(kind=kind,events=events,objective_unit=p.objectives[0].unit,trace_provenance="recorded events only",bound=r.get("bound"))
    if kind=="solution":
        return dict(kind=kind,variables=[v.model_dump(mode="json") for v in p.variables],candidate=r["candidate"],state=r["candidate_state"])
    if kind not in ("landscape","feasible-region"):raise ValueError("unknown plot")
    tolerance=SolveRequest.model_validate(r["request"]).tolerances
    n=len(p.variables);ids=[v.id for v in p.variables]
    if axes is None:
        if n>2:raise ValueError("explicit slice axes and fixed coordinates required")
        axes=ids
    if not isinstance(axes,(list,tuple)) or not 1<=len(axes)<=2 or len(set(axes))!=len(axes) or any(k not in ids for k in axes):raise ValueError("invalid plot axes")
    if n>256:raise ValueError("slice dimension resource cap")
    indices=[ids.index(k) for k in axes];fixed={} if fixed is None else fixed
    if not isinstance(fixed,dict) or set(fixed)!=set(ids)-set(axes):raise ValueError("fixed coordinates must exactly cover omitted variables")
    anchor=np.zeros(n)
    for k,value in fixed.items():
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):raise ValueError("invalid fixed coordinate")
        j=ids.index(k);v=p.variables[j];lo,hi=v.bounds
        if (lo is not None and value<lo) or (hi is not None and value>hi) or (v.kind!="continuous" and value!=round(value)):raise ValueError("fixed coordinate outside domain")
        anchor[j]=value
    def on_slice(x):return x is not None and all(x[ids.index(k)]==v for k,v in fixed.items())
    candidate=r["candidate"] if r["candidate_state"]=="feasible" else None
    if candidate is not None:
        candidate=dict(candidate,x=[candidate["x"][j] for j in indices]) if on_slice(candidate["x"]) else None
    events=[dict(e,x=[e["x"][j] for j in indices]) for e in r["trace"] if on_slice(e.get("x"))]
    common=dict(kind=kind,axis=list(axes),axis_labels=[p.variables[j].id+(" ("+p.variables[j].unit+")" if p.variables[j].unit else "") for j in indices],objective_unit=p.objectives[0].unit,fixed_coordinates=fixed,trace_scope="Only actual points lying on the declared slice",candidate=candidate,events=events)
    def coordinates(j):
        a,b,clipped=_extent(p,r,j)
        if p.variables[j].kind!="continuous":
            v=p.variables[j];lower,upper=v.bounds
            lo,hi=math.ceil(max(a,lower) if lower is not None else a),math.floor(min(b,upper) if upper is not None else b)
            if lo>hi:raise ValueError("no integer in display interval")
            # Enumerate a bounded discrete set; never paint interpolated fractions as integers.
            if hi-lo+1<=samples:arr=np.arange(lo,hi+1,dtype=float)
            else:arr=np.unique(np.rint(np.linspace(lo,hi,samples)));clipped=True
        else:arr=np.linspace(a,b,samples)
        return arr,clipped
    xs,clipped=coordinates(indices[0])
    def sample(coords):
        x=anchor.copy()
        for i,v in zip(indices,coords):x[i]=v
        report=verify(p,x,tolerance)
        values=report["objective_values"]
        return (values[0] if values is not None else None),report["state"]=="feasible"
    if len(indices)==1:
        points=[sample([x]) for x in xs]
        return dict(common,dimension=1,x=xs.tolist(),z=[a for a,_ in points],feasible=[b for _,b in points],clipped=clipped,render_evaluations=len(xs))
    ys,clipped_y=coordinates(indices[1]);x0,x1=float(xs[0]),float(xs[-1]);y0,y1=float(ys[0]),float(ys[-1])
    grid=[[sample([x,y]) for x in xs] for y in ys]
    return dict(common,dimension=2,geometry=_geometry(p,[x0,x1,y0,y1]) if indices==[0,1] and n==2 else None,x=xs.tolist(),y=ys.tolist(),z=[[a for a,_ in row] for row in grid],feasible=[[b for _,b in row] for row in grid],clipped=clipped or clipped_y,render_evaluations=len(xs)*len(ys),discrete_axes=[p.variables[j].kind!="continuous" for j in indices])

def _geometry(p,box):
    if p.nonlinear_rows or any(v.kind!="continuous" for v in p.variables):return None
    from .geometry import clip_polygon
    return clip_polygon(p,box)

def _figure(data,p,r):
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    fig=Figure(figsize=(12.8,7.2),dpi=100,layout="constrained")
    FigureCanvasAgg(fig);ax=fig.subplots()
    kind=data["kind"]
    if kind=="solution":
        c=data["candidate"]
        if c is None:ax.text(.5,.5,"No candidate",ha="center",transform=ax.transAxes)
        else:
            ax.bar([v.id for v in p.variables],c["x"]);ax.set_ylabel("Decision value (see model units)")
    elif kind=="convergence":
        for tag,marker in (("evaluation","."),("incumbent","o"),("accepted_iterate","x")):
            events=[e for e in data["events"] if e["kind"]==tag]
            if events:ax.plot([e["seq"] for e in events],[e["objective"] for e in events],marker=marker,linestyle="-" if tag=="incumbent" else "none",label=tag)
        if data["bound"] is not None:ax.axhline(data["bound"],linestyle="--",label="reported or checked bound")
        if data["events"] or data["bound"] is not None:ax.legend()
        else:ax.text(.5,.5,"No objective trace exposed by provider",ha="center",transform=ax.transAxes)
        ax.set_xlabel("Recorded event sequence");ax.set_ylabel("Original objective "+data["objective_unit"])
    else:
        z=np.array(data["z"],dtype=float)
        if data["dimension"]==1:
            ax.plot(data["x"],z,label="objective")
            ok=np.asarray(data["feasible"],dtype=bool)
            ax.scatter(np.asarray(data["x"])[ok],z[ok],s=7,label="sampled feasible")
            c=data["candidate"]
            if c is not None:ax.scatter(c["x"],c["objective_values"][:1],marker="*",s=160,label="candidate")
            ax.set_xlabel(data["axis_labels"][0]);ax.set_ylabel("Objective "+data["objective_unit"])
        else:
            if np.isfinite(z).any():
                if any(data.get("discrete_axes",[])) or min(z.shape)<2:
                    xx,yy=np.meshgrid(data["x"],data["y"]);mask=np.isfinite(z) if kind=="landscape" else np.asarray(data["feasible"],dtype=bool)
                    if mask.any():
                        marks=ax.scatter(xx[mask],yy[mask],c=z[mask] if kind=="landscape" else "#16867a",label="sampled grid points")
                        if kind=="landscape":fig.colorbar(marks,ax=ax,label="Objective "+data["objective_unit"])
                elif kind=="landscape":
                    cs=ax.contour(data["x"],data["y"],np.ma.masked_invalid(z),levels=12)
                    ax.clabel(cs,fontsize=8)
                else:
                    # Explicit sampled set, not a polygon or a certificate.
                    geometry=data.get("geometry")
                    if geometry is not None:
                        pts=np.asarray(geometry["vertices"])
                        if len(pts):
                            if geometry["kind"]=="polygon":ax.fill(*pts.T,alpha=.3,label="clipped affine feasible set")
                            elif len(pts)==1:ax.scatter(*pts[0],label="feasible point")
                            else:ax.plot(*pts.T,label="feasible line")
                    else:
                        f=np.asarray(data["feasible"],dtype=bool)
                        ax.contourf(data["x"],data["y"],f.astype(float),levels=[.5,1.5],alpha=.3)
            for tag,marker in (("evaluation","."),("accepted_iterate","x")):
                pts=[e["x"] for e in data["events"] if e["kind"]==tag and e.get("x") is not None]
                if pts:ax.plot(*np.asarray(pts).T,marker=marker,linestyle="-" if tag=="accepted_iterate" else "none",alpha=.6,label=tag)
            c=data["candidate"]
            if c is not None:ax.scatter(*c["x"],marker="*",s=180,label="candidate")
            ax.set_xlabel(data["axis_labels"][0]);ax.set_ylabel(data["axis_labels"][1])
        if ax.get_legend_handles_labels()[0]:ax.legend()
        if data["fixed_coordinates"]:ax.text(.01,.05,"Fixed slice: "+str(data["fixed_coordinates"]),transform=ax.transAxes,fontsize=9)
        if data["clipped"]:ax.text(.01,.01,"Display clipped; not the full domain",transform=ax.transAxes,fontsize=9)
    ax.set_title(p.title+" — "+kind)
    fig.suptitle(r["termination"]+" | "+r["candidate_state"]+" | "+r["claim"],fontsize=11)
    ax.grid(alpha=.15)
    return fig

def figure_bytes(p,r,kind="convergence",format="svg",samples=81,*,axes=None,fixed=None):
    import io
    if format not in ("svg","png"):raise ValueError("unsupported format")
    data=plot_data(p,r,kind,samples,axes=axes,fixed=fixed);fig=_figure(data,p,r)
    stream=io.BytesIO()
    fig.savefig(stream,format=format,metadata={"Date":None} if format=="svg" else None)
    return stream.getvalue(),data

def render(p,r,output,kind="convergence",format="svg",*,axes=None,fixed=None):
    path=Path(output)
    if path.suffix.lower()!="."+format:raise ValueError("format and suffix disagree")
    raw,data=figure_bytes(p,r,kind,format,axes=axes,fixed=fixed)
    write_atomic(path,raw)
    manifest={"run_id":r["run_id"],"model_hash":p.model_hash,"format":format,"kind":kind,"sha256":hashlib.sha256(raw).hexdigest(),"data_sha256":hashlib.sha256(canonical_bytes(data)).hexdigest()}
    json_write(path.with_suffix(path.suffix+".data.json"),data)
    json_write(path.with_suffix(path.suffix+".manifest.json"),manifest)
    return manifest

def animate(p,r,output,fps=30,duration=6):
    if not 1<=fps<=60 or not 0<duration<=60:raise ValueError("animation bounds")
    path=Path(output)
    if path.suffix.lower()!=".mp4" or path.exists():raise ValueError("new MP4 path required")
    if r["model_hash"]!=p.model_hash:raise ValueError("animation model mismatch")
    events=r["trace"]
    if not events:raise ValueError("no recorded events to animate")
    n=max(1,round(duration*fps))
    if n>1800:raise ValueError("frame cap")
    mapping=frame_map(len(events),n)
    directory=path.with_suffix(".frames");directory.mkdir(parents=True,exist_ok=False)
    for k,i in enumerate(mapping):
        data={"kind":"convergence","events":[e for e in events[:i+1] if e["objective"] is not None],"objective_unit":p.objectives[0].unit,"bound":None}
        fig=_figure(data,p,r)
        fig.savefig(directory/("frame-%06d.png"%k))
    manifest={"run_id":r["run_id"],"model_hash":p.model_hash,"fps":fps,"frames":n,"event_sequences":[events[i]["seq"] for i in mapping],"event_kinds":[events[i]["kind"] for i in mapping],"last_objective_sequence":next((e["seq"] for e in reversed(events) if e["objective"] is not None),None),"status":"frames_only"}
    ffmpeg=shutil.which("ffmpeg");ffprobe=shutil.which("ffprobe")
    if ffmpeg and ffprobe:
        result=subprocess.run([ffmpeg,"-nostdin","-n","-loglevel","error","-framerate",str(fps),"-i",str(directory/"frame-%06d.png"),"-c:v","libx264","-pix_fmt","yuv420p",str(path)],capture_output=True,timeout=300)
        if result.returncode==0:
            probe=subprocess.run([ffprobe,"-v","error","-count_frames","-select_streams","v:0","-show_entries","stream=nb_read_frames,duration","-of","json",str(path)],capture_output=True,timeout=30)
            if probe.returncode==0:
                try:
                    stream=json.loads(probe.stdout)["streams"][0]
                    if int(stream["nb_read_frames"])==n and abs(float(stream["duration"])-n/fps)<=1/fps+.02:manifest["status"]="mp4_verified"
                except (ValueError,KeyError,IndexError):pass
        if manifest["status"]!="mp4_verified":manifest["warning"]="Encoder or frame verification failed; numbered frames retained."
    else:manifest["warning"]="FFmpeg/ffprobe unavailable; numbered PNG frames retained."
    json_write(directory/"manifest.json",manifest)
    return manifest
