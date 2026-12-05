import time
from pathlib import Path
from aetheroptimization.jobs import JobManager
from aetheroptimization.model import SolveRequest,canonical_bytes
from aetheroptimization.gallery import load_example

def stalled_worker(model,request,kind,options,path):
    Path(path).with_suffix(".events.jsonl").write_bytes(canonical_bytes({"seq":1,"elapsed":0.0,"kind":"incumbent","x":[2,2],"objective":10,"provenance":"adapter"})+b"\n")
    time.sleep(120)

def test_cancel_reconnect_and_reap(monkeypatch):
    import aetheroptimization.jobs as jobs
    monkeypatch.setattr(jobs,"_worker",stalled_worker)
    manager=JobManager()
    try:
        job=manager.submit(load_example("F01-production"),SolveRequest(time_seconds=30))
        deadline=time.monotonic()+15
        while not manager.events(job)["events"] and time.monotonic()<deadline:time.sleep(.05)
        page=manager.events(job)
        assert page["events"] and page["next_after"]==1
        assert manager.events(job,after=1)["events"]==[]
        result=manager.cancel(job)
        assert result["state"]=="cancelled"
        assert result["result"]["claim"] in ("feasible_only","none")
        assert not manager.jobs[job]["process"].is_alive()
        assert manager.cancel(job)["state"]=="cancelled"
    finally:manager.close()
