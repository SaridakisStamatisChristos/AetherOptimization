import hashlib
import json
import struct
import time
import zipfile
import io
import pytest
from fastapi.testclient import TestClient
from aetheroptimization.web import create_app
from aetheroptimization.gallery import load_example
from aetheroptimization import SolveRequest
from aetheroptimization.checkpoints import CheckpointStore
from aetheroptimization.experiments import sweep
from aetheroptimization.render import animation_settings

def wait(client,id):
    deadline=time.monotonic()+60
    while time.monotonic()<deadline:
        r=client.get("/api/v1/jobs/"+id).json()
        if r["state"]!="running":return r
        time.sleep(.05)
    raise AssertionError("job timed out")

def headers(client):return {"x-aether-session":client.get("/api/v1/session").json()["nonce"]}

def test_recovery_api_after_server_restart(tmp_path):
    root=tmp_path/"checkpoints"
    p=load_example("F15-capacity");q=SolveRequest(seed=12,max_evaluations=10,time_seconds=5)
    options=dict(parameter="capacity",values=[1,2,3],total_evaluations=40,total_seconds=30.)
    store=CheckpointStore(root);cid=store.create(p,q,options)
    class Crash(Exception):pass
    def save(snapshot):
        store.write(cid,snapshot)
        if snapshot.get("pending") and snapshot["pending"]["index"]==1:raise Crash()
    with pytest.raises(Crash):sweep(p,request=q,on_checkpoint=save,**options)
    first=store.read(cid)["payload"]["snapshot"]["runs"][0]["result"]["run_id"]
    with TestClient(create_app(checkpoint_dir=root),base_url="http://127.0.0.1:8767") as client:
        assert client.get("/api/v1/checkpoints").json()[0]["can_resume"]
        assert client.post("/api/v1/checkpoints/"+cid+"/resume").status_code==403
    with TestClient(create_app(checkpoint_dir=root),base_url="http://127.0.0.1:8767") as client:
        started=client.post("/api/v1/checkpoints/"+cid+"/resume",headers=headers(client))
        assert started.status_code==202,started.text
        r=wait(client,started.json()["id"])
        assert r["state"]=="finished",r
        assert r["result"]["runs"][0]["result"]["run_id"]==first
        assert r["result"]["budget"]["charged_evaluations"]==40
        assert client.get("/api/v1/checkpoints").json()[0]["state"]=="complete"

def test_animation_api_real_download(tmp_path):
    with TestClient(create_app(checkpoint_dir=tmp_path),base_url="http://127.0.0.1:8767") as client:
        p=load_example("F07-scalar");h=headers(client)
        started=client.post("/api/v1/jobs",json={"model":p.model_dump(mode="json")},headers=h)
        assert started.status_code==202
        id=started.json()["id"];result=wait(client,id)
        assert result["state"]=="finished"
        assert client.post("/api/v1/jobs/"+id+"/animation",json={"fps":2,"duration":1}).status_code==403
        assert client.post("/api/v1/jobs/"+id+"/animation",json={"fps":True},headers=h).status_code==422
        started=client.post("/api/v1/jobs/"+id+"/animation",json={"fps":2,"duration":1,"resolution":"1080p"},headers=h)
        assert started.status_code==202,started.text
        aid=started.json()["id"];state=wait(client,aid)
        assert state["state"]=="finished",state
        m=state["result"];trace=result["result"]["trace"]
        assert m["event_sequences"]==[trace[0]["seq"],trace[-1]["seq"]]
        archive=client.get("/api/v1/jobs/"+aid+"/animation?format=frames")
        assert archive.status_code==200
        with zipfile.ZipFile(io.BytesIO(archive.content)) as z:
            assert json.loads(z.read("manifest.json"))==m
            for name,sha in m["frame_sha256"].items():
                raw=z.read(name)
                assert struct.unpack(">II",raw[16:24])==(1920,1080)
                assert hashlib.sha256(raw).hexdigest()==sha
        mp4=client.get("/api/v1/jobs/"+aid+"/animation?format=mp4")
        if m["status"]=="mp4_verified":assert mp4.status_code==200 and hashlib.sha256(mp4.content).hexdigest()==m["mp4_sha256"]
        else:assert mp4.status_code==409 and m["warning"]

@pytest.mark.parametrize("args",[(True,1,"720p"),(30,float("nan"),"720p"),(60,60,"720p"),(30,6,"4k")])
def test_animation_resource_caps(args):
    with pytest.raises(ValueError):animation_settings(*args)
