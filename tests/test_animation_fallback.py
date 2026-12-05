from aetheroptimization.gallery import examples,load_example
from aetheroptimization.solver import solve
from aetheroptimization.model import SolveRequest
from aetheroptimization.render import animate,frame_map
def test_observed_frames_without_ffmpeg(tmp_path,monkeypatch):
    p=load_example(next(x for x in examples() if x.startswith("F07-")))
    r=solve(p,SolveRequest(method_id="scalar-bounded"))
    monkeypatch.setattr("aetheroptimization.render.shutil.which",lambda _:None)
    output=tmp_path/"trace.mp4"
    m=animate(p,r,output,fps=2,duration=1)
    actual=[e["seq"] for e in r["trace"]]
    objective_events=[e["seq"] for e in r["trace"] if e["objective"] is not None]
    assert m["status"]=="frames_only"
    assert m["frames"]==2 and m["event_sequences"]==[actual[0],actual[-1]]
    assert m["event_kinds"][-1]=="status" and m["last_objective_sequence"]==objective_events[-1]
    assert not output.exists()
    assert len(list(output.with_suffix(".frames").glob("frame-*.png")))==2
    assert (output.with_suffix(".frames")/"frame-000000.png").read_bytes().startswith(b"\x89PNG")
    assert frame_map(23,180)==frame_map(23,180) and frame_map(23,180)[-1]==22
