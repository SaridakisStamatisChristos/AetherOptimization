from importlib.resources import files
from .model import ProblemSpec,strict_loads
def examples():
    return sorted(p.name[:-5] for p in files("aetheroptimization").joinpath("examples").iterdir() if p.name.endswith(".json"))
def load_example(id):
    if id not in examples():raise ValueError("unknown gallery ID")
    return ProblemSpec.model_validate(strict_loads(files("aetheroptimization").joinpath("examples",id+".json").read_bytes()))
