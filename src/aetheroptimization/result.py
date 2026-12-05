"""Validated public result contract; mapping-compatible for JSON and callers."""
from typing import Literal
from pydantic import Field,model_validator
from .model import Frozen,Finite

Termination=Literal["completed","iteration_limit","evaluation_limit","time_limit","cancelled","infeasible_reported","unbounded_reported","infeasible_or_unbounded","numerical_error","invalid_model","unsupported","backend_unavailable","backend_error"]
CandidateState=Literal["absent","feasible","infeasible","invalid","not_checked"]
Claim=Literal["none","feasible_only","best_observed","local_stationary","solver_reported_optimum","gap_bounded","numerically_certified_global","exact_certified"]
class CandidateContract(Frozen):
    x: tuple[Finite,...]
    objective_values: tuple[Finite,...]
    normalized_objective: Finite | None = None

class TraceContract(Frozen):
    seq: int = Field(gt=0)
    elapsed: Finite = Field(ge=0)
    kind: Literal["evaluation","invalid_evaluation","accepted_iterate","incumbent","population_summary","bound","status"]
    x: tuple[Finite,...] | None = None
    objective: Finite | None = None
    provenance: Literal["adapter","backend"]

class ResultContract(Frozen):
    schema_version: Literal["1.0"]
    run_id: str = Field(pattern=r"^[a-f0-9]{32}$")
    model_hash: str = Field(pattern=r"^[a-f0-9]{64}$")
    request_hash: str = Field(pattern=r"^[a-f0-9]{64}$")
    method: str
    request: dict
    provider: str
    provider_version: str
    termination: Termination
    raw_status: int | None
    raw_message: str
    candidate: CandidateContract | None
    candidate_state: CandidateState
    claim: Claim
    certificate: dict | None
    bound: Finite | None
    gap: dict | None
    provider_gap: Finite | None
    feasibility: dict
    counts: dict[str,int | None]
    seed: int | None
    trace: tuple[TraceContract,...]
    warnings: tuple[str,...]
    environment: dict
    runtime_seconds: Finite = Field(ge=0)
    count_policy: str
    attempts: tuple[dict,...] | None = None

    @model_validator(mode="after")
    def check(self):
        if self.candidate_state!=self.feasibility.get("state"):
            raise ValueError("candidate state and feasibility disagree")
        if self.candidate_state=="feasible" and self.candidate is None:
            raise ValueError("missing feasible candidate")
        if self.candidate_state=="absent" and self.candidate is not None:
            raise ValueError("absent candidate has values")
        if self.claim!="none" and self.candidate_state!="feasible":
            raise ValueError("claim requires independently feasible candidate")
        if self.claim in ("numerically_certified_global","local_stationary","exact_certified") and not (self.certificate and self.certificate.get("verified") is True):
            raise ValueError("verified certificate required")
        if self.claim=="gap_bounded" and (self.bound is None or self.gap is None):
            raise ValueError("bound and gap required")
        if any(v is not None and v<0 for v in self.counts.values()):
            raise ValueError("negative count")
        if any(a.seq>=b.seq or a.elapsed>b.elapsed for a,b in zip(self.trace,self.trace[1:])):
            raise ValueError("unordered trace")
        return self

class Candidate(dict):
    @property
    def x(self):return tuple(self["x"])
    @property
    def objective_values(self):return tuple(self["objective_values"])

class SolveResult(dict):
    """JSON-compatible result with typed public attribute access."""
    @property
    def termination(self)->Termination:return self["termination"]
    @property
    def candidate_state(self)->CandidateState:return self["candidate_state"]
    @property
    def claim(self)->Claim:return self["claim"]
    @property
    def candidate(self)->Candidate | None:return None if self["candidate"] is None else Candidate(self["candidate"])
    @property
    def model_hash(self)->str:return self["model_hash"]
    @classmethod
    def checked(cls,raw):
        ResultContract.model_validate(raw)
        return cls(raw)
