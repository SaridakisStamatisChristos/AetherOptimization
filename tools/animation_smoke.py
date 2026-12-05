from pathlib import Path
import json
from aetheroptimization.gallery import examples,load_example
from aetheroptimization.model import SolveRequest
from aetheroptimization.solver import solve
from aetheroptimization.render import animate
p=load_example(next(x for x in examples() if x.startswith("F07-")))
r=solve(p,SolveRequest(method_id="scalar-bounded"))
target=Path("qualification/animation/trace.mp4");target.parent.mkdir(parents=True,exist_ok=True)
manifest=animate(p,r,target,fps=30,duration=6)
assert manifest["frames"]==180
assert len(list(target.with_suffix(".frames").glob("frame-*.png")))==180
assert manifest["status"] in ("mp4_verified","frames_only")
print(json.dumps(manifest))
