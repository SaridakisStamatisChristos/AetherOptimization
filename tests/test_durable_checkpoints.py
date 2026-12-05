import time
import pytest
from aetheroptimization import SolveRequest
from aetheroptimization.gallery import load_example
from aetheroptimization.jobs import JobManager,_worker as real_worker
from aetheroptimization.checkpoints import CheckpointStore

def interrupted_worker(model,request,kind,options,path):
    from aetheroptimization import experiments
    real=experiments.solve
    def stall(p,q):
        if p.parameters["capacity"]==2:time.sleep(120)
        return real(p,q)
    experiments.solve=stall
    real_worker(model,request,kind,options,path)

def wait(manager,id,timeout=25):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        result=manager.get(id)
        if result["state"]!="running":return result
        time.sleep(.05)
    raise AssertionError("worker did not finish")

def test_actual_hard_kill_and_restart(tmp_path,monkeypatch):
    from aetheroptimization import jobs
    root=tmp_path/"durable";m=JobManager(root)
    p=load_example("F15-capacity");q=SolveRequest(seed=12,max_evaluations=10,time_seconds=5)
    options=dict(parameter="capacity",values=[1,2,3],total_evaluations=40,total_seconds=30)
    monkeypatch.setattr(jobs,"_worker",interrupted_worker)
    try:
        job=m.submit(p,q,"sweep",options);cid=m.jobs[job]["checkpoint_id"]
        end=time.monotonic()+15
        while time.monotonic()<end:
            raw=m.checkpoints.read(cid)
            if raw and raw["payload"]["snapshot"].get("pending",{} ) and raw["payload"]["snapshot"]["pending"]["index"]==1:break
            time.sleep(.05)
        else:raise AssertionError("second child never reserved")
        first=raw["payload"]["snapshot"]["runs"][0]["result"]["run_id"]
        assert m.checkpoints.list()[0]["state"]=="active"
        with pytest.raises(RuntimeError):
            with m.checkpoints.lease(cid):pass
        proc=m.jobs[job]["process"];proc.kill();proc.join()
        assert wait(m,job)["result"]["runs"][0]["result"]["run_id"]==first
    finally:m.close()
    monkeypatch.setattr(jobs,"_worker",real_worker)
    new=JobManager(root)
    try:
        assert new.checkpoints.list()[0]["can_resume"]
        job,_=new.resume_sweep(cid)
        done=wait(new,job)
        assert done["state"]=="finished",done
        r=done["result"]
        assert r["runs"][0]["reused"] and r["runs"][0]["result"]["run_id"]==first
        assert [x["result"]["candidate"]["objective_values"][0] for x in r["runs"]]==[3,6,8]
        assert r["runs"][1]["previous_attempts"][-1]["state"]=="interrupted_checkpoint"
        assert r["runs"][1]["previous_attempts"][-1]["result"] is None
        assert r["budget"]["charged_evaluations"]==40
        assert r["budget"]["charged_seconds"]>=r["budget"]["actual_seconds"]+4.99
        assert new.checkpoints.list()[0]["state"]=="complete"
    finally:new.close()

def test_corrupt_snapshot_rejected(tmp_path):
    p=load_example("F15-capacity");store=CheckpointStore(tmp_path)
    id=store.create(p,SolveRequest(seed=3),{"parameter":"capacity","values":[1]})
    store.write(id,{"runs":[]})
    path=store.folder(id)/"latest.json";path.write_text('{"payload":{},"sha256":"bad"}')
    assert store.list()[0]["state"]=="invalid"
    with pytest.raises(ValueError):store.read(id)
    with pytest.raises(ValueError):store.folder("../outside")
