import time
import pytest
from fastapi.testclient import TestClient
from aetheroptimization.web import create_app
from aetheroptimization.gallery import load_example
from aetheroptimization import solve
from aetheroptimization.render import frame_map,figure_bytes

def test_render():
    p=load_example("F01-production");r=solve(p)
    raw,data=figure_bytes(p,r,"feasible-region","png",samples=21)
    assert raw.startswith(b"\x89PNG")
    assert data["candidate"]["x"]==pytest.approx([2,2])
    assert data["render_evaluations"]==441
    assert frame_map(13,5)==[0,3,6,9,12]

def test_web(tmp_path):
    with TestClient(create_app(checkpoint_dir=tmp_path/"checkpoints"),base_url="http://127.0.0.1:8767") as client:
        assert client.get("/").status_code==200
        assert client.get("/",headers={"host":"evil.example"}).status_code==403
        assert client.get("/",headers={"origin":"http://evil.example"}).status_code==403
        p=client.get("/api/v1/examples/F01-production").json()
        assert client.post("/api/v1/jobs",json={"model":p}).status_code==403
        nonce=client.get("/api/v1/session").json()["nonce"]
        headers={"x-aether-session":nonce}
        r=client.post("/api/v1/jobs",json={"model":p},headers=headers)
        assert r.status_code==202
        id=r.json()["id"]
        deadline=time.monotonic()+35
        while time.monotonic()<deadline:
            result=client.get("/api/v1/jobs/"+id).json()
            if result["state"]!="running":break
            time.sleep(.1)
        assert result["state"]=="finished",result
        assert result["result"]["candidate"]["objective_values"]==pytest.approx([10])
        assert client.post("/api/v1/jobs/"+id+"/cancel",headers=headers).json()["state"]=="finished"
        assert client.get("/api/v1/jobs/"+id+"/plot?kind=solution&format=svg").status_code==200
