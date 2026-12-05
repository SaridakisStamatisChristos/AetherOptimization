"""Immutable declarative models; no executable content."""
from __future__ import annotations
import hashlib
import json
import math
from pathlib import Path
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

Finite = Annotated[float, Field(allow_inf_nan=False, strict=True)]
Positive = Annotated[float, Field(gt=0, allow_inf_nan=False, strict=True)]
Id = Annotated[str, Field(pattern=r"^[A-Za-z][A-Za-z0-9_.-]{0,63}$")]
class Frozen(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

class FrozenDict(dict):
    def _deny(self,*args,**kwargs):raise TypeError("immutable model mapping")
    __setitem__=__delitem__=clear=pop=popitem=setdefault=update=__ior__=_deny

def freeze(value):
    if isinstance(value,dict):return FrozenDict({k:freeze(v) for k,v in value.items()})
    if isinstance(value,(list,tuple)):return tuple(freeze(v) for v in value)
    return value

class Variable(Frozen):
    id: Id
    name: str
    kind: Literal["continuous", "integer", "binary"]
    lower: Finite | None
    upper: Finite | None
    scale: Positive = 1.0
    unit: str = ""
    initial: Finite | None = None

    @model_validator(mode="after")
    def check(self):
        lo, hi = self.bounds
        if lo is not None and hi is not None and lo > hi:
            raise ValueError("empty variable domain")
        if self.kind != "continuous" and lo is not None and hi is not None and math.ceil(lo) > math.floor(hi):
            raise ValueError("empty integer domain")
        if self.initial is not None and self.kind != "continuous" and self.initial != round(self.initial):
            raise ValueError("noninteger initial value")
        if self.initial is not None and ((lo is not None and self.initial < lo) or (hi is not None and self.initial > hi)):
            raise ValueError("initial outside bounds")
        return self

    @property
    def bounds(self):
        if self.kind == "binary":
            return max(0., self.lower if self.lower is not None else 0.), min(1., self.upper if self.upper is not None else 1.)
        return self.lower, self.upper

class Objective(Frozen):
    id: Id
    sense: Literal["min", "max"]
    kind: Literal["linear", "quadratic", "expression"]
    coefficients: tuple[Finite, ...] = ()
    matrix: tuple[tuple[Finite, ...], ...] = ()
    expression: str | None = None
    constant: Finite = 0.
    unit: str = ""

class SparseRow(Frozen):
    indices: tuple[Annotated[int, Field(strict=True)], ...]
    data: tuple[Finite, ...]

    @model_validator(mode="after")
    def check(self):
        if len(self.indices) != len(self.data) or any(type(i) is not int or i < 0 for i in self.indices) or tuple(sorted(set(self.indices))) != self.indices:
            raise ValueError("sparse indices must be unique, sorted and nonnegative")
        return self

class LinearRow(Frozen):
    id: Id
    coefficients: tuple[Finite, ...] | SparseRow
    lower: Finite | None
    upper: Finite | None
    scale: Positive = 1.
    unit: str = ""

    @model_validator(mode="after")
    def check(self):
        if self.lower is not None and self.upper is not None and self.lower > self.upper:
            raise ValueError("contradictory row bounds")
        if self.lower is None and self.upper is None:
            raise ValueError("row must constrain at least one side")
        return self

class NonlinearRow(Frozen):
    id: Id
    expression: str
    lower: Finite | None
    upper: Finite | None
    scale: Positive = 1.
    unit: str = ""

    @model_validator(mode="after")
    def check(self):
        if self.lower is None and self.upper is None:
            raise ValueError("row must constrain at least one side")
        if self.lower is not None and self.upper is not None and self.lower > self.upper:
            raise ValueError("contradictory row bounds")
        return self

def strict_loads(raw):
    def pairs(items):
        d = {}
        for k, v in items:
            if k in d:
                raise ValueError("duplicate JSON key: " + k)
            d[k] = v
        return d
    def invalid(value):
        raise ValueError("nonfinite JSON: " + value)
    def finite_float(value):
        result=float(value)
        if not math.isfinite(result):raise ValueError("nonfinite JSON number")
        return result
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid,parse_float=finite_float)

