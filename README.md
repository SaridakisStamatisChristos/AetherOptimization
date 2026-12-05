<div align="center">

<img src="docs/assets/overview.svg" alt="AetherOptimization — local scientific optimization workflow" width="100%">

**A scientific optimization workstation. A reusable computational engine. Your data stays local.**

[![License: MIT](https://img.shields.io/badge/license-MIT-78d8c9.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB.svg)](pyproject.toml)
[![Platforms](https://img.shields.io/badge/Platforms-Windows%20%7C%20Ubuntu-407a8c.svg)](docs/install.md)
[![Version](https://img.shields.io/badge/version-1.0.0rc1-7567a8.svg)](CHANGELOG.md)
[![Scientific core](https://github.com/SaridakisStamatisChristos/AetherOptimization/actions/workflows/ci.yml/badge.svg)](https://github.com/SaridakisStamatisChristos/AetherOptimization/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Scientific engine](#scientific-engine) · [Workbench](#scientific-workbench) · [SDK](#python-sdk) · [Evidence](#measured-performance) · [Roadmap](#roadmap)

</div>

---

## What is AetherOptimization?

AetherOptimization brings mathematical programming, numerical optimization and reproducible computational experiments into one CPU-capable, local-first environment. It combines a typed Python SDK, a command-line interface and a browser workstation built on established SciPy/HiGHS numerical methods.

Model a production plan. Solve constrained engineering problems. Explore nonlinear objectives. Compare algorithms under explicit budgets. Inspect an observed Pareto frontier. Save your scientific evidence, resume an interrupted sweep and export the recorded trajectory.

No mandatory GPU, cloud account, paid API or network at runtime.

> **Scientific principle:** termination, candidate feasibility and optimality are three different statements. A provider success flag is not an independent mathematical certificate.

## Scientific engine

| Capability | Method / foundation | Scientific evidence |
|---|---|---|
| Linear programming | HiGHS, sparse LP | Original-coordinate feasibility, independently checked primal/dual gap |
| Mixed-integer programming | HiGHS MILP | Feasible incumbent, reported bound and recomputed gap |
| Scalar optimization | Bounded scalar minimization | Observed candidates and explicit endpoints |
| Smooth unconstrained optimization | BFGS | Local stationarity diagnostics |
| Box-constrained optimization | L-BFGS-B | Projected gradient and bound checks |
| Nonlinear constrained optimization | SLSQP | Original constraint verification and local diagnostics |
| Small convex quadratic programs | Constrained minimization | Checked PSD and numerical certificate where supported |
| Global-search heuristics | Multistart and seeded differential evolution | Best observed, never an unsupported global proof |
| Scientific experiments | Method comparisons, parameter sweeps, weighted and epsilon Pareto | Deterministic seeds, explicit budgets, observed nondominance |

Immutable declarative models support continuous, integer and binary variables, units, sparse CSR interchange, safe mathematical expressions, explicit constraints and typed results. The engine includes independent analytic derivative audits and bounded exact reference oracles for selected discrete and two-dimensional linear problems.

### A mathematical example

<img src="docs/assets/production.svg" alt="Analytic F01 production planning feasible polygon and optimum" width="100%">

The F01 production-planning fixture reaches objective **10** at **(2, 2)**. Its active constraints, primal feasibility and dual evidence can be inspected separately. The figure is an analytic reference illustration, not a simulated application screenshot.

## Quick start

Requires Python 3.11 or 3.12. Clone the repository and install the studio in a fresh virtual environment.

```sh
git clone https://github.com/SaridakisStamatisChristos/AetherOptimization.git
cd AetherOptimization
python -m venv .venv
```

Activate on Ubuntu:

```sh
source .venv/bin/activate
```

Or on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Then:

```sh
python -m pip install '.[studio]'
aetheropt doctor --json
aetheropt serve
```

Open **http://127.0.0.1:8767**. The server binds to loopback; the interface uses local assets. For repeatable offline setup with exact platform-specific wheel hashes, follow [native installation](docs/install.md) and [runtime locks](locks/).

## Scientific workbench

| Model explorer | Scientific canvas | Run inspector |
|---|---|---|
| Editable variables and domains | Convergence and landscapes | Solver compatibility and options |
| Linear / nonlinear constraints | Feasible regions and explicit slices | Termination, feasibility, claim |
| Objectives, parameters and units | Pan, zoom and actual data inspection | Decisions, residuals and certificates |
| JSON and coefficient CSV | Observed-event timeline | Budgets, seeds and sensitivity |
| Gallery and revisions | Pareto and sweep charts | Historical results and exports |

**See the actual workstation:** [Ubuntu browser captures and exported artifacts](https://github.com/SaridakisStamatisChristos/AetherOptimization/actions/runs/47518392089/artifacts/15932306218) · [Windows browser captures](https://github.com/SaridakisStamatisChristos/AetherOptimization/actions/runs/47518392089/artifacts/15932121605). GitHub Actions artifacts may require authentication and expire under repository retention settings.

### Recovery and animation

<img src="docs/assets/recovery.svg" alt="Durable checkpoint and observed animation export workflow" width="100%">

A browser sweep saves completed child runs before the next child begins. The recovery panel discovers durable checkpoints across restarts, revalidates the completed children, and preserves their run IDs. An interrupted attempt is charged its reserved budget and retried only when the original experiment budget permits.

Animation export renders actual recorded observations at 720p or 1080p with configurable duration and fps. When FFmpeg/ffprobe are available and encoding passes verification, the browser offers MP4; otherwise it offers real numbered PNG frames and their integrity manifest. No invented solver events.

[Recovery and animation documentation](docs/recovery-animation.md)

## Architecture

```mermaid
flowchart LR
    A["Immutable problem + request"] --> B["Typed validation / sparse canonicalization"]
    B --> C["SciPy / HiGHS adapters"]
    C --> D["Original-model verification"]
    C --> E["Certificates / bounds"]
    D --> F["Typed result + observed trace"]
    E --> F
    F --> G["SDK / CLI"]
    F --> H["Browser workstation"]
    F --> I["Publication / animation"]
    F --> J["Durable sweep checkpoints"]
    J -->|"Verified child reuse"| B
```

Local spawned processes isolate computational jobs. Explicit resource limits, original-model reevaluation, deterministic seeds, versioned schemas, canonical hashes and reproducible archives make numerical evidence inspectable instead of merely decorative.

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

Create the example model and run the same engine through the CLI:

```sh
aetheropt examples copy F01-production model.json
aetheropt solve model.json --method highs-lp --require-claim numerical-global --output runs/first
aetheropt render runs/first --plot feasible-region --format svg --output first.svg
aetheropt animate runs/first --fps 30 --duration 6 --resolution 1080p --output trajectory.mp4
```

The optional studio dependencies enable rendering and the browser. SDK solves do not persist data unless explicitly requested. Historical imported evidence is not automatically recertified.

[SDK and CLI reference](docs/sdk-cli.md) · [Fixture derivations](docs/fixture-derivations.md) · [Public schemas](docs/schemas.md)

## Measured performance

<img src="docs/assets/benchmarks.svg" alt="Observed median runtime by workload from five repetitions on the Ubuntu CI runner" width="100%">

Measured on the native Ubuntu 24.04 / Python 3.12 qualification runner (4 logical CPUs, NumPy 2.2.6, SciPy 1.15.3). Five repetitions per workload, zero correctness failures in the 60 recorded repetitions. These are synthetic workload timings, not cross-machine guarantees or speedup claims.

| Workload | Median wall time | p95 |
|---|---:|---:|
| Binary knapsack, SDK | 5.53 ms | 7.56 ms |
| Dense 100-variable × 200-row validation | 16.78 ms | 18.82 ms |
| 25-case sweep | 67.48 ms | 68.69 ms |
| Seeded Rastrigin | 166.47 ms | 190.24 ms |
| Cold SDK import | 340.64 ms | 343.20 ms |
| 200 × 200 landscape PNG | 876.54 ms | 916.01 ms |
| 10,000-variable sparse LP, SDK | 1.017 s | 1.033 s |

Raw benchmark data and actual captures: [qualification run 47518392089](https://github.com/SaridakisStamatisChristos/AetherOptimization/actions/runs/47518392089). The checked implementation was `bdd577bf`; the benchmark records the PR integration checkout SHA `efdf9493`.

## Qualification and reproducibility

| Verified candidate gate | Observed result |
|---|---|
| Scientific regression suite | 109 passed |
| Ubuntu 24.04 / Python 3.11 and 3.12 | Both passed |
| Windows / Python 3.11 and 3.12 | Both passed |
| Browser gallery, form construction, exports and recovery | Both native Python 3.12 lanes passed |
| Hard-kill sweep recovery | Passed; original completed child retained |
| Native wheelhouse, offline reinstall and license inventory | Four lanes passed |
| Animation | 180 actual 720p PNG frames, 30 fps mapping, 6 seconds; encoder absent |
| Benchmarks | 12 workloads × 5 repetitions, zero correctness failures |

[Scientific CI](https://github.com/SaridakisStamatisChristos/AetherOptimization/actions/runs/47518386596) · [Native CI](https://github.com/SaridakisStamatisChristos/AetherOptimization/actions/runs/47518392089) · [Evidence ledger](evidence/gates.json) · [Qualification record](evidence/native-rc1.md)

**Release scope:** v1.0.0rc1 is a release candidate, not an unrestricted stable-release claim. The actual MP4 encoding path was not exercised in these CI artifacts because FFmpeg/ffprobe were unavailable. Automatic restart persistence is for browser parameter sweeps, not every experiment type or native solver internal iteration state. The original source is MIT licensed; third-party binary redistribution requires separate review.

## Roadmap

| Wave | Campaigns | Scope |
|---|---|---|
| Initial workstation | A–B | Scientific kernel; linear and integer programming |
| Initial workstation | C–D | Nonlinear optimization; controlled experiments |
| Initial workstation | E–F | Visualization, local UI, provenance, verification and distribution |
| Future expansion | G–L | Preserved master specification; not advertised as implemented |

The [complete master implementation handoff](docs/Master-Implementation-Handoff.md) preserves all 60 subcampaigns. The [acceptance ledger](evidence/requirements.json) tracks individual evidence and limitations. Contributions should include numerical regressions, independent references and explicit scope for unsupported claims.

## License

AetherOptimization is released under the **MIT License**, allowing reuse, modification and redistribution of the original project with the required notices. Third-party components retain their own upstream terms. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

<div align="center">

**Aether Ecosystem** · Scientific computing, open tools, local-first execution.

</div>
