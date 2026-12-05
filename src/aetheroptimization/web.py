"""Loopback-only FastAPI workstation, with per-session write nonce."""
from contextlib import asynccontextmanager
import asyncio
import io
import tempfile
import zipfile
from pathlib import Path
from importlib.resources import files
import secrets
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import HTMLResponse,JSONResponse,Response,FileResponse
from .gallery import examples,load_example
from .model import ProblemSpec,SolveRequest,strict_loads
from .solver import capabilities,auto,compatible
from .jobs import JobManager
from .render import figure_bytes,plot_data
from .project import pack_run,unpack_run

def create_app(port=8767,checkpoint_dir=None):
    from .checkpoints import default_root
    nonce=secrets.token_urlsafe(32);manager=JobManager(checkpoint_dir if checkpoint_dir is not None else default_root())
    async def monitor():
        while True:
            await asyncio.sleep(.2);manager.refresh()
    @asynccontextmanager
    async def lifespan(app):
        task=asyncio.create_task(monitor())
        try:yield
        finally:
            task.cancel()
            try:await task
            except asyncio.CancelledError:pass
            manager.close()
    app=FastAPI(title="AetherOptimization",version="1.0.0rc1",lifespan=lifespan,docs_url=None,redoc_url=None)
    hosts={f"127.0.0.1:{port}",f"localhost:{port}"}
    @app.middleware("http")
    async def guard(request,call_next):
        if request.headers.get("host") not in hosts:return JSONResponse({"detail":"invalid host"},status_code=403)
        origin=request.headers.get("origin")
        if origin is not None and origin not in {"http://"+h for h in hosts}:return JSONResponse({"detail":"invalid origin"},status_code=403)
        if request.method not in ("GET","HEAD"):
            if not secrets.compare_digest(request.headers.get("x-aether-session",""),nonce):return JSONResponse({"detail":"invalid session"},status_code=403)
        response=await call_next(request)
        response.headers["Content-Security-Policy"]="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' blob:; connect-src 'self'; object-src 'none'; frame-ancestors 'none'"
        response.headers["X-Content-Type-Options"]="nosniff"
        response.headers["Cache-Control"]="no-store"
        return response
    async def payload(request):
        data=bytearray()
        async for part in request.stream():
            data.extend(part)
            if len(data)>8*1024**2:raise HTTPException(413,"request size limit")
        try:return strict_loads(data)
        except (ValueError,UnicodeError) as exc:raise HTTPException(422,str(exc))
    @app.get("/")
    def index():
        return HTMLResponse(files("aetheroptimization").joinpath("static","index.html").read_text(encoding="utf-8"))
    @app.get("/assets/{name}")
    def asset(name:str):
        if name not in ("app.js","style.css"):raise HTTPException(404)
        return Response(files("aetheroptimization").joinpath("static",name).read_bytes(),media_type="text/javascript" if name.endswith(".js") else "text/css")
    @app.get("/api/v1/session")
    def session():return {"nonce":nonce}
    @app.get("/api/v1/capabilities")
    def methods():return capabilities()
    @app.get("/api/v1/examples")
    def gallery():return examples()
    @app.get("/api/v1/examples/{id}")
    def example(id:str):
        try:return load_example(id).model_dump(mode="json")
        except ValueError:raise HTTPException(404,"unknown example")
    @app.post("/api/v1/models/validate")
    async def validate(request:Request):
        try:
            p=ProblemSpec.model_validate(await payload(request))
            return {"model_hash":p.model_hash,"methods":capabilities(p),"dimensions":{"variables":len(p.variables),"domains":{k:sum(v.kind==k for v in p.variables) for k in ("continuous","integer","binary")},"linear_rows":len(p.linear_rows),"nonlinear_rows":len(p.nonlinear_rows),"nonzeros":sum(sum(v!=0 for v in (r.coefficients.data if hasattr(r.coefficients,"indices") else r.coefficients)) for r in p.linear_rows)}}
        except ValueError as exc:raise HTTPException(422,str(exc))
    @app.post("/api/v1/jobs",status_code=202)
    async def submit(request:Request):
        try:
            body=await payload(request)
            p=ProblemSpec.model_validate(body["model"]);req=SolveRequest.model_validate(body.get("request",{}))
            kind=body.get("kind","solve")
            if kind not in ("solve","pareto","sweep","compare"):raise ValueError("unsupported job kind")
            if kind=="solve":
                method=auto(p) if req.method_id=="auto" else req.method_id
                reason=compatible(p,method)
                if reason:raise ValueError(reason)
            return {"id":manager.submit(p,req,kind,body.get("options",{}))}
        except (ValueError,KeyError,TypeError) as exc:raise HTTPException(422,str(exc))
        except RuntimeError as exc:raise HTTPException(429,str(exc))
    @app.get("/api/v1/checkpoints")
    def checkpoints():return manager.checkpoints.list()
    @app.post("/api/v1/checkpoints/{id}/resume",status_code=202)
    def resume_checkpoint(id:str):
        try:
            job,p=manager.resume_sweep(id)
            return {"id":job,"model":p.model_dump(mode="json"),"checkpoint_id":id}
        except KeyError:raise HTTPException(404)
        except (ValueError,TypeError) as exc:raise HTTPException(422,str(exc))
        except RuntimeError as exc:raise HTTPException(409,str(exc))
    @app.get("/api/v1/jobs/{id}")
    def job(id:str):
        try:return manager.get(id)
        except KeyError:raise HTTPException(404)
    @app.post("/api/v1/jobs/{id}/cancel")
    def cancel(id:str):
        try:return manager.cancel(id)
        except KeyError:raise HTTPException(404)
    @app.get("/api/v1/jobs/{id}/events")
    def events(id:str,after:int=0):
        try:return manager.events(id,max(0,after))
        except KeyError:raise HTTPException(404)
    @app.get("/api/v1/jobs/{id}/project")
    def project(id:str):
        try:
            state=manager.get(id)
            if state["result"] is None or state["kind"]!="solve":raise HTTPException(409,"no scalar result")
            return Response(pack_run(manager.jobs[id]["model"],state["result"]),media_type="application/zip",headers={"Content-Disposition":"attachment; filename=aether-run.zip"})
        except KeyError:raise HTTPException(404)
        except ValueError as exc:raise HTTPException(422,str(exc))
    @app.post("/api/v1/projects/import")
    async def project_import(request:Request):
        raw=bytearray()
        async for part in request.stream():
            raw.extend(part)
            if len(raw)>64*1024**2:raise HTTPException(413,"archive size limit")
        try:
            p,r=unpack_run(bytes(raw))
            return {"model":p.model_dump(mode="json"),"result":r,"warning":"Imported historical claim; only original-model feasibility rechecked, certificate not recertified."}
        except (ValueError,KeyError,TypeError) as exc:raise HTTPException(422,str(exc))
    @app.get("/api/v1/jobs/{id}/data")
    def data(id:str,kind:str="convergence",axes:str|None=None,fixed:str|None=None):
        try:
            state=manager.get(id)
            if state["result"] is None or state["kind"]!="solve":raise HTTPException(409,"no scalar result")
            return plot_data(manager.jobs[id]["model"],state["result"],kind,axes=axes.split(",") if axes else None,fixed=strict_loads(fixed) if fixed else None)
        except KeyError:raise HTTPException(404)
        except ValueError as exc:raise HTTPException(422,str(exc))
    @app.get("/api/v1/jobs/{id}/plot")
    def plot(id:str,kind:str="convergence",format:str="svg",axes:str|None=None,fixed:str|None=None):
        try:
            state=manager.get(id)
            if state["state"]!="finished" or state["kind"]!="solve":raise HTTPException(409,"no scalar run")
            p=manager.jobs[id]["model"];r=state["result"]
            raw,_=figure_bytes(p,r,kind,format,axes=axes.split(",") if axes else None,fixed=strict_loads(fixed) if fixed else None)
            return Response(raw,media_type="image/svg+xml" if format=="svg" else "image/png")
        except KeyError:raise HTTPException(404)
        except ValueError as exc:raise HTTPException(422,str(exc))
    @app.post("/api/v1/models/relax")
    async def model_relax(request:Request):
        from .experiments import relax
        try:
            p=ProblemSpec.model_validate(await payload(request))
            if len(p.objectives)!=1 or p.objectives[0].kind!="linear" or p.nonlinear_rows:raise ValueError("linear scalar relaxation required")
            return relax(p).model_dump(mode="json")
        except ValueError as exc:raise HTTPException(422,str(exc))
    @app.post("/api/v1/tables/preview")
    async def table_preview(request:Request):
        from .tables import import_table
        try:
            body=await payload(request)
            p=import_table(body["csv"])
            return {"model":p.model_dump(mode="json"),"model_hash":p.model_hash,"warning":"Coefficient table preview; confirm before replacing the editor."}
        except (ValueError,TypeError,KeyError) as exc:raise HTTPException(422,str(exc))
    @app.post("/api/v1/tables/export")
    async def table_export(request:Request):
        from .tables import export_table
        try:
            p=ProblemSpec.model_validate(await payload(request))
            return Response(export_table(p),media_type="text/csv",headers={"Content-Disposition":"attachment; filename=model.csv"})
        except (ValueError,TypeError,KeyError) as exc:raise HTTPException(422,str(exc))
    @app.post("/api/v1/derivatives/audit")
    async def audit(request:Request):
        from .audit import derivative_audit
        try:
            body=await payload(request)
            return derivative_audit(ProblemSpec.model_validate(body["model"]),body["point"])
        except (ValueError,TypeError,KeyError,ArithmeticError) as exc:raise HTTPException(422,str(exc))
    @app.post("/api/v1/jobs/{id}/sensitivity",status_code=202)
    async def sensitivity(id:str,request:Request):
        from .sensitivity import rhs_sensitivity
        try:
            state=manager.get(id)
            if state["state"]!="finished" or state["kind"]!="solve":raise HTTPException(409,"completed LP required")
            if any(j["state"]=="running" for j in manager.jobs.values()):raise HTTPException(409,"compute worker busy")
            body=await payload(request)
            original=state["result"]
            if original["claim"]!="numerically_certified_global" or not original.get("certificate") or original["certificate"].get("kind")!="lp_dual":raise ValueError("verified LP dual required")
            req=SolveRequest(method_id="highs-lp",tolerances=SolveRequest.model_validate(original["request"]).tolerances)
            return {"id":manager.submit(manager.jobs[id]["model"],req,"sensitivity",{"original_result":original,"row":body["row"],"side":body["side"],"delta":body["delta"]})}
        except (ValueError,TypeError,StopIteration) as exc:raise HTTPException(422,str(exc))
        except RuntimeError as exc:raise HTTPException(409,str(exc))
        except KeyError:raise HTTPException(404)
    @app.post("/api/v1/jobs/{id}/animation",status_code=202)
    async def animation(id:str,request:Request):
        from .render import animation_settings
        from .project import _checked_model_run
        try:
            body=await payload(request)
            if not isinstance(body,dict) or set(body)-{"fps","duration","resolution","child"}:raise ValueError("invalid animation settings")
            fps=body.get("fps",30);duration=body.get("duration",6);resolution=body.get("resolution","720p")
            animation_settings(fps,duration,resolution)
            state=manager.get(id)
            if state["state"]=="running" or state["result"] is None:raise HTTPException(409,"recorded result required")
            r=state["result"];p=manager.jobs[id]["model"]
            if state["kind"] in ("compare","sweep","pareto"):
                child=body.get("child")
                if type(child) is not int or child<0:raise ValueError("explicit child index required")
                if state["kind"]=="compare":r=r["runs"][child]
                else:
                    entry=r["runs" if state["kind"]=="sweep" else "points"][child]
                    p=ProblemSpec.model_validate(entry["model"]);r=entry["result"]
            elif state["kind"]!="solve":raise ValueError("not a scalar or experiment run")
            if r is None or not r.get("trace"):raise ValueError("selected result has no recorded trace")
            _checked_model_run(p,r)
            job=manager.submit(p,SolveRequest(time_seconds=600),"animation",{"original_result":r,"fps":fps,"duration":duration,"resolution":resolution})
            return {"id":job}
        except KeyError:raise HTTPException(404)
        except (IndexError,ValueError,TypeError) as exc:raise HTTPException(422,str(exc))
        except RuntimeError as exc:raise HTTPException(409,str(exc))
    @app.get("/api/v1/jobs/{id}/animation")
    def download_animation(id:str,format:str="mp4"):
        try:
            state=manager.get(id)
            if state["state"]!="finished" or state["kind"]!="animation":raise HTTPException(409,"completed animation required")
            root=manager.jobs[id]["path"].with_suffix(".animation")
            if format=="mp4":
                if state["result"]["status"]!="mp4_verified":raise HTTPException(409,"verified MP4 unavailable; download frames")
                path=root/"trajectory.mp4";media="video/mp4"
            elif format=="frames":path=root/"frames.zip";media="application/zip"
            elif format=="manifest":path=root/"trajectory.frames"/"manifest.json";media="application/json"
            else:raise HTTPException(422,"unknown animation format")
            if not path.is_file() or path.is_symlink():raise HTTPException(404)
            return FileResponse(path,media_type=media,filename=path.name)
        except KeyError:raise HTTPException(404)
    @app.get("/api/v1/jobs/{id}/publication")
    def publication(id:str):
        from .publication import publication_data
        try:
            state=manager.get(id)
            if state["result"] is None or state["kind"]!="solve":raise HTTPException(409,"no scalar result")
            with tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp)/"publication"
                publication_data(manager.jobs[id]["model"],state["result"],root)
                stream=io.BytesIO()
                with zipfile.ZipFile(stream,"w",compression=zipfile.ZIP_DEFLATED) as z:
                    for p in sorted(root.iterdir()):z.write(p,p.name)
                return Response(stream.getvalue(),media_type="application/zip",headers={"Content-Disposition":"attachment; filename=publication.zip"})
        except KeyError:raise HTTPException(404)
        except ValueError as exc:raise HTTPException(422,str(exc))
    return app