def canonical_bytes(value):
    def normalize(v):
        if isinstance(v, float) and v == 0:
            return 0.0
        if isinstance(v, dict):
            return {k: normalize(x) for k, x in v.items()}
        if isinstance(v, (list, tuple)):
            return [normalize(x) for x in v]
        return v
    return json.dumps(normalize(value), sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")

class ProblemSpec(Frozen):
    schema_version: Literal["1.0"]
    id: Id
    revision: int = Field(ge=1, strict=True)
    title: str
    parameters: dict[Id, Finite] = Field(default_factory=dict)
    variables: tuple[Variable, ...] = Field(min_length=1, max_length=100000)
    objectives: tuple[Objective, ...] = Field(min_length=1, max_length=16)
    linear_rows: tuple[LinearRow, ...] = Field(default=(), max_length=100000)
    nonlinear_rows: tuple[NonlinearRow, ...] = Field(default=(), max_length=256)
    metadata: dict = Field(default_factory=dict)

    @model_validator(mode="before")
    @classmethod
    def preflight(cls,raw):
        if isinstance(raw,dict):
            rows=raw.get("linear_rows",[])
            if isinstance(rows,(list,tuple)):
                entries=0
                for row in rows:
                    if not isinstance(row,dict):continue
                    c=row.get("coefficients",[])
                    if isinstance(c,dict):c=c.get("data",[])
                    if isinstance(c,(list,tuple)):entries+=len(c)
                    if entries>2000000:raise ValueError("matrix resource limit before typed allocation")
        return raw

    @model_validator(mode="after")
    def check(self):
        from .expression import compile_expression
        n = len(self.variables)
        names = {v.id for v in self.variables}
        if len(names) != n or names.intersection(self.parameters):
            raise ValueError("duplicate or ambiguous symbol")
        symbols = names | set(self.parameters)
        rows = self.linear_rows + self.nonlinear_rows
        if len({r.id for r in rows}) != len(rows) or len({o.id for o in self.objectives}) != len(self.objectives):
            raise ValueError("duplicate row or objective ID")
        entries = 0
        for row in self.linear_rows:
            c = row.coefficients
            if isinstance(c, SparseRow):
                if c.indices and c.indices[-1] >= n:
                    raise ValueError("sparse index out of bounds")
                entries += len(c.data)
            else:
                if len(c) != n:
                    raise ValueError("row dimension mismatch")
                entries += n
            if entries > 2000000:
                raise ValueError("matrix resource limit")
        for o in self.objectives:
            if o.kind in ("linear", "quadratic") and len(o.coefficients) != n:
                raise ValueError("objective dimension mismatch")
            if o.kind == "quadratic":
                if n > 256 or len(o.matrix) != n or any(len(r) != n for r in o.matrix):
                    raise ValueError("quadratic dimension/resource limit")
                for i in range(n):
                    for j in range(i):
                        if o.matrix[i][j] != o.matrix[j][i]:
                            raise ValueError("quadratic matrix must be symmetric")
            elif o.matrix:
                raise ValueError("unexpected quadratic matrix")
            if o.kind == "expression":
                if o.expression is None or o.coefficients:
                    raise ValueError("expression objective required")
                compile_expression(o.expression, symbols)
            elif o.expression is not None:
                raise ValueError("unexpected objective expression")
        if self.nonlinear_rows or any(o.kind != "linear" for o in self.objectives):
            if n > 256:
                raise ValueError("nonlinear dimension limit")
        for r in self.nonlinear_rows:
            compile_expression(r.expression, symbols)
        canonical_bytes(self.model_dump(mode="json"))
        object.__setattr__(self,"parameters",freeze(self.parameters))
        object.__setattr__(self,"metadata",freeze(self.metadata))
        return self

    @classmethod
    def load(cls, path):
        p = Path(path)
        if p.stat().st_size > 256 * 1024**2:
            raise ValueError("model exceeds file limit")
        return cls.model_validate(strict_loads(p.read_bytes()))

    @property
    def model_hash(self):
        return hashlib.sha256(canonical_bytes(self.model_dump(mode="json"))).hexdigest()

    def snapshot(self):
        return self.model_validate_json(self.model_dump_json())

class Tolerances(Frozen):
    abs_factor: Positive = Field(default=1e-8, le=1e-3)
    relative: Positive = Field(default=1e-7, le=1e-3)
    integrality: Positive = Field(default=1e-6, lt=0.5)
    stationarity: Positive = Field(default=1e-6, le=1e-2)
    gap: Positive = Field(default=1e-7, le=1e-3)

# Public, bounded method-specific options. No arbitrary provider kwargs.
METHOD_OPTIONS={
    "scalar-bounded":{"xatol":("float",1e-12,1e-2)},
    "bfgs":{"gtol":("float",1e-12,1e-3)},
    "lbfgsb":{"gtol":("float",1e-12,1e-3)},
    "slsqp":{"ftol":("float",1e-14,1e-6)},
    "qp-small":{"ftol":("float",1e-14,1e-6)},
    "multistart":{"starts":("int",1,64),"gtol":("float",1e-12,1e-3)},
    "differential-evolution":{"popsize":("int",5,100),"tol":("float",1e-12,1e-3)},
}
class SolveRequest(Frozen):
    method_id: str = "auto"
    seed: int | None = Field(default=None, ge=0, lt=2**64, strict=True)
    initial_point: tuple[Finite, ...] | None = None
    max_evaluations: int = Field(default=10000, gt=0, le=1000000, strict=True)
    max_iterations: int = Field(default=1000, gt=0, le=1000000, strict=True)
    max_constraint_evaluations: int = Field(default=1000000, gt=0, le=1000000, strict=True)
    options: dict[str, Annotated[int, Field(strict=True)] | Finite] = Field(default_factory=dict)
    time_seconds: Positive = Field(default=30., le=3600.)
    max_trace_rows: int = Field(default=10000, ge=3, le=100000, strict=True)
    tolerances: Tolerances = Field(default_factory=Tolerances)

    @model_validator(mode="after")
    def check_options(self):
        allowed=METHOD_OPTIONS.get(self.method_id,{})
        for key,value in self.options.items():
            if key not in allowed:raise ValueError("unsupported method option: "+key)
            kind,lo,hi=allowed[key]
            if (kind=="int" and type(value) is not int) or type(value) not in (int,float) or not math.isfinite(value) or not lo<=value<=hi:
                raise ValueError("invalid method option: "+key)
        object.__setattr__(self,"options",freeze(self.options))
        return self
