"""Installed browser workflow under the production CSP (no bypass or page eval)."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.request
from playwright.sync_api import sync_playwright,expect

def objective(page,expected,timeout=35,*,atol=1e-8,rtol=0.0):
    deadline=time.monotonic()+timeout
    last=None
    while time.monotonic()<deadline:
        raw=page.locator("#result").text_content(timeout=3000)
        try:
            last=json.loads(raw or "{}")
            values=last.get("candidate",{}).get("objective_values",[])
            if values and abs(values[0]-expected)<=atol+rtol*abs(expected):return last
        except (ValueError,TypeError,AttributeError):pass
        time.sleep(.1)
    raise AssertionError(f"Expected objective {expected}, last result {last!r}")

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--output",type=Path,required=True);a=parser.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    port=18767;url="http://127.0.0.1:"+str(port)
    import tempfile
    storage=tempfile.TemporaryDirectory(prefix="aetheropt-browser-checkpoints-")
    # Produce a genuine checkpoint through the SDK; stop after the next child is
    # durably reserved. The separate spawned-process suite covers OS hard kill.
    from aetheroptimization.checkpoints import CheckpointStore
    from aetheroptimization import SolveRequest
    from aetheroptimization.gallery import load_example
    from aetheroptimization.experiments import sweep
    store=CheckpointStore(storage.name);model=load_example("F15-capacity")
    request=SolveRequest(seed=12,max_evaluations=10,time_seconds=5)
    options=dict(parameter="capacity",values=[1,2,3],total_evaluations=40,total_seconds=30.)
    recovery_id=store.create(model,request,options)
    class StopAfterReservation(Exception):pass
    def checkpoint(snapshot):
        store.write(recovery_id,snapshot)
        if snapshot.get("pending") and snapshot["pending"]["index"]==1:raise StopAfterReservation()
    try:sweep(model,request=request,on_checkpoint=checkpoint,**options)
    except StopAfterReservation:pass
    else:raise AssertionError("checkpoint injection did not stop sweep")
    original_run=store.read(recovery_id)["payload"]["snapshot"]["runs"][0]["result"]["run_id"]
    p=subprocess.Popen([sys.executable,"-m","aetheroptimization","serve","--port",str(port),"--checkpoint-dir",storage.name])
    try:
        for i in range(100):
            try:
                urllib.request.urlopen(url,timeout=.5).close();break
            except OSError:time.sleep(.2)
        else:raise RuntimeError("local server failed to start")
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            page=browser.new_page(viewport={"width":1280,"height":800})
            external=[];errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            def route(r):
                if r.request.url.startswith(url+"/"):r.continue_()
                else:external.append(r.request.url);r.abort()
            page.route("**/*",route)
            try:
                started=time.perf_counter()
                response=page.goto(url)
                assert response is not None and response.ok
                csp=response.headers.get("content-security-policy","")
                assert "script-src 'self'" in csp and "'unsafe-eval'" not in csp
                expect(page.locator("#status")).to_have_text("Ready",timeout=30000)
                ui_timings={"cold_load_seconds":time.perf_counter()-started}
                expect(page.locator("#gallery")).to_have_value("F01-production")
                assert page.locator("#objectives .editcard").count()>=1
                assert page.locator("#rows .editcard").count()>=1
                page.click("#solve")
                expect(page.locator("#candidate")).to_have_text("feasible",timeout=35000)
                expect(page.locator("#claim")).to_contain_text("numerically_certified_global")
                first=objective(page,10)
                expect(page.locator("#figure")).to_be_visible(timeout=30000)
                page.screenshot(path=str(a.output/"production-desktop.png"),full_page=True)
                page.set_viewport_size({"width":1024,"height":800})
                page.screenshot(path=str(a.output/"production-narrow.png"),full_page=True)
                cdp=page.context.new_cdp_session(page)
                metrics=cdp.send("Page.getLayoutMetrics")
                assert metrics["cssContentSize"]["width"]<=metrics["cssLayoutViewport"]["clientWidth"]+1,metrics
                cdp.detach()
                field=page.locator("#rows .editcard").first.get_by_label("upper",exact=True)
                started=time.perf_counter()
                field.fill("3");field.press("Tab")
                expect(page.locator("#status")).to_contain_text("historical")
                ui_timings["edit_response_seconds"]=time.perf_counter()-started
                page.click("#solve")
                expect(page.locator("#history option")).to_have_count(2,timeout=35000)
                second=objective(page,8)
                assert second["model_hash"]!=first["model_hash"]
                page.locator("#history").select_option(index=0);page.click("#inspect")
                restored=objective(page,10)
                assert restored["model_hash"]==first["model_hash"]
                expect(page.locator("#summarymodel")).to_contain_text("historical")
                expect(page.locator("#summaryobjective")).to_contain_text("10")
                page.locator("#plot").select_option("feasible-region")
                page.click("#inspectplot")
                expect(page.locator("#interactive")).to_be_visible(timeout=30000)
                page.click("#zoomplus");page.click("#zoomreset")
                page.screenshot(path=str(a.output/"interactive.png"),full_page=True)
                with page.expect_download() as download:page.click("#exportpng")
                download.value.save_as(a.output/"figure.png")
                assert (a.output/"figure.png").read_bytes().startswith(bytes.fromhex("89504e470d0a1a0a"))
                with page.expect_download() as download:page.click("#archive")
                download.value.save_as(a.output/"run.zip")
                with page.expect_download() as download:page.click("#publication")
                download.value.save_as(a.output/"publication.zip")
                import zipfile
                for name in ("run.zip","publication.zip"):
                    with zipfile.ZipFile(a.output/name) as z:assert z.testzip() is None and z.namelist()
                page.locator("#project").set_input_files(a.output/"run.zip")
                expect(page.locator("#claim")).to_contain_text("historical; not recertified")
                objective(page,10)
                page.locator("#plot").select_option("convergence")
                # Exercise every gallery model through the actual editor and validator.
                ids=[o.get_attribute("value") for o in page.locator("#gallery option").all()]
                checks={"F01":("highs-lp",10),"F02":("highs-lp",3),"F03":("highs-lp","infeasible_reported"),"F04":("highs-lp","unbounded_reported"),"F05":("highs-milp",7),"F06":("highs-milp",1),"F07":("scalar-bounded",1),"F08":("bfgs",0),"F09":("lbfgsb",4),"F10":("slsqp",-1),"F11":("qp-small",1),"F12":(None,None),"F13":("differential-evolution","quality"),"F14":("pareto",None),"F15":("sweep",None),"F16":("highs-lp",1),"T01":("highs-lp",115)}
                timings=[]
                for id in ids:
                    page.locator("#gallery").select_option(id);page.click("#load")
                    expect(page.locator("#model")).to_have_value(re.compile(r'"id"\s*:\s*"'+re.escape(id)+'"'),timeout=10000)
                    page.click("#validate")
                    expect(page.locator("#status")).to_have_text("Model validated",timeout=10000)
                    expect(page.locator("#errors")).to_have_text("",timeout=10000)
                    method,expected=checks[id.split("-")[0]]
                    if method is None:
                        expect(page.locator('#method option[value="qp-small"]')).to_have_count(0)
                        continue
                    before=page.locator("#history option").count()
                    start=time.perf_counter()
                    if method in ("pareto","sweep"):
                        page.locator("#values").fill("0,0.5,1" if method=="pareto" else "1,2,3,4,5")
                        page.click("#"+method)
                        expect(page.locator("#history option")).to_have_count(before+1,timeout=45000)
                        expect(page.locator("#experimentview")).to_be_visible(timeout=10000)
                        data=json.loads(page.locator("#experiment").text_content())
                        assert isinstance(data,dict) and data
                        if method=="pareto":
                            assert data["nondominated"]==[0,1,2]
                            assert [p["original_feasibility"]["objective_values"] for p in data["points"]]==[[1,0],[.5,.5],[0,1]]
                            page.locator("#experimentpoint").select_option(index=1)
                            expect(page.locator("#experimentdetail")).to_contain_text("original_feasibility")
                        else:
                            assert [p["result"]["candidate"]["objective_values"][0] for p in data["runs"]]==[3,6,8,10,12]
                        page.screenshot(path=str(a.output/(id+".png")),full_page=True)
                    else:
                        page.locator("#method").select_option(method)
                        page.locator("#iterations").fill("199" if expected=="quality" else "1000")
                        page.locator("#budget").fill("4000" if expected=="quality" else "10000")
                        page.click("#solve")
                        expect(page.locator("#history option")).to_have_count(before+1,timeout=45000)
                        if expected in ("infeasible_reported","unbounded_reported"):
                            expect(page.locator("#termination")).to_have_text(expected)
                            expect(page.locator("#candidate")).to_have_text("absent")
                        elif expected=="quality":
                            expect(page.locator("#candidate")).to_have_text("feasible")
                            data=json.loads(page.locator("#result").text_content())
                            assert data["candidate"]["objective_values"][0]<=1 and data["counts"]["objective"]<=4000
                        elif id.startswith("F10-"):
                            # Master handoff §9.1: atol=1e-8, rtol=1e-7.
                            # Independently check the original unit disk and analytic vector.
                            data=objective(page,-1,atol=1e-8,rtol=1e-7)
                            assert data["candidate_state"]=="feasible"
                            x,y=data["candidate"]["x"]
                            assert abs(x-1)<=1e-7 and abs(y)<=1e-7
                            residual=max(0.0,x*x+y*y-1.0)
                            assert residual<=1e-8+1e-7*max(1.0,x*x+y*y)
                            assert abs(data["candidate"]["objective_values"][0]+x)<=1e-8
                            assert data["claim"] in ("feasible_only","local_stationary")
                        else:objective(page,expected)
                        expect(page.locator("#figure")).to_be_visible(timeout=30000)
                        if id.startswith("F06-"):
                            integer_result=objective(page,1)
                            page.click("#relax")
                            expect(page.locator("#status")).to_contain_text("Explicit continuous relaxation opened")
                            relaxed=json.loads(page.locator("#model").input_value())
                            assert relaxed["variables"][0]["kind"]=="continuous"
                            assert relaxed["metadata"]["aether.derivation"]["parent_hash"]==integer_result["model_hash"]
                            page.click("#solve")
                            expect(page.locator("#history option")).to_have_count(before+2,timeout=45000)
                            objective(page,1.5)
                            expect(page.locator("#figure")).to_be_visible(timeout=30000)
                        if id.startswith("F13-"):
                            page.locator("#reducedmotion").check()
                            page.click("#play")
                            expect(page.locator("#status")).to_have_text("Manual timeline enabled")
                            page.locator("#timeline").focus();page.keyboard.press("End")
                            expect(page.locator("#event")).to_contain_text('"kind": "status"')
                    timings.append({"fixture":id,"wall_seconds":time.perf_counter()-start})
                # Build a new LP through actual form controls, not by opening F01.
                page.click("#blank")
                expect(page.locator("#status")).to_have_text("New model ready",timeout=10000)
                expect(page.locator("#model")).to_have_value(re.compile(r'"id"\s*:\s*"new-model"'))
                page.click("#add")
                expect(page.locator("#variables .variable")).to_have_count(2)
                for field in page.locator("#variables .variable").all():
                    f=field.get_by_label("lower",exact=True);f.fill("0");f.press("Tab")
                sense=page.locator("#objectives .editcard").first.get_by_role("combobox",name="Sense",exact=True)
                expect(sense).to_have_count(1)
                sense.select_option("max")
                expect(sense).to_have_value("max")
                f=page.locator("#objectives .editcard").first.get_by_label("Coefficients (JSON)",exact=True);f.fill("[3,2]");f.press("Tab")
                for coefficients,limit in [("[1,1]","4"),("[1,0]","2"),("[0,1]","3")]:
                    page.click("#addlin")
                    row=page.locator("#rows .editcard").last
                    f=row.get_by_label("Coefficients (dense or sparse JSON)",exact=True);f.fill(coefficients);f.press("Tab")
                    f=row.get_by_label("upper",exact=True);f.fill(limit);f.press("Tab")
                built=json.loads(page.locator("#model").input_value())
                assert [v["lower"] for v in built["variables"]]==[0,0]
                assert built["objectives"][0]["sense"]=="max" and built["objectives"][0]["coefficients"]==[3,2]
                assert [r["coefficients"] for r in built["linear_rows"]]==[[1,1],[1,0],[0,1]]
                assert [r["upper"] for r in built["linear_rows"]]==[4,2,3]
                page.click("#validate")
                expect(page.locator("#status")).to_have_text("Model validated")
                before=page.locator("#history option").count()
                page.locator("#method").select_option("highs-lp")
                page.click("#solve")
                expect(page.locator("#history option")).to_have_count(before+1,timeout=45000)
                objective(page,10)
                expect(page.locator("#figure")).to_be_visible(timeout=30000)
                page.locator("summary").filter(has_text="Animation export").click()
                page.locator("#animationfps").fill("2");page.locator("#animationduration").fill("1")
                page.click("#animate")
                expect(page.locator("#animationframes")).to_be_enabled(timeout=60000)
                manifest=json.loads(page.locator("#animationresult").text_content())
                assert manifest["frames"]==2 and manifest["width"]==1280 and manifest["height"]==720
                assert manifest["event_kinds"][-1]=="status"
                with page.expect_download() as downloaded:page.click("#animationframes")
                downloaded.value.save_as(a.output/"browser-frames.zip")
                import hashlib
                with zipfile.ZipFile(a.output/"browser-frames.zip") as z:
                    assert z.testzip() is None
                    stored=json.loads(z.read("manifest.json"));assert stored==manifest
                    for name,sha in manifest["frame_sha256"].items():assert hashlib.sha256(z.read(name)).hexdigest()==sha
                if manifest["status"]=="mp4_verified":
                    with page.expect_download() as downloaded:page.click("#animationmp4")
                    downloaded.value.save_as(a.output/"browser-animation.mp4")
                    assert hashlib.sha256((a.output/"browser-animation.mp4").read_bytes()).hexdigest()==manifest["mp4_sha256"]
                else:
                    expect(page.locator("#animationmp4")).to_be_disabled()
                    assert manifest["warning"]
                page.locator("summary").filter(has_text="Persistent sweep recovery").click()
                page.click("#checkpointrefresh")
                expect(page.locator("#checkpointlist option")).to_have_count(2)
                page.locator("#checkpointlist").select_option(recovery_id)
                expect(page.locator("#checkpointinfo")).to_contain_text('"state": "recoverable"')
                expect(page.locator("#checkpointresume")).to_be_enabled()
                # Preview and reimport a neutral CSV without altering the model until applied.
                page.locator("summary").filter(has_text="Coefficient CSV").click()
                with page.expect_download() as downloaded:page.click("#exportcsv")
                downloaded.value.save_as(a.output/"model.csv")
                page.locator("#csvfile").set_input_files(a.output/"model.csv")
                expect(page.locator("#applycsv")).to_be_enabled()
                page.click("#applycsv")
                expect(page.locator("#status")).to_have_text("Validated coefficient table applied")
                page.locator("#model").fill(json.dumps({"schema_version":"1.0","id":"bad","revision":1,"title":"bad","variables":[{"id":"x","name":"x","kind":"continuous","lower":0,"upper":1}],"objectives":[{"id":"f","sense":"min","kind":"expression","expression":"__import__('os')"}]}))
                page.click("#validate")
                expect(page.locator("#errors")).to_contain_text("unsupported AST node")
                page.locator("#checkpointlist").select_option(recovery_id)
                before=page.locator("#history option").count()
                page.click("#checkpointresume")
                expect(page.locator("#history option")).to_have_count(before+1,timeout=45000)
                expect(page.locator("#experimentview")).to_be_visible(timeout=10000)
                recovered=json.loads(page.locator("#experiment").text_content())
                assert recovered["runs"][0]["result"]["run_id"]==original_run
                assert recovered["runs"][0]["reused"]
                assert [row["result"]["candidate"]["objective_values"][0] for row in recovered["runs"]]==[3,6,8]
                assert recovered["runs"][1]["previous_attempts"][-1]["state"]=="interrupted_checkpoint"
                assert recovered["budget"]["charged_evaluations"]==40
                expect(page.locator("#checkpointinfo")).to_contain_text('"state": "complete"')
                expect(page.locator("#checkpointresume")).to_be_disabled()
                page.screenshot(path=str(a.output/"recovered-sweep.png"),full_page=True)
                (a.output/"recovered-sweep.json").write_text(json.dumps(recovered,indent=2),encoding="utf-8")
                (a.output/"ui-latency.json").write_text(json.dumps(ui_timings,indent=2),encoding="utf-8")
                (a.output/"gallery-browser-timings.json").write_text(json.dumps(timings,indent=2),encoding="utf-8")
                (a.output/"gallery-loaded.json").write_text(json.dumps(ids),encoding="utf-8")
                assert not external,external
                assert not errors,errors
            except Exception:
                page.screenshot(path=str(a.output/"failure.png"),full_page=True)
                (a.output/"browser-diagnostics.json").write_text(json.dumps({"page_errors":errors,"external_requests":external,"status":page.locator("#status").text_content(),"errors":page.locator("#errors").text_content()},indent=2),encoding="utf-8")
                raise
            finally:browser.close()
    finally:
        p.terminate()
        try:p.wait(5)
        except subprocess.TimeoutExpired:p.kill();p.wait()
if __name__=="__main__":main()
