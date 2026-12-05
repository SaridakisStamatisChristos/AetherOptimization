# A–F implementation checkpoint

The rc1 implementation `bdd577b` passed all five scoped/native jobs, including 109 tests and browser sweep recovery/export. See [native evidence](../evidence/native-rc1.md) for the exact artifact review. The rows below retain individual acceptance-review notes; the candidate is not represented as a stable release. G–L remain specification-only.

## Current requirement evidence map

| ID | Implemented evidence | Remaining acceptance |
|---|---|---|
| A1 | Installed distribution, isolated working directory, optional UI separation | Requalify exact wheel on four ABI lanes. |
| A2 | CSR pointer, preallocation caps, strict finite values, 100 generated permutations | Native schema equality and full lane replay. |
| A3 | Seeded derivative references, AST limits and domain failures | Exact integrated replay. |
| A4 | Independent original-model check, tolerance adversaries and immutable report | Exact integrated replay. |
| A5 | Hash consistency, failed-run retention, archive traversal, import revalidation | Isolated paths and archive browser round trip; future migration only when schema changes. |
| B1 | F01–F04, sparse/dense parity, independent polygon oracle and missing marginals | Exact integrated replay. |
| B2 | Dual sign/offset, absent marginals, changed active-set checks | Exact integrated replay. |
| B3 | F05/F06, mixed domains and contradictory provider statuses | Exact integrated replay. |
| B4 | Relaxation provenance, discrete enumeration cap and clipped/equality geometry | Exact integrated replay. |
| B5 | CSV round trip, preview, unit-bearing metadata, parameter independence | Native browser CSV round trip. |
| C1 | Scalar endpoint, Rosenbrock, saddle/domain and evaluation budgets | Exact integrated replay. |
| C2 | Projected stationarity, fixed-coordinate scale and chain-rule checks | Exact integrated replay. |
| C3 | Nonlinear equality, F10 and injected infeasible provider output | Exact integrated replay. |
| C4 | F11/F12, rank deficiency and near-negative curvature | Exact integrated replay. |
| C5 | Analytic/finite-difference audit and injected errors, registry compatibility and options | Exact integrated replay. |
| D1 | Budget caps, deterministic seed allocation, trace retention and sequence gaps | Native worker timeout/cancellation replay. |
| D2 | F13 budget, per-start evidence, minimum population and repeated seed regression | Pinned native replay. |
| D3 | F14, duplicate provenance, mixed senses, bounded budgets and nonconvex reference | Native linked chart and CLI parity. |
| D4 | F15, cumulative budget and interrupted-child resume regression | Durable worker checkpoints and browser recovery implemented; scoped hard-kill and server restart tests passed. Native/browser replay passed; automatic restart recovery is for browser parameter sweeps. |
| D5 | All initial gallery fixture CLI/SDK semantic status comparisons, exchange import, child rendering | Installed smoke on four native lanes. |
| E1 | Real spawned timeout, cancellation, stale cancel, host/origin and resource guards | Native Windows spawn and browser offline proof. |
| E2 | Blank F01, edited capacity, history, infeasible and relaxation flows, CSV preview | Native browser replay and visual review. |
| E3 | Semantic geometry, explicit slices, integer grids, true accepted iterates and candidate status | Native replay and visual review. |
| E4 | Linked charts, reduced motion, actual first/last events and 180-frame export smoke | Direct browser export implemented; verified MP4 or hashed frame ZIP. Both browser lanes and F13 180-frame fallback passed; encoder unavailable. |
| E5 | All fixtures through headless and browser, archive round trip and export | Native captures and visual inspection of new layout. |
| F1 | 109 scoped tests at 682d80b; independent analytic/exhaustive references and generated cases | Review per-invariant acceptance on exact native candidate. |
| F2 | Four prior lanes passed; exact transitive wheel hashes and packaged schemas now committed | Native locked reinstall, schema equality, isolated commands and distribution build. |
| F3 | Prior measured five-repetition workloads; added dense, MIP baseline, RSS, cold import and PNG | Re-measure exact candidate; inspect actual target budgets. |
| F4 | Original source license, observed wheel metadata and notice copies; distribution boundary | Exact artifact audit; no blanket third-party binary redistribution permission. |
| F5 | Prior green candidate superseded by this implementation | Integrated matrix passed; rc1 merge authorized; individual acceptance reconciliation remains conservative. |

See the machine-readable [requirements](../evidence/requirements.json) and [gates](../evidence/gates.json). No inference of release certification from a scoped green check. No third-party binary redistribution clearance is asserted.
