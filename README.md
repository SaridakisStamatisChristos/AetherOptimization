# AetherOptimization

Local-first scientific optimization workstation and reusable Python SDK.

**Development branch / unqualified implementation.** Not a v1.0 release. The complete [master handoff](docs/Master-Implementation-Handoff.md) preserves A–L and all mathematical acceptance criteria. [Requirement ledger](evidence/requirements.json) tracks implementation and evidence separately.

```mermaid
flowchart LR
  M[Immutable model] --> S[Method registry]
  S --> P[SciPy / HiGHS]
  P --> V[Original model verifier]
  V --> E[Evidence and result]
  E --> W[Local workbench]
  E --> X[Reproducible exchange]
```

Implemented development scope: sparse continuous LP and MILP, bounded scalar minimization, BFGS, L-BFGS-B, SLSQP, small PSD QP, multistart and seeded differential evolution. LP dual certificates and small strictly convex QP numerical certificates require independently checked residuals and gap. Heuristics return best observed feasible candidates, never certified global solutions by termination alone.

### Run locally

See [native/offline installation](docs/install.md). For development, Python 3.11/3.12:

```sh
python -m pip install '.[studio,test]'
aetheropt doctor --json
aetheropt examples list
aetheropt examples copy F01-production model.json
aetheropt solve model.json --method highs-lp --output runs/first
aetheropt render runs/first --plot feasible-region --format svg --output first.svg
aetheropt serve
```

### SDK

```python
from aetheroptimization import ProblemSpec, SolveRequest, solve
p = ProblemSpec.load("model.json")
r = solve(p, SolveRequest(method_id="highs-lp"))
print(r["termination"], r["candidate_state"], r["claim"])
```

The UI and CLI share the numerical service. No paid APIs, cloud login, mandatory GPU or network at runtime. Model content is declarative; arbitrary Python from project files is forbidden. Scientific results are conditional on model assumptions. Current UI, packaging, experiment budgets, provenance and release gates have remaining acceptance work; see the ledger. G–L remain specification-only. No license grant is implied until owner selects a license.
