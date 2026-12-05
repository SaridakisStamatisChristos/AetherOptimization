# AetherOptimization

![AetherOptimization architecture](docs/assets/overview.svg)

[![License: MIT](https://img.shields.io/badge/license-MIT-78d8c9.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](pyproject.toml)
[![Scientific core](https://github.com/SaridakisStamatisChristos/AetherOptimization/actions/workflows/ci.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherOptimization/actions)

**A local-first scientific optimization workstation and reusable Python SDK.** Model, solve, verify, compare, visualize, and preserve optimization experiments on ordinary CPUs. No paid APIs, cloud login, mandatory GPU or network at runtime.

**Version 1.0.0rc1 — candidate under qualification.** This designation is not a claim that every acceptance requirement passed. The [master specification](docs/Master-Implementation-Handoff.md), [requirement ledger](evidence/requirements.json), [evidence gates](evidence/gates.json), and [native CI](https://github.com/SaridakisStamatisChristos/AetherOptimization/actions) are the authoritative status sources. Campaigns G–L remain specification-only.

## Scientific capabilities

| Method family | Engine / approach | Evidence boundary |
|---|---|---|
| Continuous linear programming | HiGHS sparse LP | Independently checked primal, dual and gap |
| Mixed-integer linear programming | HiGHS MILP | Feasible candidate, reported bound and recomputed gap |
| Bounded scalar optimization | Scalar minimization and endpoints | Best observed or supported claim |
| Unconstrained / box optimization | BFGS, L-BFGS-B | Independently checked local stationarity where supported |
| General nonlinear constraints | SLSQP | Original constraint and stationarity checks |
| Small convex quadratic programming | Constrained minimization and PSD certificate | Numerical global claim only when verified |
| Global-search heuristics | Multistart, seeded differential evolution | Best observed, not a proof of global optimality |
| Controlled experiments | Method comparisons, parameter sweeps, weighted and epsilon Pareto | Explicit budgets, provenance and observed nondominance |

## Architecture

```mermaid
flowchart LR
  M[Typed immutable model] --> V[Validate & canonicalize]
  V --> P[SciPy / HiGHS adapters]
  P --> F[Independent original-model feasibility]
  P --> C[Certificates & bounds]
  F --> R[Typed result]
  C --> R
  R --> S[Local workbench]
  R --> K[SDK / CLI]
  R --> A[Reproducible project / publication]
```

Termination, candidate feasibility and optimality claims are distinct fields. A provider success flag does not certify feasibility or global optimality. Unsupported methods, invalid data and exhausted budgets remain explicit. Exact-rational reference tools independently check bounded discrete and two-dimensional linear problems; numerical certificates are not formal exact proofs.

## Reference problem

![Analytic F01 reference solution](docs/assets/production.svg)

The F01 optimum is 10 at (2, 2). The active capacity constraints and independently checked dual evidence are available in the run result. Explore the other packaged gallery fixtures for free variables, infeasibility, unboundedness, discrete gaps, nonlinear constraints, degeneracy and multiobjective trade-offs.

## Install and run

Python 3.11 or 3.12. See [native/offline installation](docs/install.md) for wheelhouse creation, hashed dependency locking and repeatable offline installation. Development installation:

```sh
python -m pip install '.[studio,test]'
aetheropt doctor --json
aetheropt examples list
aetheropt examples copy F01-production model.json
aetheropt solve model.json --method highs-lp --require-claim numerical-global --output runs/first
aetheropt render runs/first --plot feasible-region --format svg --output first.svg
aetheropt serve
```

Open http://127.0.0.1:8767 locally. The server binds to loopback only. The interface uses local static assets and a restricted content security policy.

## Workbench

- Edit variables, bounds, objectives, linear/nonlinear constraints and parameters. Import JSON or preview coefficient CSV before applying.
- Select compatible methods and bounded options; inspect termination, feasibility, certificates and gaps independently.
- Explore convergence, objective landscapes, feasible regions, solutions, and explicit higher-dimensional slices. Pan, zoom and inspect data.
- Compare methods, sweep parameters, and explore observed Pareto trade-offs.
- Inspect historical runs, replay observed events, export PNG/SVG, project archives and publication ZIPs.
- Export observed-trace animations directly from the browser (verified MP4 or PNG-frame ZIP fallback), and resume durable local sweeps after interruption. See [recovery and animation](docs/recovery-animation.md) for precise scope and budget semantics.

Real browser captures and benchmark records are produced by [native qualification](https://github.com/SaridakisStamatisChristos/AetherOptimization/actions/workflows/native-qualification.yml). The diagrams above are explanatory, not simulated screenshots.

## Python SDK

```python
from aetheroptimization import ProblemSpec, SolveRequest, solve, derivative_audit

p = ProblemSpec.load("model.json")
r = solve(p, SolveRequest(method_id="highs-lp"))
print(r.termination, r.candidate_state, r.claim)
if r.candidate_state == "feasible":
    print(r.candidate.x, r.candidate.objective_values)
    print(derivative_audit(p, r.candidate.x))
```

Raw CSR interchange is exposed through `import_csr` and `export_csr`. Project exports preserve canonical model identity, request, evidence and observed trace. Imported historical claims are not automatically recertified.

See [SDK and CLI examples](docs/sdk-cli.md), [fixture derivations](docs/fixture-derivations.md), [native runtime locks](locks/) and [acceptance checkpoint](docs/implementation-status.md).

## Qualification and reproducibility

```sh
python -m pytest -q
python tools/schema_export.py qualification/schemas
python tools/wheelhouse.py prepare wheelhouse
python tools/wheelhouse.py verify wheelhouse
python benchmarks/run.py --output qualification/benchmarks
```

Native qualification targets Ubuntu 24.04 and Windows with both supported Python versions. Tests exercise independent numerical references, adversarial provider outputs, model limits, installed-wheel operation, browser workflows, and measured workloads. The benchmark artifacts record actual timing samples, platform, dependency versions and workload metadata; no unsupported speed-up claims are made. Optional FFmpeg export reports when the encoder is unavailable rather than fabricating a movie.

## Roadmap and contribution

| Campaign | Scope |
|---|---|
| A–B | Scientific kernel; linear and integer optimization |
| C–D | Nonlinear optimization; controlled experiments |
| E–F | Workstation; verification and packaging |
| G–L | Future expansion, preserved verbatim in the master specification |

Use [the master handoff](docs/Master-Implementation-Handoff.md) to review acceptance requirements, and [the ledger](evidence/requirements.json) to distinguish implemented functionality from verified evidence. Contributions should include numerical regression or adversarial tests as appropriate. Do not silently downgrade evidence requirements to achieve green CI.

## License

[MIT](LICENSE) for original source. Dependencies retain their upstream terms; see [third-party notices](THIRD_PARTY_NOTICES.md). Scientific use requires appropriate domain validation.
