"""Loopback-only FastAPI workstation, with per-session write nonce."""
from contextlib import asynccontextmanager
import asyncio
from importlib.resources import files
import secrets
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import HTMLResponse,JSONResponse,Response
from .gallery import examples,load_example
from .model import ProblemSpec,SolveRequest,strict_loads
from .solver import capabilities
from .jobs import JobManager
from .render import figure_bytes,plot_data
from .project import pack_run,unpack_run

def create_app(port=8767):
    nonce=secrets.token_urlsafe(32);manager=JobManager()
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
    app=FastAPI(title="AetherOptimization",version="0.1.0",lifespan=lifespan,docs_url=None,redoc_url=None)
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
            return {"model_hash":p.model_hash,"methods":capabilities(p)}
        except ValueError as exc:raise HTTPException(422,str(exc))
    @app.post("/api/v1/jobs",status_code=202)
    async def submit(request:Request):
        try:
            body=await payload(request)
            p=ProblemSpec.model_validate(body["model"]);req=SolveRequest.model_validate(body.get("request",{}))
            kind=body.get("kind","solve")
            if kind not in ("solve","pareto","sweep","compare"):raise ValueError("unsupported job kind")
            return {"id":manager.submit(p,req,kind,body.get("options",{}))}
        except (ValueError,KeyError,TypeError) as exc:raise HTTPException(422,str(exc))
        except RuntimeError as exc:raise HTTPException(429,str(exc))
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
    def data(id:str,kind:str="convergence"):
        try:
            state=manager.get(id)
            if state["result"] is None or state["kind"]!="solve":raise HTTPException(409,"no scalar result")
            return plot_data(manager.jobs[id]["model"],state["result"],kind)
        except KeyError:raise HTTPException(404)
        except ValueError as exc:raise HTTPException(422,str(exc))
    @app.get("/api/v1/jobs/{id}/plot")
    def plot(id:str,kind:str="convergence",format:str="svg"):
        try:
            state=manager.get(id)
            if state["state"]!="finished" or state["kind"]!="solve":raise HTTPException(409,"no scalar run")
            p=manager.jobs[id]["model"];r=state["result"]
            raw,_=figure_bytes(p,r,kind,format)
            return Response(raw,media_type="image/svg+xml" if format=="svg" else "image/png")
        except KeyError:raise HTTPException(404)
        except ValueError as exc:raise HTTPException(422,str(exc))
    return app
