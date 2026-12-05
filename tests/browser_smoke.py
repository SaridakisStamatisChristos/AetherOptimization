"""Actual browser and installed workbench; run explicitly in native qualification."""
import argparse
from pathlib import Path
import subprocess
import sys
import time
import urllib.request
from playwright.sync_api import sync_playwright

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--output",type=Path,required=True);a=parser.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    port=18767;url="http://127.0.0.1:"+str(port)
    p=subprocess.Popen([sys.executable,"-m","aetheroptimization","serve","--port",str(port)])
    try:
        for i in range(100):
            try:
                urllib.request.urlopen(url,timeout=.5).close();break
            except OSError:time.sleep(.2)
        else:raise RuntimeError("local server failed to start")
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            page=browser.new_page(viewport={"width":1280,"height":800})
            external=[]
            def route(r):
                if r.request.url.startswith(url+"/"):r.continue_()
                else:external.append(r.request.url);r.abort()
            page.route("**/*",route);page.goto(url)
            page.wait_for_function("document.getElementById('status').textContent === 'Ready'")
            assert page.locator("#gallery").input_value()=="F01-production"
            assert page.locator("#objectives .editcard").count()>=1
            assert page.locator("#rows .editcard").count()>=1
            page.click("#solve")
            page.wait_for_function("document.getElementById('candidate').textContent === 'feasible'",timeout=35000)
            page.wait_for_function("!document.getElementById('figure').hidden")
            assert "numerically_certified_global" in page.locator("#claim").inner_text()
            page.screenshot(path=str(a.output/"production-desktop.png"),full_page=True)
            page.set_viewport_size({"width":1024,"height":800})
            page.screenshot(path=str(a.output/"production-narrow.png"),full_page=True)
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+1")
            assert not external,external
            page.locator("#rows .editcard").first.get_by_label("upper",exact=True).fill("3")
            page.locator("#rows .editcard").first.get_by_label("upper",exact=True).press("Tab")
            page.wait_for_function("document.getElementById(\'status\').textContent.includes(\'historical\')")
            page.click("#solve")
            page.wait_for_function("document.getElementById(\'history\').options.length===2",timeout=35000)
            page.wait_for_function("JSON.parse(document.getElementById(\'result\').textContent).candidate.objective_values[0]===8",timeout=35000)
            page.locator("#history").select_option(index=0);page.click("#inspect")
            page.wait_for_function("JSON.parse(document.getElementById(\'result\').textContent).candidate.objective_values[0]===10")
            browser.close()
    finally:
        p.terminate()
        try:p.wait(5)
        except subprocess.TimeoutExpired:p.kill();p.wait()
if __name__=="__main__":main()
