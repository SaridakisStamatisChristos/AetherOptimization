# AetherOptimization — Master Implementation Handoff

**Wave III / 02 of 10 · Specification 1.0 · 3 December 2026**  
Target repository: https://github.com/SaridakisStamatisChristos/AetherOptimization  
Status: engineering specification, not implemented product. Exactly 60 subcampaigns, A1–L5; A–F initial release, G–L advanced release. Reference calculations explicitly labeled executed below are the only computational evidence produced in this specification session. No repository mutation authorized or performed.

## 1. Product charter and release contract

AetherOptimization is a local scientific decision and numerical optimization workstation with a reusable optimization service at its heart. It turns mathematical objectives, bounds, linear and nonlinear constraints, integer restrictions, scenario assumptions and explicit budgets into inspectable solutions, numerical evidence, animated computational experiments and reproducible research artifacts. The primary product is not another solver implementation: it is a typed, auditable modeling and orchestration layer over mature solvers, with a coherent scientific UI and neutral interchange for the rest of the Aether ecosystem. An optimum is a conditional mathematical claim about a specific model, not an endorsement of a real-world action.

Users include university students studying optimization, operations researchers, control engineers, applied mathematicians, scientists fitting model parameters and developers of other Aether engines. A second target is a researcher without programming experience who can create a small production-allocation, design, or fitting experiment through a form and see precisely why a candidate is feasible, infeasible or not certified. An expert can use the same validated core from a headless Python process. The software is not an expert system that chooses a user's priorities or automatically supplies missing constraints.

### 1.1 Release tiers and hard constraints

A–F produce a usable native Windows/Ubuntu CPU-first package. Initial methods: finite linear and mixed-integer linear models (including sparse matrices), bounded scalar search, smooth unconstrained and box-constrained minimization, small nonlinear constrained problems, positive semidefinite quadratic objectives with affine constraints using a bounded verified adapter, deterministic multistart and seeded differential evolution on finite boxes, weighted scalarization and epsilon-constraint exploration of supported linear bi-objective models. Include repeatable parameter sweeps, comparison of methods, objective/constraint inspectors, numerical status and evidence, editable examples, local UI, CLI, SDK, portable projects and figure/data/video export. A constrained QP that lacks a valid multiplier witness must not receive the strongest optimality label just because its Hessian is PSD.

G–L extend convex conic modeling, integer and scheduling systems, stochastic and robust optimization, evolutionary multi-objective methods, derivative/large simulator integration, and ecosystem-scale qualification. These are real future implementation contracts, not inert initial UI menu entries. Features are registered only when implemented, dependencies present and contracts verified. The two-day initial sprint is an ambitious planning assumption, not a duration promise, and never an excuse to omit a hard gate. A–F deliberately avoid mandatory conic toolchains, proprietary solvers and custom branching engines. Advanced research capabilities may take substantially longer.

No paid APIs, cloud login, telemetry, mandatory GPU, Blender, Docker, Redis, distributed coordinator, mandatory Node toolchain, proprietary solvers, or live internet at runtime. Initial dependency installation may require internet; documented offline wheelhouse installation must work. Native process startup on both OSes is required, not WSL-only. FFmpeg is optional; when absent the real numbered PNG frames remain available. No agent can silently change a constraint, sense, scaling, tolerance, time budget or model assumption to manufacture success. No synthetic benchmarks or hidden retries; preserve unsuccessful runs and their budgets.

### 1.2 End-to-end workflows

1. **Production planning:** enter units, continuous and integer variables, costs/profits and capacity constraints; inspect matrix and original units; solve LP relaxation and MILP as distinct runs; compare incumbent, bound, gap and actual resource use. If no feasible solution exists, show the model and status, not a zero-valued allocation.
2. **Optimization classroom:** open a quadratic or Rosenbrock example, adjust starting point, compare BFGS and a bounded method where applicable, display objective contours and actual accepted iterates. Display objective evaluations separately from solver iterations. Change parameters, save a new immutable problem revision and animate the observed path.
3. **Engineering design:** choose a smooth objective and nonlinear inequality, specify finite safe domains and scaling; use SLSQP, inspect primal feasibility, stationarity diagnostics when available, active constraints and local/nonconvex limitations. Compare different starts without claiming global convergence.
4. **Global exploration:** choose a bounded multimodal objective and evaluation budget, run seeded differential evolution, display sampled populations if genuinely collected, compare with multistart and show best observed feasible candidate. A known benchmark optimum may be a reference, never a hidden optimization input.
5. **Trade-off exploration:** define two conflicting objectives, solve a weighted sum or LP epsilon constraint using explicit weights/scales/thresholds, then inspect nondominated feasible candidates in original units. Reveal unsupported regions and duplicate points. Do not silently combine unlike units.
6. **Experiment and sensitivity:** sweep one or two declared parameters across an ordered grid, preserving individual statuses, seeds and data; examine objective, decision, constraint activity, feasibility and sensitivity; identify discontinuities without interpolation across failed runs. Export a figure, structured data and replay manifest.
7. **Embedded service:** a trusted Python caller supplies an immutable `ProblemSpec` or explicitly registered callback, requests a compatible method, obtains `SolveResult` and evidence without UI or filesystem writes unless requested. AetherStatistics can minimize a loss; a control project can supply an MPC QP; no importing a sibling's private internals.
8. **Publication:** produce accessible SVG and PNG plots and a real MP4 trajectory animation or frame sequence, with underlying scientific tables and configuration hashes. AetherScholar receives an evidence packet that distinguishes observations, model assumptions, optimality evidence and source citations. Replay on a different dependency lock is a new run, not rewritten history.

### 1.3 Non-goals

No clone of MATLAB Optimization Toolbox, Gurobi, AMPL, JuMP, Pyomo, spreadsheets or CAD. No automatic modeling from unrestricted prose or untrusted executable expressions. No general nonlinear global certification, general MINLP, integer programming with arbitrarily huge exact coefficients, physical simulation, universal automatic differentiation, symbolic theorem prover or general graph engine. No promises to beat mature native solvers. No clinical, investment or operational decisions validated merely by a model result. No production-critical real-time controller certification. No general-purpose arbitrary process execution from project files. Optimization should never silently convert a safety constraint into a soft penalty. A user can explicitly model a penalty, but original constraint violations remain visible.

## 2. Research, selective reuse and ecosystem boundaries

### 2.1 Observed versus proposed integration

Read-only GitHub connector inspection on 2026-12-03 retrieved AetherMathStudio [README](https://github.com/SaridakisStamatisChristos/AetherMathStudio/blob/main/README.md), blob `94fe02105a8894d8d263d6b2aa25d944de7a403c`: local Python browser studio with editable mathematical JSON scenes, numerical/symbolic functions, plots and video; its prior handoff and README already include bounded scalar optimization as an educational scene. Do not replicate the entire scene compiler or renderer as a common dependency. AetherOptimization owns typed mathematical programming, numerical optimization runs, optimality evidence and benchmarking. It can supply actual trajectories and landscapes to the mathematics studio. AetherScholar [README](https://github.com/SaridakisStamatisChristos/Aetherscholar-/blob/main/README.md), blob `cc6fcabb87811499c070bb6acc12594899ddab4d`: local SQLite research, source identities, screening, evidence dossiers and JSON export. Do not duplicate its literature store or infer source validity from numerical validation.

The connector returned 404 for README paths of AetherOptimization, AetherGrid, AetherStatistics, AetherControl and CIVITAS at proposed owner/name coordinates. This is an access/path observation, not proof of repository nonexistence. AetherStatistics handoff is available locally and explicitly reserves a general optimizer to this project; its native interface is not observed. All native adapters to unavailable projects are provisional, tested first against neutral fixtures and verified against actual pinned neighboring interfaces in later implementation sessions. AetherOptimization target branch/head and existing licenses remain unknown. No neighboring repository changes were requested.

### 2.2 Candidate libraries and alternatives

| Provider | Selection and rationale |
|---|---|
| NumPy/SciPy | Required CPU arrays, sparse matrices, finite differences where appropriate, `linprog`, `milp`, `minimize`, `minimize_scalar`, `differential_evolution`; reliable numerical providers with minimal integration burden. Use supported public APIs only. |
| HiGHS (bundled via SciPy) | Initial LP/MILP backend; direct highspy optional in G/H for richer callbacks, basis, rays and diagnostics only after feature/version tests. These are not independent oracle families. |
| CVXPY + OSQP/Clarabel | G: DCP checking, affine/convex quadratic and selected conic models. Explicit solver choice and residual checks; DCP rejection is not proof of nonconvexity. |
| OR-Tools CP-SAT | H: discrete scheduling, logical constraints, exact integer coefficients within bounded int64 arithmetic; no float rounding by default. Not a generic continuous LP solver. |
| Pyomo, JuMP | Mature algebraic modeling comparison; optional export/import of a bounded subset only; no mandatory Julia or modeling-language dependency. |
| SCIP/PySCIPOpt | Candidate optional advanced MIP interoperability and differential solver; check actual package and bundled licenses. No mandatory dependency, no MINLP claims. |
| pymoo | J: NSGA-II and evolutionary operators; use a constrained real-valued subset and independent dominance/hypervolume checks. Do not clone the full platform. |
| SymPy | Optional educational differentiation/oracle for bounded trusted expressions; never `sympify` arbitrary untrusted strings. Core safe evaluator is explicit. |
| JAX / PyTorch | K: optional trusted-callback AD and batch evaluation candidate; CPU first, no mandatory compilation/GPU, no universal compatibility. Prefer simple verified derivative interface initially. |
| scikit-learn / BoTorch | K: bounded surrogate search candidates; select CPU Gaussian process via scikit-learn first. BoTorch is not required for initial or advanced baseline. |
| Matplotlib | Required headless Agg/SVG scientific figures; single rendering semantics for UI/export. Local JS SVG/canvas for interactive navigation/selection; all numeric results come from core. |
| Gurobi, CPLEX, AMPL, MATLAB | Mature proprietary ecosystem comparisons; not needed to install, no copying protected UI/art or distribution of proprietary solver binaries. |
| NEOS | Remote solver service; excluded from offline core and automatic model submission. |

Source anchors reviewed: [SciPy optimization guide](https://docs.scipy.org/doc/scipy/tutorial/optimize.html), [linprog](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html), [HiGHS method](https://docs.scipy.org/doc/scipy/reference/optimize.linprog-highs.html), [milp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html), [CVXPY solver features](https://www.cvxpy.org/tutorial/solvers/), [OR-Tools MathOpt](https://developers.google.com/optimization/math_opt), [pymoo NSGA-II](https://pymoo.org/algorithms/moo/nsga2.html), [pymoo constraints](https://pymoo.org/constraints/index.html), [SCIP](https://www.scipopt.org/). Additional implementation references: [HiGHS](https://highs.dev/), [OSQP](https://osqp.org/docs/), [Clarabel](https://clarabel.org/), [OR-Tools CP-SAT](https://developers.google.com/optimization/cp/cp_solver), [Boyd and Vandenberghe, Convex Optimization](https://web.stanford.edu/~boyd/cvxbook/), [Nocedal and Wright, Numerical Optimization](https://doi.org/10.1007/978-0-387-40065-5), [MIPLIB](https://miplib.zib.de/), [CUTEst](https://github.com/ralna/CUTEst), [COCO](https://numbbo.github.io/coco/). Links identify design references, not verified compatibility or redistribution rights of future lockfiles. Verify version-specific APIs and license obligations before adoption.

### 2.3 Ownership and interoperable services

| Consumer | Owns | Optimization boundary |
|---|---|---|
| AetherMathStudio | General mathematical scenes and teaching | Neutral curve/trajectory arrays, 2D feasible-set slices, objective surface samples and timeline events; not a new general scene renderer. |
| AetherGrid | Intended table/spreadsheet editing | Import coefficient tables with stable IDs, units, explicit senses and missing-value rejection; export decisions, slacks and run summaries. Do not interpret arbitrary spreadsheet formulas. |
| AetherStatistics | Inference, regression, likelihood and uncertainty | Request bounded minimization of a trusted loss; return method, solution, diagnostics and derivatives if available; Statistics owns likelihood semantics and inferential validity. |
| AetherControl | Physical/control system models | QP model for a fixed discrete horizon; solution plus residuals, elapsed budget and status; controller owns safety, time deadline and fallback. |
| AetherPhysics/Fluid/Thermo/Optics/Electromagnetics/Materials | Domain model and physical validation | Trusted in-process objective/evaluation adapter or parameter sweep; units, simulator version, domain errors and fidelity explicit. Do not optimize invalid states as if physical results. |
| AetherGraph/Geometry | Native graph/spatial algorithms | Optional optimization formulations for discrete allocation or geometric constraints; specialized shortest-path/hull algorithms stay in domain engine. |
| AetherEconomics / CIVITAS | Economic models and agent simulations | Constrained allocation and scenario optimization; caller owns economic assumptions, equilibrium and agent dynamics. |
| AetherNumerics | Future shared numerical primitives | Optional stable derivative and sparse linear-algebra interfaces after contracts proven; do not make A–F depend on future implementation. |
| AetherScholar | Literature and evidence identity | Publish result/evidence links and declared uncertainty with hashes; never promote model output to empirical observation automatically. |

Neutral exchange `aether.optimization.exchange/v1`: JSON metadata, CSV and optional NPZ arrays, relative paths and sha256, source engine/version, units, column IDs, row IDs, provenance, method/options, result and claim scope. Input model exported separately from result; foreign annotations retained under namespaced metadata and never interpreted as executable logic. Reject unsupported major versions. A–F must implement standalone exchange round-trip; native sibling parity is a separate L gate. Optional consumers receive a Python service import with no web server startup, no global RNG changes and no mutation of passed arrays. A caller-owned callback is trusted local code only and cannot be serialized as executable content; project stores provider ID/version/config plus a replay-availability flag. If provider is absent, imported historical outputs remain viewable but replay is disabled with an explicit reason.

## 3. Mathematical and scientific contracts

### 3.1 Canonical model and domain

Let x∈R^n, a subset with integer or binary coordinates. A model minimizes normalized objectives f_j(x;p) (maximization is sign-flipped internally and mapped back), with bounds l≤x≤u, row inequalities L≤Ax≤U, equalities h(x)=0 and nonlinear inequalities g(x)≤0. For scalar objective preserve user expression sense and constant c0; no omission of constant in reported values or relative gap denominators. Each variable has stable ID, display name, unit, domain, optional initial value, scale (positive finite) and optional explicit finite bounds. JSON `null` bound means absent on that side only; no NaN/Inf JSON tokens. Zero-width bounds are legal for continuous/integer variables when consistent; binary domains intersect bounds with {0,1}; if intersection empty report proven-by-precheck contradiction. Integer coefficient restrictions are provider-specific; general LP/MILP is double precision not exact rational programming. Reject non-finite intermediate arithmetic, overflow, unknown symbol, incompatible dimension, impossible type, ragged matrix and empty problem unless explicit constant-only model supported (A–F reject n=0).

Use a strict safe AST of numeric literals, variable/parameter references, unary ±, +,-,*,/, integer or finite bounded real powers with domain validation, selected sin/cos/exp/log/sqrt and abs only where permitted; no imports, attributes, indexing into host objects, comprehensions, lambdas, evaluation of arbitrary Python, filesystem/network or arbitrary function names. Compile to explicit evaluation functions. Domain errors at trial points are recorded; methods needing differentiability reject abs kink in their declared smooth domain rather than silently differentiating. Limit 256 nodes and depth 32, numeric literal magnitude 1e100 and exponent magnitude 16 as initial policy, distinguish scientific domain from resource limit. Cap wall/evaluation budget, sample count and matrices; validation before allocation. `log(x)` x>0, sqrt x≥0 but derivative undefined at 0, real powers require mathematically real result; zero division is domain error. Permit no silently complex result. Differentiable registered built-ins can supply analytic derivative; expressions default to explicit finite differences unless derivative implementation tested. Initial objective model variants `linear`, `quadratic` (0.5 x^T Q x+c^T x+c0), `expression`, `registered` (trusted SDK only). Linear constraints store CSR or dense data with shape; nonlinear expressions as named rows with chosen direction normalized to g≤0/h=0. Matrix column order is model variable order, row IDs remain stable through transformations. No automatic penalty relaxation.

### 3.2 Feasibility and numerical tolerances

Evaluate original model at unrounded returned x. For scalar row value r and finite limit b define tolerance `a + rtol*max(1,abs(b),abs(r))` in row units, with user-specified scale when units make 1 inappropriate; implement scaled residual `violation/max(scale,abs(b),abs(r))` and report both raw and normalized. Default `a=1e-8*scale`, `rtol=1e-7`; accept only if every bound/row violation ≤ threshold. Scale must be positive finite; user can tighten but never silently loosen after seeing output. Integer distance ≤ `int_tol=1e-6` absolute (no relative integer tolerance; reject tolerance ≥0.5). For numerical integer candidates optionally construct a separate rounded candidate, re-evaluate every original constraint and objective; never display rounded solution as accepted without full evaluation. CP-SAT uses exact integer arithmetic for verifier rows. Equality checks `abs(h)`; inequality checks `max(0,g)`; infinite sides absent. Residual aggregation includes max and per-row violation and tolerance; no average that hides one violated constraint. Domain errors make candidate invalid, not feasible. Report nonfinite objective as invalid even if constraints hold.

Scale x = d⊙z with positive d; transform derivatives by chain rule, bounds by d, linear A'=A diag(d). Objective scaling positive only, map duals and gaps back or label unavailable. Row scaling positive only and preserve constraint sign. Fixed variables removed only with bijective reconstruction and original validation. When LP has huge coefficients, warnings based on ranges and ill-conditioning; no broad claim about feasible perturbations. Avoid overflow in row residual calculation; reject unverifiable candidate if arithmetic cannot safely evaluate. Use robust summation for small oracle fixtures; for sparse matrices preserve memory, not dense conversion. Scaling cannot change scientific tolerances silently.

### 3.3 Status is a product of facts, not a single solver flag

`termination`: completed, iteration_limit, evaluation_limit, time_limit, cancelled, infeasible_reported, unbounded_reported, infeasible_or_unbounded, numerical_error, invalid_model, unsupported, backend_unavailable, backend_error. `candidate_state`: absent, feasible, infeasible, invalid, not_checked. `claim`: none, feasible_only, best_observed, local_stationary, solver_reported_optimum, gap_bounded, numerically_certified_global (convex certificate checked under documented tolerance), exact_certified (only exact discrete or rational certificate with complete conditions). `evidence`: kind, verifier version, tolerances, residuals, bound source, assumptions, raw provider status and message. A claimed certificate is scoped to the encoded model; not a formal real arithmetic proof unless exact proof actually checked. Do not label solver success as local optimum without second-order conditions; stationarity is necessary, not sufficient for local minimum. A callback may report last evaluated point, which need not be an iterate or incumbent. Trace types distinct. A feasible candidate can coexist with limit termination. An unbounded or infeasible solver report is not necessarily a validated ray/Farkas certificate. Unknown provider status maps to backend_error with raw data, never success.

For minimization, valid lower bound b≤p*≤ incumbent f; for maximization valid upper bound mapped correctly. Compute absolute gap `max(0,f-b)` only after verifying order up to explicit tolerance; if inconsistent beyond tolerance, mark bound invalid; relative gap `abs_gap/max(1,abs(f),abs(b))` (with objective unit scale in denominator). This product-defined gap differs from provider-specific relative gap; display both with labels. If offset/sign changes, recompute in original model and explain denominator dependence. A lower bound from an LP relaxation is valid only for same objective and relaxed feasible superset; provenance includes parent model/hash and transformations. No bound from a stochastic heuristic unless independent rigorous relaxation. For a solver-reported MIP bound, label source, check order, no independent bound-certification claim by default. A time limit is not a failure of feasibility if incumbent passes validation; no incumbent means no objective to display.

### 3.4 LP/MILP and dual evidence

LP canonical form `min c^T x+c0`, `A_ub x≤b_ub`, `A_eq x=b_eq`, `l≤x≤u`. Use `linprog(method='highs')`, supply explicit bounds (SciPy default nonnegative is not user default). Rows with both finite sides expand to two inequalities except equality where exact same finite limits; retain map to original. LP primal feasible with dual feasible multipliers and sufficiently small duality gap supports numerical global certificate. For g=Ax−b≤0, λ≥0, equality ν unrestricted, lower bound l−x≤0 with μ_l≥0, upper bound x−u≤0 with μ_u≥0: stationarity `c+A_ub^T λ+A_eq^T ν−μ_l+μ_u=0`; complementarity λ_i(Ax−b)_i=0, μ_l,i(l−x)_i=0, μ_u,i(x−u)_i=0. Absent bound multiplier zero. Dual objective `c0−b_ub^T λ−b_eq^T ν+l^T μ_l−u^T μ_u` with absent terms omitted. SciPy marginals are derivatives w.r.t. RHS, not necessarily canonical multipliers: for minimization λ=−ineqlin.marginals, ν=−eqlin.marginals, μ_l=lower.marginals, μ_u=−upper.marginals. Verify against original units and objective direction. Reject certificate if nonfinite, signs, residual or gap fail; still show feasible point. Dual values apply to local RHS sensitivity on unchanged active regime; not a guaranteed global sensitivity statement, nor valid for MIP as a whole. Multiple primal optima may have different x; compare objective/residual, not arbitrary vector identity.

Farkas infeasibility for inequality/equality/bound rows can be independently checked when a ray is available: represent all constraints as Bx≤d with free x (split equality); y≥0, B^T y=0 and d^T y<0 proves contradiction in exact math; numerical tolerance alone yields numerical evidence not exact proof. Unbounded ray d requires feasible base x0, homogeneous constraints respected, correct bound directions and c^T d<0 for minimization. A zero direction or ray without feasible base is not unboundedness proof. Core SciPy adapter may lack rays; explicitly label solver-reported. Direct HiGHS future adapter can expose rays if version verified. MILP use `scipy.optimize.milp(c, integrality, bounds, LinearConstraint)` with types continuous and integer only; binary encoded integer bounds 0/1. Do not use integrality codes for semi-continuous unless explicitly extended. LP relaxation separate model. Check integrality and actual objective, incumbent and solver best bound; node counts and solver gap optional null if unavailable. Integer combinations grow exponentially in worst case; no promise of polynomial MILP. Bounded exhaustive enumeration independent oracle for ≤20 binary variables or small product ≤100k combinations, not production solver.

### 3.5 Smooth scalar, nonlinear and quadratic methods

Scalar `minimize_scalar(method='bounded')` on finite [l,u], check both endpoints and candidate, budget includes endpoint calls. General non-unimodal function returns best observed; a certified convex/unimodal assumption needs a stated basis. For smooth unconstrained BFGS or bounded L-BFGS-B, record actual objective calls and jac calls separately; BFGS no bounds, reject mismatched method. Use SLSQP for bounded small nonlinear constraints; convert g≤0 to SciPy's old-style inequality `−g≥0` if necessary (or use public constraint objects). Equality retains sign. Domain failure policy: safe initial point required, trial failures terminate or backtrack only according to documented backend behavior, never a fake huge objective if it changes the mathematical problem. Finite differences: central step `h=eps^(1/3)*max(scale_i,abs(x_i))` for smooth interior, one-sided when domain/box requires; no crossing bounds without deliberate permission; if step rounds to zero or domain invalid, derivative unavailable with reason. Compare gradient with analytic or directional differences over several step sizes; error tolerance target `1e-5*(1+|reference|)` on well-scaled fixtures, not universal in ill-conditioning. For unconstrained stationarity norm ∥∇f∥∞; for box constraints use projected gradient `x−clip(x−∇f,l,u)` in scaled coordinates or explicit complementarity. A gradient at boundary need not vanish. Report norm and scale convention. For equality/inequality constrained nonlinear, KKT uses Lagrangian f+λ^Tg+ν^Th plus bound terms; check feasibility, λ≥0, stationarity, complementarity; lack of constraint qualification means KKT may not be necessary. If solver does not expose multipliers (version-specific), claim feasible only or solver-reported convergence, not invented multipliers. Curvature or second-order sufficiency is not inferred from stationarity. Rosenbrock known minimizer (1,1), value 0; a solver hitting an arbitrary local stationary point does not prove global optimum.

For QP use symmetric Q with `0.5*x.T@Q@x`, not x^TQx; reject asymmetry beyond tolerance, symmetrize tiny roundoff only with recorded transformation. PSD check for dense n≤256 with `eigvalsh`; tolerance scale relative to norm, near-zero negative eigenvalues ambiguous (no unconditional convex certificate); exact known diagonal or factorization Q=R^TR gives constructive PSD basis. Nonconvex QP route general NLP with explicit nonconvex flag or reject in convex adapter. For core small affine-constrained QP use SLSQP with analytic gradient Qx+c, check feasible candidate and optional multiplier witness (recover with active set using bounded least squares with sign constraints, then verify independent original KKT). Convex KKT sufficient under valid conditions even if objective not strictly convex; for numerical global label require PSD evidence, feasibility, stationarity, complementarity, duality evidence where computable. For exact stationary point of convex differentiable objective on convex set, global optimality follows from first-order inequality. Numerical residuals do not imply small objective error without conditioning/strong convexity/bounded domain; for finite feasible box one may use a valid first-order lower bound `f(x)+min_{y in box} grad f(x)^T(y−x)` (requires x valid, convex, bound finite and outward error accounted for); label numerical bound, no formal floating proof. For unconstrained strongly convex quadratic with eigenvalue lower bound m>0, gap ≤ ∥grad∥²/(2m); only use verified m. No pretending small residual implies small error on flat or ill-scaled objective.

### 3.6 Heuristic, stochastic and multi-objective methods

Differential evolution uses SciPy finite box API with `rng` or legacy `seed` chosen by pinned version, PCG64 seed metadata, deterministic single-worker baseline, `polish=False` default for budget accounting; optional polish explicit, counted and separately traced. Budget counts actual calls including initial population, retries, endpoint checks, numerical gradients and polish, not iterations*population estimates; wrapper hard caps calls, may terminate provider cooperatively or at process boundary; no hidden extra evaluations. For multistart derive independent child streams by stable run/start IDs, preserve all attempts including failures. Compare methods using shared starting points where meaningful or independent predeclared seed lists, equal total objective evaluation budgets including derivative work, and CPU time separately. Objective noise must not be silently resampled to select lucky winner. In I, sample average approximation freezes training scenarios by ID; held-out evaluation uses independent seeds, report confidence intervals and distribution, not global real-world optimality.

For minimization objectives f∈R^m, a dominates b iff all f_i(a)≤f_i(b) and at least one strict inequality. Feasible only; exact float comparisons on stored values are core dominance semantics, optional epsilon display grouping must not redefine mathematical dominance. Pareto front approximation is nondominated relative to evaluated set, not certified global Pareto set. Weighted sum `Σw_i(f_i−offset_i)/scale_i` with w≥0 sum=1, positive scales and explicit unit normalization; zero weights allowed, ties may be weakly efficient only, filter candidate set. Weighted sums miss unsupported points of nonconvex objective image; epsilon constraint can uncover them but grid not exhaustive. For LP epsilon solve f1 with f2≤ε, optionally lexicographic tie-break with explicit tolerance; report actual thresholds and objective values. Hypervolume only for valid dominated reference (worse than all points admitted to the metric; out-of-reference points in a predeclared benchmark contribute no area and their count is reported without changing the original archive) and minimization transformation recorded; 2D exact rectangle union, higher dimension optional with algorithm disclosure and uncertainty. Never compare hypervolume across differing references/scales. For constrained evolutionary search feasibility dominance: feasible dominates infeasible; infeasible ranking by declared normalized violation only for search, never reported as Pareto-feasible. Multiobjective result arrays include all candidates or bounded retained archive, rejection counts and actual feasibility. Do not claim global Pareto coverage from NSGA-II.

### 3.7 Advanced mathematical contracts

**Conic:** DCP graph whitelist (affine, sum_squares, norm2, nonnegative weighted sum, supported cone constraints). Preserve canonical-to-original mapping and original-domain residuals. SOC `||Ax+b||₂≤c^Tx+d` requires RHS nonnegative as implied; verify residual in original scale. OSQP convex QP uses PSD and affine rows; status inaccurate remains qualified, residual check independent. Clarabel conic dual and gap only if correctly mapped; don't compare internal scaled residuals as if original.

**Discrete scheduling:** bounded int64 exact integer domains, checked coefficients and sums with Python integer arithmetic before native calls; rational time conversion only exact declared scale with overflow check. Job intervals half-open [start,end), duration≥0; no overlap if end≤next start, precedence and makespan checked independently. Zero durations explicitly defined (do not create occupancy). Knapsack capacity and assignment exact; objective gaps use integer or float according to backend, do not claim exact proof from numerical MIP bound. CP-SAT status `OPTIMAL` is solver-reported unless independent proof/enumeration for bounded instances. No arbitrary big-M; derive finite bound or reject.

**Stochastic:** finite scenarios s with probabilities p_s≥0 and sum≈1 (validate or require explicit normalization); shared here-and-now decisions vs scenario-specific recourse distinctly typed. Expected cost `Σp_s L_s`; empirical CVaR at α∈(0,1) via `min_t[t+Σp_s max(L_s−t,0)/(1−α)]`, correct for atoms and weighted scenarios; finite sample estimate not population bound. Robust finite scenario min-max epigraph t≥L_s, exact for enumerated scenarios only. Chance constraints empirical violation count and confidence method, no guarantee over unobserved scenarios. Recourse LP deterministic equivalent with nonanticipativity; infeasible scenario cannot be dropped. Scenario generation metadata, training/validation disjoint by ID; sensitivity to distribution assumptions visible.

**Simulator/surrogate:** trusted provider returns objective vector, constraints, units, optional derivatives, fidelity and status; invalid evaluation remains invalid. Cache only deterministic inputs with canonical bytes, provider/version/fidelity/config/seed key; noise replicate ID part of key. Never reuse stale evaluations after model revision. Gaussian process acquisition expected improvement under declared Gaussian predictive approximation, use stable zero-variance branch; validation held-out error, uncertainty not calibrated automatically. No mandatory GPU; optional batch accelerator must match CPU evaluator within tolerance and count all calls, GPU speed claim needs actual measured end-to-end data.

## 4. Architecture and operational model

Choose Python 3.11/3.12 on x86-64 Windows and Ubuntu initially; NumPy, SciPy, Matplotlib, FastAPI + uvicorn, pydantic/typed validation and optional pandas only if useful (stdlib CSV adequate for core). Browser static HTML/CSS/ES modules served locally; no CDN. Use pytest, Hypothesis, Ruff, type-check critical interfaces, Playwright optional dev CI browser tests. Native packages through wheelhouse; no optional solver import at top level. Avoid a task queue service: bounded local subprocess jobs, atomic files, in-process SDK. Initial default one compute worker and one render worker, cap configurable 1–4 based on CPU/memory, BLAS threads explicitly limited in worker env before NumPy import. SDK does not globally mutate caller environment; reports effective backend threads. Choose loopback port 8767 (fallback user-selected free port, no silent network binding); report actual URL. MathStudio/Scholar default 8765, not reused by default. Local origin/Host validation, CSRF/session nonce on mutating requests, no wildcard CORS, no remote access or arbitrary file access. User explicitly selects import via browser upload or CLI path; project-relative paths confined after realpath and symlink checks. Native SDK caller has its own process trust boundary.

```mermaid
flowchart TD
  UI[Local browser workbench] --> API[Loopback REST + events]
  CLI[CLI] --> S[Typed optimization service]
  SDK[Python SDK] --> S
  API --> S
  S --> M[Model validation and canonicalization]
  M --> R[Capability registry and method routing]
  R --> W[Bounded local worker]
  W --> P[SciPy / HiGHS and optional providers]
  P --> V[Original model feasibility and evidence verifier]
  V --> T[Immutable result + trace store]
  T --> X[Render and interchange]
  X --> UI
```

The canonical model, result and verifier must be independent of backend-specific classes and plotting. `solvers` adapter is the only layer allowed to import optional provider internals; public API only. `verify` re-evaluates original model through an independently implemented linear/quadratic evaluator where practical, and a separately tested expression evaluator when common dependency unavoidable. Shared model parser is a common-cause root, not independent evidence. SDK `solve` synchronous returns result, optional callback receives read-only events. UI asynchronous `submit` starts a worker; spawn-safe on Windows, avoid fork-based inherited state, reconstruct from serialized spec. Cancel request sets token and waits short grace; if native call uninterruptible, terminate worker, preserve only flushed trace and last validated candidate, status cancelled/limit and no fake incumbent. Worker writes staging results; controller validates schema/hash before atomic publish. Jobs have lifecycle queued→running→finished/cancelled/failed; terminal result separately holds scientific termination. Cancellation race defined by committed terminal event: after commit cancel returns already-terminal, never overwrites. Server shutdown reaps children, marks interrupted jobs, no auto replay without user action. Time budget monotonic worker clock, include setup and derivative count policy; timeout hard boundary may overshoot grace, report actual time and termination. Memory checks before model allocation, default 256 MB model payload, 100k variables sparse only within nonzero limit 2M, nonlinear core n≤256, display grid ≤250k points, trace ≤100k rows and capped bytes. Limits configurable through documented CLI preferences within safe absolute cap. Resource limit errors are not infeasibility. No arbitrary Python in project files, no shell invocation for FFmpeg (argument array, no user flags), no zip extraction without path/size/entry checks.

### 4.1 Proposed repository layout

```text
AetherOptimization/
  AGENTS.md CLAUDE.md README.md LICENSE THIRD_PARTY_NOTICES.md
  pyproject.toml requirements.lock requirements-dev.lock
  locks/                       # platform/extra-specific hashes and wheelhouse manifest
  install.sh install.ps1 aetheropt.sh aetheropt.ps1
  src/aetheroptimization/
    __init__.py __main__.py cli.py sdk.py errors.py
    core/                      # spec, validation, canonical, expression, scales, units
    models/                    # linear, quadratic, expression, registered, scenarios
    solvers/                   # registry, scipy_lp, scipy_mip, scipy_smooth, scipy_de
    verify/                    # primal, integrality, dual, ray, gap, dominance
    experiments/               # sweep, compare, multistart, rng, budget, trace
    jobs/                      # process manager, cancellation, event log
    project/                   # schema, hashes, store, migration, exchange
    render/                    # plot specs, figures, frames, video
    web/                       # routes, loopback security, static packaged assets
    examples/                  # editable JSON and small generated CSV files
    optional/                  # G–L backend modules when implemented, no A–F stubs
  schemas/                     # model, result, project, exchange, trace, plot JSON schemas
  tests/{unit,reference,property,adversarial,integration,e2e,portability}/
  tests/fixtures/              # analytic witnesses, integer enumeration, expected failures
  benchmarks/{cases,runner,protocol.md}/
  docs/{architecture,contracts,methods,api,interop,install,verification,expansions}.md
  evidence/                    # ledger and reproducible run manifests, no giant logs in git
  .github/workflows/{ci,release-qualification}.yml
```

`core` must not depend on UI, job management or providers; `models` references core; `solvers` references models and provider registry; `verify` references models and result evidence types, not provider status logic; `experiments` invokes SDK service/adapter runner without recursively importing public CLI; `render` reads result snapshots only; `project` stores no executable callbacks; `web` uses service and project. A dependency cycle is an architecture defect. Core imports should succeed without optional extras. Use stable public package namespace `aetheroptimization`. No sibling project required in pyproject. Build file batches by campaigns: A contract and schemas, B/C solver paths and tests, D experiments, E UI/render, F installers and qualification, then G–L optional modules with migration tests. Every batch carries requirement/evidence IDs and no unimplemented method advertised.

## 5. Data and API specification

### 5.1 Portable project model

Example model `production-lp`:

```json
{
  "schema_version":"1.0", "id":"production-lp", "revision":1,
  "title":"Two-product allocation", "parameters":{},
  "variables":[
    {"id":"x","name":"Product X","kind":"continuous","lower":0,"upper":null,"scale":1,"unit":"item"},
    {"id":"y","name":"Product Y","kind":"continuous","lower":0,"upper":null,"scale":1,"unit":"item"}
  ],
  "objectives":[{"id":"profit","sense":"max","kind":"linear","coefficients":[3,2],"constant":0,"unit":"credit"}],
  "linear_rows":[
    {"id":"capacity","coefficients":[1,1],"lower":null,"upper":4,"scale":1,"unit":"item"},
    {"id":"x_limit","coefficients":[1,0],"lower":null,"upper":2,"scale":1,"unit":"item"},
    {"id":"y_limit","coefficients":[0,1],"lower":null,"upper":3,"scale":1,"unit":"item"}
  ],
  "nonlinear_rows":[], "metadata":{"origin":"synthetic-example"}
}
```

Expected optimal x=(2,2), profit 10. JSON schema strict `additionalProperties:false` except namespaced metadata, one objective min/max in scalar mode, m≥2 in Pareto mode; no implicit defaults for sense/domain/bounds. Stable IDs regex `[A-Za-z][A-Za-z0-9_.-]{0,63}`; no collisions across same namespace; expression references unambiguously distinguish variable and parameter namespace. Numeric coefficients finite, sparse CSR data/index/indptr validated shape, sorted/coalesced by deterministic documented policy; duplicate entries summed with overflow checks or rejected consistently (initial reject duplicate coordinates). `revision` monotone within project, new content immutable; canonical hash uses sorted keys, compact UTF-8, strict finite numbers, normalized -0 to 0 for semantic hash; do not claim RFC 8785 unless implementation verified. Preserve original bytes separately. Hash includes method-relevant data, not generated timestamp. File paths relative to project, no `..`, absolute, drive-qualified, symlinks or case-collision names. Store content addressed immutable `models/<sha>.json`, `runs/<run_id>/result.json`, `trace.csv`, `environment.json`, `manifest.json`; `project.json` index atomic replace, revision history append only. Save as new directory by default; optional archive zip bounded extraction and verification. Retain failed runs and diagnostics. Major unknown schema rejects; minor additive only if safe and validated; migration writes new snapshot, original unchanged. Recovery scans verified manifests for orphaned committed runs, never treats temp files as authoritative. Data privacy local, no automatic data sharing. File writes atomic with fsync where supported, document crash consistency limits.

### 5.2 Request/result types

`SolveRequest`: model_hash or inline model; method_id (explicit or deterministic `auto` with recorded selection); objective_selection/weights; seed (uint64 or null for deterministic methods; if random generated return actual seed before execution); initial_point optional; tolerances `{abs_factor,relative,integrality,stationarity,gap}` positive finite with documented caps; budget `{max_evaluations,max_iterations,time_seconds,max_trace_rows}` optional but at least finite wall/evaluation for nontrivial jobs; options validated against method-specific schema, no unknown provider kwargs. `auto` chooses LP for all linear continuous, MILP for mixed integer linear, smooth box/unconstrained or constrained by capability, explicitly requested multiobjective mode only. No fallback from unsupported integer nonlinear to continuous relaxation unless caller explicitly requests a separate relaxation model. Method compatibility checked before worker startup.

`SolveResult`: schema version, run ID, model hash, request hash, solver id/version/options, termination, raw status/message, candidate `{x,objective_values,normalized_objective}` or null, candidate_state, claim, feasibility `{max_violation, rows, bounds, integrality, evaluation_errors}`, certificate `{kind,source,verified,dual,ray,residuals,gap,limitations}` or null; bound and provider gap optional; `counts` objective/constraint/jac/hess calls, iterations/nodes if available, unknown null (never zero), runtime monotonic, seed/stream, environment, trace manifest, warnings. Check shape and original objective recomputation before publish. `solver_reported_optimum` may be scoped by backend conditions, not same as numerically_certified_global. For LP/MIP raw backend counts may not expose function evaluations; do not invent, use null and compare native solver time/nodes separately. For local stationarity with general constraints require verified KKT or projected gradient as applicable; nonconvex stationary point may be saddle; don't label as local minimum. `ExperimentResult`: ordered child runs, sweep coordinates, scenario IDs, common settings, aggregate valid count, total budget, failure distribution, comparative plots. `TraceEvent`: seq, monotonic elapsed, kind evaluation/accepted_iterate/incumbent/population_summary/bound/status, optional x/objective/violation/iteration/eval count, provenance backend vs adapter, sampling policy. If decimated retain first,last,best and state transitions with original sequence numbers; no fabricated points. `PlotSpec`: immutable result hashes, kind, axis IDs and transforms, projection/fixed dimensions, style/theme, time mapping, sampling limits, annotations; no evaluation of arbitrary script.

### 5.3 CLI and SDK

All commands use same model validation and solver service, meaningful exit codes: 0 command completed and requested gate satisfied; 2 invalid input; 3 unsupported/unavailable; 4 no feasible result or required claim not met; 5 cancelled/limit without requested gate; 6 I/O/backend fault. For `solve`, default gate feasible candidate; `--require-claim numerical-global` exact named policy, not numeric hierarchy (e.g. local stationary incomparable to global gap). `--allow-no-candidate` for diagnostic experiments only, still records termination. stdout JSON when `--json`, logs stderr. No implicit overwrite; explicit `--replace` only for index/config not immutable evidence.

```bash
aetheropt doctor --json
aetheropt examples list
aetheropt validate examples/production-lp.json
aetheropt solve examples/production-lp.json --method highs-lp --output runs/lp
aetheropt solve examples/knapsack.json --method highs-milp --time-limit 30 --output runs/mip
aetheropt compare examples/rosenbrock.json --methods bfgs,multistart --seed 42 --max-evaluations 3000 --output runs/compare
aetheropt sweep examples/production-parametric.json --parameter capacity --values 1,2,3,4 --output runs/sweep
aetheropt render runs/lp --plot feasible-region --format svg --output figures/lp.svg
aetheropt animate runs/compare --fps 30 --duration 6 --output figures/trajectory.mp4
aetheropt replay runs/lp --output runs/replay
aetheropt exchange export runs/lp --output exchange/lp
aetheropt serve --host 127.0.0.1 --port 8767
```

Document that installed gallery is accessible through `aetheropt examples copy <id> <path>`; commands referencing examples/ work from checkout or after copying. Python example contract (future implementation):

```python
from aetheroptimization import ProblemSpec, SolveRequest, solve, capabilities
p = ProblemSpec.load('examples/production-lp.json')
r = solve(p, SolveRequest(method_id='highs-lp'))
if r.candidate_state == 'feasible':
    print(r.candidate.x, r.candidate.objective_values, r.claim)
print(capabilities())
```

SDK additionally `validate`, `compare`, `sweep`, `verify_result`, `render`, `export_exchange`, optional explicit trusted `register_provider` in K; no web startup, no global working directory changes, immutable input, typed exceptions for programmer misuse, typed result for mathematical failure. Stable public symbols documented and tested via installed wheel. REST `/api/v1/capabilities`, `/models/validate`, `/models`, `/jobs`, `/jobs/{id}`, `/jobs/{id}/cancel`, `/jobs/{id}/events?after=seq`, `/runs/{id}`, `/runs/{id}/plot`, `/exports`, `/projects/import`, `/projects/{id}/save`, `/examples`. POST JSON max size, 422 invalid model, 409 conflicts, 404 unknown, 429 queue full; scientific infeasibility is valid result not HTTP error. Event cursor stable, reconnect fetches missing records, gap explicitly signaled when decimated. Session token on writes, browser same origin. Export download by controlled opaque file ID, not arbitrary path. OpenAPI generated and parity checked, no dynamic executable expressions. Use local static assets; network-deny integration smoke tests.

## 6. Graphical workstation and scientific publishing

Visual design target: a coherent professional scientific application, not generic admin dashboard. Use an ink/slate workspace, pale neutral data panels or accessible dark theme, restrained teal/amber/indigo accents, consistent semantic colors (feasible teal, violation red with hatch, unknown gray, best observed purple, certificate distinct icon and text). Color never sole status encoding. Desktop 1280×800: 64px toolbar with project/revision/method/status; left model explorer ~290px resizable; central canvas tabs (landscape, feasible region, solution, convergence, trade-off, sensitivity), right inspector ~320px for settings/constraints/evidence; bottom trace timeline and run drawer. At 1024px panels collapse, at 768px stacked with usable keyboard controls. Support zoom, pan, fit, reset, crosshair, precise tooltips and axis units. No WebGL required. Keyboard Tab/focus, Escape cancel dialog (not accidental solver cancellation), labels/aria-live status, high contrast, no jitter, explicit reduced-motion setting. Save user layout independently from model hash.

Model builder: editable variable grid (ID, name, domain, min/max, start, unit, scale); coefficient grid row/column stable IDs, add/delete with confirm if used; objective sense and coefficient form; expression editor with syntax highlighting and validation error span; constraint rows show raw expression and normalized form. Preview matrix dimensions, variable kind counts, nonzero count and solver compatibility before run. Edits invalidate displayed current-run linkage (historical run still viewable with revision badge); no stale result displayed as new. Method picker only compatible methods, advanced unavailable with install/capability explanation; expert options expand, defaults visible. Run inspector: status trio, actual candidate, original objective, feasibility table, raw messages, duals/bounds and provenance, elapsed/budget, method and version. Display scientific notation for extremes, exact integers as integers only if validated, copy full precision. Tolerance changes produce new request hash. Warnings persist in exported report.

Landscape: 1D curves and 2D contours/surface with masked invalid domain, explicit variable slice fixed coordinates for n>2; never label a slice as whole feasible region. 2D affine constraints clip display rectangle using reliable half-plane intersection for visualization only; infinite region marked clipped, equality line rendered as line not filled polygon, integer feasible points sampled with cap. Actual feasibility of marker based on core, not pixel fill. Plot objective contours with labeled levels and unit; diverging scale only for signed meaningful quantities. Accepted iterate line distinct from evaluated trial scatter, infeasible points hollow/red. No invented LP simplex path if HiGHS callbacks unavailable. Population scatter if actual population captured otherwise best history; tooltip count retained and decimation. Convergence charts use f in original sense, feasible incumbent, lower/upper bound bands if real, residual and evaluation count axes; log only positive quantities; zero shown with explicit floor display or symlog, not altered stored values. Gaps unavailable shown missing, not zero. Sensitivity plot segments by status, include range and model revision; no smooth interpolation across infeasible/failed nodes. Pareto view links objective-space points to design variables and constraints; label nondominated among sampled set. Use table and accessible legend as fallback. Advanced H Gantt schedule, I scenario loss distribution and CVaR marker, J Pareto hypervolume history, K fidelity/uncertainty plot, L benchmark performance profiles only once implemented.

Animation: immutable timeline of actual recorded events or sweep nodes, indexed by sequence/evaluation/wall time; user sets duration and fps, scrub, step, pause, show full vs decimated. Frame count `max(1,round(duration*fps))` under bounded cap, deterministic mapping `floor(k*(N-1)/(F-1))` for F>1; first/last preserved, if F=1 choose explicit first-frame policy. Interpolated camera/marker motion only visual and labeled, not intermediate solver evaluations. No population reshuffling/resampling at playback. Headless Matplotlib Agg using same plot spec, output SVG/PNG with font fallback and explicit DPI, vector text optionally text or paths documented. MP4 FFmpeg argument array, H.264 yuv420p even dimensions, frame sequence exact ordered, ffprobe duration/frame metadata verify within one frame plus container tolerance. No external asset downloads. Provide 1280×720 and 1920×1080 preset, CPU; transparent PNG optional static. Captions/SRT for educational annotations if actual text. Manifest hashes scientific data, frame count, fps, renderer version, axes and color mapping. CSV UTF-8 with headers, JSON strict, NPZ allow_pickle=False. CSV spreadsheet formula injection policy: scientific raw CSV exact numeric and sanitized display text or separate safe spreadsheet export; never mutate numeric values. SVG no external references/scripts. No FFmpeg means frames and manifest success with explicit MP4 unavailable status, not empty file.

## 7. Editable scientific gallery and evidence fixtures

All examples are synthetic unless a separately licensed source cited, with JSON metadata: title, teaching question, model, method defaults, expected analytic facts and limitations, plots, adjustable parameters, seed, resource budget. Expected results outside solver inputs to avoid oracle leakage. Initial minimum 15 editable gallery experiments, every one opens and solves via UI and CLI on both OSes. At least these: production LP (F01); free-variable equality LP (F02); infeasible LP (F03); unbounded LP (F04); binary knapsack (F05); integer relaxation gap (F06); bounded scalar minimum (F07); Rosenbrock (F08); boundary optimum (F09); constrained disk (F10); equality constrained QP (F11); indefinite QP rejection (F12); seeded Rastrigin exploration (F13); biobjective trade-off (F14); parameter capacity sweep (F15); rank/degeneracy example (F16). G–L add conic norm, ill-conditioned QP, job shop, assignment, scenario min-max/CVaR, held-out SAA, ZDT1, nonconvex trade-off, derivative audit, surrogate experiment and interoperability demo. Failed examples are intended educational results, not failed implementation if expected status correct. Every displayed figure traceable to fixture and run; no README mock screenshot passed as real app. Provide screenshot and actual generated artifacts in release CI.

## 8. Implementation campaigns — exactly 60 subcampaigns

### Execution convention

Each subcampaign below is a bounded work package with direct prerequisites, concrete requirements, deliverables and acceptance checks. The graph is authoritative for ordering: a campaign label is not evidence that its prerequisites passed. A1 starts from observed target checkout, not a fictional empty repository. Each acceptance test must exercise the actual installed production entry point where possible. Maintain `evidence/requirements.json` and `evidence/gates.json` mapping each ID to changed files, commands, environment, commit/tree, outputs, evidence roots, state and residual limitations. Default state OPEN; structural specification verification does not close implementation requirements. Failure invalidates affected descendants, not unrelated work. Keep producer tests distinct from independent analytic/exhaustive oracles. All dependencies listed here are internal campaign IDs; external providers are specified in Requirements and must be pinned in F. A–F contain 30 hard initial-release packages; G–L contain 30 advanced packages, which must be fully implemented before their own completion claims.

### Campaign A — Model and scientific kernel

#### A1 — Repository baseline and topology lock
- **Depends on:** none.
- **Requirements:** inspect target metadata, branch/head, worktree, existing instructions, licenses, manifests and CI; preserve existing valid features; document conflicts with this specification instead of replacing silently. Establish Python package, src layout, common error enums, fixture folders, version policy, dependency constraint groups and public import boundaries. Record exact checkout and clean/dirty state; create branch only under implementation authority. No dependency on future Aether projects.
- **Deliverables:** baseline evidence, ADR-001, package scaffold, requirement ledger, local lint/unit commands.
- **Acceptance:** package imports without optional solvers or UI; test installed package, not only cwd import; dependency graph has no cycles; checkout facts and unknowns distinguished; no unrelated changes. Verify documented Python versions actually supported by selected wheels.

#### A2 — Typed canonical problem and validation
- **Depends on:** A1.
- **Requirements:** implement `ProblemSpec`, variables, objective variants, dense/CSR row constraints, parameters and bounds; validate dimensions, stable IDs, finite numbers, explicit senses, domains, initial point and resource limits before solver allocation. Preserve free variables, equality rows, fixed variable and objective constant. Normalize min/max and map every canonical row to original ID; do not infer nonnegativity. JSON schema and typed model parity.
- **Deliverables:** core/spec.py, canonical.py, committed schema, validation fixtures and migration baseline.
- **Acceptance:** valid F01/F02 round-trip; reject duplicate IDs, ragged matrix, missing bound/sense, NaN/Inf, invalid CSR pointer, integer empty domain, >configured dimensions. Property-test serialization and row/column permutations; same objective/constraints after reconstruction. Zero-width valid bounds survive.

#### A3 — Safe objective and derivative evaluation
- **Depends on:** A2.
- **Requirements:** explicit expression parser/evaluator per §3.1, bounded AST, variable/parameter resolution, exact error path and no eval/exec. Linear and quadratic evaluators; analytic gradient for quadratic and declared built-ins; central/one-sided numerical difference within allowed domain; track objective and derivative work separately. Return immutable finite arrays or structured evaluation failure; no global RNG or state.
- **Deliverables:** expression grammar, registry, evaluation/gradient modules, domain and malicious-input tests.
- **Acceptance:** F07/F08/F11 derivative checks at ≥20 seeded interior points with tolerance §3.5; one-sided boundary derivative; log negative, sqrt negative, division zero, overflow, unknown symbol, AST depth and import/attribute payload rejected. Correct QP factor 0.5. An invalid expression cannot access host files.

#### A4 — Original-model feasibility and evidence primitives
- **Depends on:** A2, A3.
- **Requirements:** independently evaluate bounds, original rows, objective and integrality; enforce per-row scale and tolerance, dual-sign convention, gap direction and claim enum. Distinguish invalid from infeasible. Handle candidate absent without dummy values; rounding must be separately validated. Provide immutable `VerificationReport`, residual rows and certificate reasons. No solver imports in base verifier.
- **Deliverables:** verify/primal.py, gap.py, result types and adversarial fixtures.
- **Acceptance:** exact reference feasible/infeasible examples, F06 fractional point rejected as integer; objective sign and constant preserved; bad bound order rejected; no average violation hides one outlier; independent enumeration checks small integer cases; 100+ seeded perturbations around thresholds test monotonic acceptance under tighter tolerances.

#### A5 — Model store, project schemas and provenance
- **Depends on:** A2, A4.
- **Requirements:** implement immutable model/run storage, strict JSON, semantic hashes and raw input provenance, revision history, portable project/export paths, atomic commits and recovery. Reject unsafe paths, symlink escape, conflicting filenames and bounded archive expansion. Unknown major schema errors; migration creates new snapshot with original preserved. No executable callback deserialization.
- **Deliverables:** project store and schemas, save/load CLI foundation, audit/recovery docs and fixtures.
- **Acceptance:** round-trip F01 hash stable across key order; changed coefficient changes hash; truncated result and interrupted commit do not publish; failed run retained; path traversal and zip expansion rejected; two same-name output attempts cannot overwrite immutable artifact. Test spaces/Unicode on both OSes in F.

### Campaign B — Linear and mixed-integer optimization

#### B1 — LP adapter and original-row reconstruction
- **Depends on:** A2, A4.
- **Requirements:** SciPy HiGHS `linprog` adapter; convert two-sided rows and exact equalities, explicit free/bounded variables, dense/sparse preservation, min/max mapping and constants; deterministic options allowlist and capability report. Map all statuses without relying on candidate presence; no invented iteration history. Independently validate every returned solution in original coordinates.
- **Deliverables:** `highs-lp` registry method, adapter, unit and analytic reference tests.
- **Acceptance:** F01 optimum 10, F02 optimum 3 with negative coordinate, F03/F04 statuses distinguished; permuted rows and scaled constraints preserve objective; sparse equivalent fixture matches dense within tolerance; missing optional raw marginals does not crash. Cross-check objective against enumerated small polygon vertices.

#### B2 — Dual, gap and sensitivity verification
- **Depends on:** B1, A4.
- **Requirements:** map HiGHS RHS marginals into canonical multipliers; verify sign, absent bounds, stationarity, complementarity, primal/dual objective gap, original max/min convention. Expose active-row residuals and local RHS sensitivity with degeneracy warning. Reject certificate if evidence incomplete or residual fails; no Farkas/ray claim without witness. Define objective and row scaling transformations explicitly.
- **Deliverables:** verify/dual.py, certificate report, sensitivity table and finite perturbation tests.
- **Acceptance:** F01 dual witness λ=(2,1,0) for normalized minimization; F02 equality/lower/upper/free-variable signs; deliberate swapped sign, offset omission and infeasible dual rejected. On stable active set capacity +0.01 raises profit by 0.02; active-set change invalidates extrapolation. Stronger claim unavailable for missing marginals.

#### B3 — MILP and discrete-domain adapter
- **Depends on:** B1, A4.
- **Requirements:** SciPy `milp` with sparse LinearConstraint, continuous/integer/binary semantics; validate finite coefficient range, explicit bounds, solver limits, node count/gap when provided. Return solver-reported optimum/limit and original candidate feasibility separately; no rounding fractional relaxation as feasible. Display original incumbent and dual bound with sense/offset correction. Preserve raw provider gap and product gap distinction.
- **Deliverables:** `highs-milp`, capability schema, knapsack and mixed-domain tests.
- **Acceptance:** F05 value 7 and weight≤5 by exhaustive enumeration; F06 integer optimum 1, relaxation 1.5; integer fixed/binary intersection tests, min/max constant test; mocked limit with no incumbent has null candidate, with feasible incumbent retains validated candidate but not global certificate. Reject nonlinear integer model before provider call.

#### B4 — LP relaxation and bounded discrete reference laboratory
- **Depends on:** B2, B3.
- **Requirements:** explicit separate relaxation model with derivation hash, same objective and constraints, integrality removed only; compute gap to incumbent as relaxation evidence. Add exact bounded enumeration oracle for tiny finite integer/binary models using Python integer or Fraction arithmetic where inputs exact; independent of HiGHS. Implement 2D feasible-set clipping for affine view as visual helper only; distinguish unbounded/clipped and equality.
- **Deliverables:** relaxation service, enumeration fixtures, geometry helper, bound provenance report.
- **Acceptance:** F06 lower/upper bound sense and 0.5 absolute gap; randomized ≤10 binary cases match exhaustive optimum or infeasible status; enumeration >cap rejects; inconsistent parent hash invalidates bound. F01 clipped polygon vertices include (2,2), equality-only region no false area.

#### B5 — Linear model authoring and scenario tables
- **Depends on:** B1, B3, B4, A5.
- **Requirements:** import/export neutral CSV coefficient tables with stable variable/row IDs, explicit units and bounds, objective sense; preview errors before commit. Implement deterministic parameter substitution for declared coefficients/capacities only, record exact input parameters and new model hash. Include production, transport-sized and knapsack gallery models; provide structured decisions, slacks and activity tables. No spreadsheet formula evaluation or silent missing→zero.
- **Deliverables:** table codec, gallery JSON, table-edit service and integration fixtures.
- **Acceptance:** CSV round-trip model equality incl. free bounds; duplicate/missing column error, incompatible units warning or reject if declared incompatible, injection text inert; F15 capacity sweep models independent and preserve prior runs; same linear model through JSON/table yields same objective and feasibility.

### Campaign C — Smooth, constrained and quadratic optimization

#### C1 — Scalar and unconstrained methods
- **Depends on:** A3, A4.
- **Requirements:** bounded scalar adapter checks endpoints and best valid interior, BFGS smooth unconstrained, analytic gradients when available or counted finite differences; validate starting point, finite search bounds for scalar, no box constraints silently ignored. Termination and local evidence separate, domain errors structured. Collect real evaluated points and accepted callback iterates separately, preserve best feasible.
- **Deliverables:** `scalar-bounded`, `bfgs` methods, trace events and fixtures.
- **Acceptance:** F07 minimum 1 at x=2; boundary scalar minimum endpoint found; F08 Rosenbrock from (-1.2,1) reaches f≤1e-8 within disclosed budget; saddle gradient zero not labeled global/local minimum; invalid domain trial reports failure or recorded backtracking; budget includes endpoint and gradient calls.

#### C2 — Box constraints and scaling
- **Depends on:** C1, A2.
- **Requirements:** L-BFGS-B adapter and projected gradient check in scaled coordinates; finite differences respect bounds and fixed variables; explicit scale transforms objective/gradient and reconstruction, preserve original bounds and no silent rescaling. Distinguish unavailable derivative from zero gradient. Support user-specified starts only after validation.
- **Deliverables:** `lbfgsb`, scale map, projected stationarity evidence and comparison examples.
- **Acceptance:** F09 x=1 at bound with nonzero raw gradient but projected residual near zero; F11 unconstrained scaled test objective invariant; fixed coordinate unchanged, incompatible initial shape rejects. Property-check chain rule using random diagonal positive scales and analytic quadratic, max relative error 1e-5 well-scaled cases.

#### C3 — General nonlinear constraints
- **Depends on:** C1, C2, A4.
- **Requirements:** SLSQP adapter for smooth real-valued scalar objective and bounded small nonlinear equality/inequality rows; normalize signs, supply checked derivatives where possible, expose original residuals; detect unavailable multipliers and constraint qualification uncertainty. Do not drop constraints at infeasible starts; document starting policy and reject methods requiring unavailable domains. Preserve best validated candidate only.
- **Deliverables:** `slsqp`, nonlinear row evaluation and KKT evidence module.
- **Acceptance:** F10 disk optimum (1,0), objective -1; equality constrained fixture; reverse inequality sign falsifier fails original verification. Inconsistent nonlinear constraints cannot receive feasible claim; zero-gradient constraint case warns about constraint qualification; SLSQP success with injected violation downgraded. No universal global guarantee.

#### C4 — Small convex quadratic program
- **Depends on:** C3, B2.
- **Requirements:** canonical QP variant with symmetry/PSD checks, constructive factorization optional, analytic gradient, affine constraints; use SLSQP initial adapter, independently check primal and multiplier witness (recover with sign-constrained least squares only if explicit mapping). Distinguish strict convexity, semidefinite flat optima, ambiguous eigenvalues and indefinite. Expose verified gap/lower-bound evidence only with stated valid conditions, not simply residual small.
- **Deliverables:** `qp-small`, PSD diagnostic, KKT witness, QP gallery.
- **Acceptance:** F11 equality QP gives (0,1), value 1 (fixture definition §9); F12 indefinite rejected by convex adapter; PSD rank-deficient QP accepts any optimum with correct objective and residual. Perturbed Q factor/gradient rejected by analytic oracle; near-negative eigenvalue warns not certified. Invalid multipliers downgrade claim.

#### C5 — Method comparison and derivative audit
- **Depends on:** C1, C2, C3, C4.
- **Requirements:** deterministic compatibility routing and method-specific option schemas; expose gradients and stationarity diagnostics, compare finite difference with analytic gradients at declared points, differentiate method iterations, calls, feasibility and runtime. Provide comparative runs on same immutable model; no hidden warm-start unless recorded. Preserve per-method failures and budgets; map no supported method to unsupported not failure.
- **Deliverables:** method registry, derivative audit service, comparison report and fixtures.
- **Acceptance:** BFGS rejects bounds, MILP rejects expression; F08 BFGS comparison same objective not exact iterates; F09 boundary audit checks projected gradient; derivative error injected detected. Unknown options rejected, unavailable method reason actionable; same input arrays unchanged after solve. Every registered core method has positive and negative compatibility tests.

### Campaign D — Global exploration, trade-offs and experiments

#### D1 — Budget, seed and trace infrastructure
- **Depends on:** A4, A5, C1.
- **Requirements:** shared budget accountant for objective, constraint, derivative calls, iterations, monotonic wall and trace bytes; PCG64 seed and deterministic child streams by stable IDs; capture actual evaluation/iterate/incumbent/status events with explicit sampling. Hard cap on adapter-owned calls and declared native limits; cap terminal trace preservation. No implicit reseeding or global random state changes.
- **Deliverables:** experiments/budget.py, rng.py, trace.py, schemas and test harness.
- **Acceptance:** same seed/order and pinned backend gives identical deterministic generated samples; changing worker scheduling does not change allocated seeds; stop at exact adapter evaluation cap; zero budget invalid; cancellation retains only flushed real events; trace decimation preserves first/last/best and sequence gaps. Native unknown count null.

#### D2 — Multistart and differential evolution
- **Depends on:** D1, C2, C5.
- **Requirements:** deterministic multistart with explicit starting distribution on finite box and allocated budgets; SciPy DE seeded, single worker baseline, polish false unless explicit counted; preserve trial validity and genuine best observed. No global proof from heuristic termination. Allow only supported continuous box objectives initial; constrained or discrete evolutionary extensions in J. Capture population only if public provider exposes actual data.
- **Deliverables:** `multistart`, `differential-evolution`, result archive and benchmark gallery.
- **Acceptance:** F13 seeded Rastrigin bounded run returns feasible candidate and f≤1 within predeclared generous fixture budget, repeated under lock with same seed; failure seed recorded not discarded; requested cap smaller than minimum population handled explicitly; compare actual counts. Invalid bounds, noise and nonfinite evaluations cannot manufacture success.

#### D3 — Weighted scalarization and epsilon-constraint exploration
- **Depends on:** B5, D1, C5.
- **Requirements:** typed multiobjective model, positive normalization scales, nonnegative weights sum one, preserve original objective senses and values. Weighted sum for supported compatible scalar adapters; linear epsilon constraint generates separate model revisions and solves with B1, explicit threshold units. Independently filter feasible nondominated candidates, exact duplicate semantics, explicit weak efficiency/ties and incomplete coverage.
- **Deliverables:** Pareto service, candidate archive, dominance verifier and biobjective gallery.
- **Acceptance:** F14 line trade-off endpoints and midpoint via epsilon constraint; all returned original candidates feasible; dominated synthetic points removed, duplicates coalesced with provenance; mixed min/max mapping test; zero/negative scale rejected; nonconvex unsupported-front example demonstrates weighted sums do not guarantee coverage. No candidate retained solely due to penalty.

#### D4 — Parameter sweeps and controlled experiments
- **Depends on:** B5, D1, D2, D3.
- **Requirements:** ordered one/two-dimensional bounded parameter grids, deterministic experiment IDs, total and per-child resource budget, preserve model revision/seed/status; aggregate feasible count, status histogram and actual objective values, not averages over missing runs. Permit resume only for completed verified child manifests with same input hash; interrupted child new attempt.
- **Deliverables:** sweep/compare orchestrator, experiment schema, replay manifest and example suite.
- **Acceptance:** F15 capacities [1,2,3,4,5] yield [3,6,8,10,12]; include infeasible scenario and ensure missing objective not zero; changed parameter changes hash; parallel vs sequential seed map same; interrupted sweep resumes without overwriting child run, total budget enforced. Compare same method via CLI/SDK.

#### D5 — Shared service, SDK and CLI parity
- **Depends on:** A5, B5, C5, D4.
- **Requirements:** expose documented SDK/CLI commands §5.3, explicit claim gate and exit codes, strict stdout JSON and stderr diagnostics, read-only inputs. Implement capabilities and deterministic auto routing, headless run/replay/validate/compare/sweep; import without launching server. Use identical adapters and verifier as UI later, no CLI-only scientific shortcuts.
- **Deliverables:** public sdk.py, cli.py, console entry point, API docs and end-to-end command fixtures.
- **Acceptance:** F01/F03/F05/F10/F14 through SDK and CLI equivalent semantic outputs/status; infeasible exit 4 by default; `--allow-no-candidate` explicit and preserved; unsupported exit 3; paths with spaces, no overwrite, malformed JSON exit 2. Run installed wheel in isolated cwd; no unrequested file writes by SDK.

### Campaign E — Scientific workstation and rendering

#### E1 — Local API, worker lifecycle and project control
- **Depends on:** A5, D5.
- **Requirements:** loopback FastAPI routes §5.3, spawn-safe process manager, bounded queue, cancellation and timeout, atomic publish verified manifest, event polling and reconnect. Validate origin/host/session nonce, bounded payload and upload paths; static asset local delivery. Worker errors distinct from mathematical status; reap on shutdown, no duplicate terminal state.
- **Deliverables:** server/worker modules, OpenAPI parity, job lifecycle tests and network boundary tests.
- **Acceptance:** submit F01 and retrieve same SDK result; cancel long deterministic fixture and verify no orphan worker; simulated native hard timeout retains only flushed evidence; stale cancel after terminal no mutation; invalid host/origin and arbitrary path rejected; no outbound requests with offline browser test. Windows spawn verified in F.

#### E2 — Interactive model editor and evidence inspector
- **Depends on:** E1, B5, C5.
- **Requirements:** implement model/variable/coefficient/constraint editor, typed form controls, parameter editing, validation errors, compatible method selector and actual run submission. Render status trio, residual rows, dual/gap evidence, raw provider message, objective units and revision linkage. Save/load portable project, history and clear stale-result indicator. Keyboard focus and accessible labels.
- **Deliverables:** packaged UI pages/components/styles, browser tests, screenshot review checklist.
- **Acceptance:** user can create F01 from blank model, solve and see 10; edit cap to 3, previous run stays labeled older and new optimum 8; F03 shows infeasible reported without fake solution; F06 fractional relaxation visibly not integer feasible. Invalid expression rejected with field error; 1024px layout no clipped critical controls; offline no CDN.

#### E3 — Objective landscapes and convergence plots
- **Depends on:** E2, B4, D2.
- **Requirements:** figure specs for 1D curves, 2D contours/feasible region and higher-dimensional slices; evaluate display grid separately from optimization budget and disclose separate rendering evaluation count; mask domain errors, mark clipped region; actual traces by event kind, active bounds and violation overlays. Matplotlib and interactive view use same immutable data/axes, no synthetic trajectory.
- **Deliverables:** plot renderer, canvas interactions, SVG/PNG and underlying table export foundations.
- **Acceptance:** F01 feasible polygon correct and marker (2,2); F09 boundary marker correct; F08 actual accepted iterates distinct from evaluation dots; no invented LP path; invalid-domain cells masked, integer grid capped. Numeric data in SVG/PNG manifest matches source arrays; zoom/pan/reset and tooltips functional. Render test nonblank plus semantic data assertions.

#### E4 — Trade-off, sweep and animation timeline
- **Depends on:** E3, D3, D4.
- **Requirements:** linked Pareto/objective/design inspection, status-aware sweep charts, convergence bands only with valid bounds, timeline step/scrub/playback over observed trace; deterministic frame map §6, no recomputation of objective during playback except declared independent render grid. Provide reduced motion and speed controls, explicit decimation and projection. MP4 encoder and frame fallback.
- **Deliverables:** trade-off and experiment panels, frame renderer, optional ffmpeg/ffprobe adapter.
- **Acceptance:** F14 nondominated candidate selection shows correct design; F15 failed nodes not interpolated; F13 timeline first/last actual events, frame count exact, repeat frame mapping deterministic. FFmpeg absent returns real PNG sequence and explicit unavailable MP4; if installed, 6 s at 30 fps yields 180 frames with verified duration. No external media assets.

#### E5 — Publication, gallery and complete UI workflow
- **Depends on:** E2, E3, E4, D5.
- **Requirements:** editable gallery minimum 15 experiments, documentation of assumptions and reference values separated from solver inputs; project save/load, SVG/PNG/CSV/JSON/NPZ export, animation and evidence report; neutral exchange v1 import/export. Accessibility review, polished scientific theme, chart legends, units and clear unavailable states. Provide actual browser captures, not marketing mockup.
- **Deliverables:** gallery, publication exporter, exchange schema and browser end-to-end suite.
- **Acceptance:** each initial gallery item opens and expected status/candidate verified by headless and browser; at least one full edit→solve→plot→save→reload→export flow; hashes/units align across files; SVG no external references, NPZ no pickle; inaccessible optional native adapter not advertised. Visual review 1280×800 and narrow viewport; screenshot CI artifact with source commit.

### Campaign F — Initial release qualification

#### F1 — Analytic, property and adversarial scientific verification
- **Depends on:** B2, B4, C4, D2, D3, D5.
- **Requirements:** implement independent reference fixtures F01–F16, exhaustive small MILP oracle, analytic dual/KKT and derivative checks; property tests objective sign/offset, row permutation/scaling, duplicate dominance, replay seed, residual thresholds. Falsify result/status mapping via injected provider responses; preserve minimized failures as regression fixtures. No same-backend call counted as independent oracle by itself.
- **Deliverables:** tests/reference, tests/property, adversarial ledger, tolerances table and executed logs.
- **Acceptance:** all applicable deterministic fixtures pass actual public path; ≥100 bounded generated cases per key invariant family; invalid candidate cannot acquire feasibility/claim; include ill-conditioned case with truthful warning. Report expected mathematical failure as pass only for precise expected state. No blanket x-vector equality for nonunique optima.

#### F2 — Packaging and native operation
- **Depends on:** D5, E1, E5.
- **Requirements:** `install.ps1`, `install.sh`, wrapper scripts, pinned lockfiles/hashes, wheel build, offline wheelhouse workflow and `doctor`. Support Python 3.11/3.12 Windows/Ubuntu; no global pip or admin assumptions beyond documented prerequisite; optional FFmpeg detection. Install idempotent and safe, no destructive environment replacement, no mandatory GPU. Include actual path and dependency capabilities.
- **Deliverables:** scripts, lock manifests, wheel/sdist, installation runbook and smoke tests.
- **Acceptance:** clean Windows and Ubuntu native installs, repeat installer, offline install from matching wheelhouse, run `doctor`, CLI F01, start/stop local UI and load gallery. Wheel contains schemas/examples/assets. Paths spaces/Unicode, missing FFmpeg fallback, occupied port actionable; no source tree import needed. Verify package licenses and notices included.

#### F3 — Performance characterization and robustness
- **Depends on:** F1, E5.
- **Requirements:** implement benchmark protocol §10 with workload sizes, independent correctness before timing, direct SciPy same-options baseline, cold/warm timing, peak RSS, thread count and environment; separate UI/render/solver costs. Measure sparse LP/MIP and smooth cases, UI latency, memory guard and cancellation. No fabricated or SOTA claims; limits remain provisional until measured.
- **Deliverables:** benchmark runner, JSON/CSV results, plots and hardware manifest.
- **Acceptance:** reproducible ≥5 measured repetitions per deterministic workload after warmup; report median and p95 (sample count), failures and resource caps; compare same model and tolerances, no solver-time vs end-to-end mismatch. Sparse 10k-var fixture no dense conversion; reject over-limit before large allocation. If target budgets miss, report measured result and optimize or hold qualification, not weaken contract.

#### F4 — Security, provenance and documentation closure
- **Depends on:** F2, E5, A5.
- **Requirements:** review dependency licenses, SBOM, wheel provenance, static asset attribution, data privacy, unsafe AST and path/zip protections, CSRF/loopback and no telemetry. Complete README, methods/limitations, SDK/CLI docs, example derivations, AGENTS/CLAUDE, release instructions. Verify all examples copied from installed resources. No unrelated enterprise auth/cloud architecture.
- **Deliverables:** notices, SPDX or CycloneDX SBOM, threat model, docs, dependency audit and evidence ledger.
- **Acceptance:** every distributed dependency/asset has version/hash/source/license disposition; license conflicts block distribution; untrusted model import cannot execute or access arbitrary path; documented commands exercised; README distinguishes actual screenshots from illustrations and provider statuses from certified claims. No hardcoded credentials or external network dependency.

#### F5 — Release candidate qualification and handoff
- **Depends on:** F1, F2, F3, F4.
- **Requirements:** integrate A1–F4 on exact candidate revision; full Windows/Ubuntu Python matrix, installed wheel, browser, offline, scientific reference and export jobs. Review evidence roots independently, close all hard requirements only with observed artifacts; verify final integrated commit, not earlier green head. Record unresolved risk, release version and next expansion. No automatic merge/release without authority.
- **Deliverables:** release evidence manifest, requirement matrix, CI artifacts, changelog, next checkpoint.
- **Acceptance:** all 30 initial subcampaigns mapped and verified, no skipped required gate, failed checks repaired/reverified on exact revision; actual gallery outputs and video or declared optional unavailability; no unimplemented advanced features exposed. If environment prevents required OS lane, status PARTIAL not qualified. Tag only when authorized; two-day ambition never overrides gate.

### Campaign G — Convex and conic optimization

#### G1 — Optional convex modeling adapter
- **Depends on:** F5, C4.
- **Requirements:** optional CVXPY extra with version-specific feature discovery, restricted DCP graph model (affine, sum_squares, norm2, positive weighted expressions), typed mapping and shape validation; reject unsupported atoms and arbitrary code. Record canonical problem dimensions and selected solver. DCP acceptance indicates sufficient syntax-based convexity, not automatic exact optimality; DCP rejection does not prove nonconvexity.
- **Deliverables:** optional/convex.py, model schema extension, capability matrix and migration tests.
- **Acceptance:** F11 equivalent convex QP accepted; bilinear x*y rejected with DCP diagnostic; norm constraint shape validated; missing CVXPY leaves core import and A–F tests intact; serialized conic graph no executable code. Prior projects load unchanged.

#### G2 — OSQP quadratic backend and warm starts
- **Depends on:** G1, C4.
- **Requirements:** explicit OSQP selection, sparse PSD Q and affine rows, solver option allowlist, original-unit residuals and objective check; handle inaccurate statuses, scaling and fixed variables. Optional warm starts keyed to same structural model/compatible parameters and recorded as separate request feature; do not reuse across changed dimension/variable order.
- **Deliverables:** `osqp-qp`, sparse QP adapter, warm-start metadata and QP comparison experiment.
- **Acceptance:** F11 objective/feasibility matches independent analytic KKT; larger sparse diagonal QP known solution; indefinite Q rejected; inaccurate result failing residual downgraded; warm/cold solutions satisfy same tolerances, time measured separately; incompatible warm start rejected. No assumed speedup.

#### G3 — Second-order cone and convex certificates
- **Depends on:** G1, G2, B2.
- **Requirements:** Clarabel adapter for supported SOC/affine convex programs, canonical-to-original dual mapping only where verified; check norm and RHS in original units, stationarity/duality gap as applicable. Preserve cone residuals and inaccurate/unknown statuses; no exact proof from numerical solver flags. Include norm minimization and robust ellipsoid-style constraint examples.
- **Deliverables:** `clarabel-soc`, cone evaluator, conic evidence report, fixtures F17/F18.
- **Acceptance:** F17 min t with ||(3,4)||≤t yields 5; negative RHS infeasible; perturbed t=4.9 rejected; independent analytic witness verifies optimum. F18 least-norm equality solution correct; unknown dual mapping prevents strongest claim, not fabricated. Missing solver reports unavailable and core passes.

#### G4 — Scaling, sensitivity and infeasibility evidence
- **Depends on:** G2, G3, B2.
- **Requirements:** optional direct highspy adapter where public version supports basis/rays, verify Farkas and recession ray conditions §3.4 on original model; add scaling diagnostic and parameterized convex sensitivity with dual values restricted to valid perturbations. Separate reused basis/warm start and cold comparison. Preserve ambiguity of presolve statuses.
- **Deliverables:** ray verifier, optional backend capabilities, scaling/sensitivity diagnostics.
- **Acceptance:** F03 contradiction witness and F04 feasible ray checked independently; invalid sign/ray base rejected; if provider ray unavailable, report only solver-reported status. Test row/variable rescale and objective offset; highly ill-conditioned model cannot receive unsupported numerical certificate. Sensitivity perturbations crossing active set flagged.

#### G5 — Convex studio and cross-backend qualification
- **Depends on:** G1, G2, G3, G4, E5.
- **Requirements:** expose convex graph builder with compatible solver selection, PSD/DCP diagnostics, residual/cone and warm-start comparisons; publish examples and neutral conic exchange subset. Execute independent fixtures, SciPy/OSQP/Clarabel comparison where same problem supported, document common dependency roots and license extras.
- **Deliverables:** G UI/CLI/SDK, gallery, optional lockfiles and gate manifest.
- **Acceptance:** F17 editable UI→solve→export; F11 cross-backend objective and residual parity within declared tolerance, not identical x on degenerate case; optional extra absence no inert runnable method; G–A regressions pass on native platforms for supported lock combinations. All G1–G4 evidence bound to revision.

### Campaign H — Discrete optimization and scheduling

#### H1 — Exact integer model schema and CP-SAT adapter
- **Depends on:** F5, B3.
- **Requirements:** optional OR-Tools CP-SAT adapter with finite int64 domains, linear exact integer coefficients, bounded arithmetic prechecks using Python ints, explicit rational scaling only when exact and reversible. Boolean variables and logical implications from safe typed structures, no generic float rounding. Single worker deterministic baseline; solver status and evidence separate.
- **Deliverables:** optional/cpsat.py, discrete schema, capability report and integer verifier.
- **Acceptance:** F05 integer knapsack exact objective 7; coefficient 0.1 without explicit exact scale rejected; near-int64 overflow rejected before provider; solver feasible vs optimal status preserved, no exact claim absent independent certificate. Missing extra core unaffected; random tiny cases enumeration parity.

#### H2 — Assignment and capacity allocation
- **Depends on:** H1, B4.
- **Requirements:** typed assignment and generalized capacity models; stable entity IDs, one-to-one/at-most constraints explicit, forbidden edges not encoded with arbitrary huge cost; sparse allowed edges, exact verifier checks every assignment/capacity. Use CP-SAT or existing linear MIP adapter per supported domain, distinct model mapping.
- **Deliverables:** assignment builder, allocation report, editable gallery and exhaustive oracle.
- **Acceptance:** F19 3×3 assignment cost 5; impossible assignment infeasible without forbidden edge used; row/column permutation preserves optimum; duplicate IDs reject; small 4×4 permutations independent oracle. Display all unmatched entities only where optional assignment explicitly modeled.

#### H3 — Job-shop and precedence scheduling
- **Depends on:** H1.
- **Requirements:** typed jobs, operations, machines, duration, precedence DAG and horizon; CP-SAT interval/no-overlap, makespan objective, half-open semantics; bounded horizon and exact integer time, zero-duration handling; independent schedule checker for every precedence and machine resource. Detect cycles before solve when strict precedence infeasible by design; no silently discarded jobs.
- **Deliverables:** job-shop builder, Gantt data model, schedule verifier and F20 fixture.
- **Acceptance:** F20 optimum makespan 3 by analytic lower bound and feasible schedule; injected machine overlap or precedence violation rejected; adjacent intervals allowed, zero duration does not occupy machine; horizon too small status correct; all operation IDs appear once. No fabricated optimal schedule if limit.

#### H4 — Advanced MIP interchange and solver comparison
- **Depends on:** H1, H2, G4.
- **Requirements:** bounded LP/MPS export/import subset via mature provider public API (no custom universal parser), map names/senses/bounds/integer markers/objective constant; optional SCIP adapter only after license/API validation; direct HiGHS richer bounds where supported. Explicit unsupported model features and metadata loss report; never silently strip constraints.
- **Deliverables:** interchange adapter, backend comparison fixtures and provenance report.
- **Acceptance:** F01/F05 export/import objective and feasibility invariant incl. free variables; unsupported SOS/nonlinear or duplicate name rejected; optional independent solver comparison records versions/common roots; no third-party executable/model macros. If solver license unavailable, adapter disabled with reason, no core failure; supported interchange must still pass.

#### H5 — Discrete studio and qualification
- **Depends on:** H2, H3, H4, E5.
- **Requirements:** assignment editor, scheduling Gantt with actual operation intervals, capacity bars, incumbent/gap status and optional bound timeline only when observed. Export schedule CSV/JSON/SVG and animation of actual incumbent snapshots where available. Cross-check exact discrete arithmetic, limits and optional installation; document CP-SAT worker settings and reproducibility scope.
- **Deliverables:** H GUI/SDK/CLI, gallery, tests and native extra locks.
- **Acceptance:** F19/F20 full edit→solve→inspect→export; Gantt and exported schedule pass independent checker; limit without incumbent displays no bars; no fake search tree animation; all H dependencies verified. Native Windows/Ubuntu extra install gates; A–G regressions on applicable provider combos.

### Campaign I — Stochastic and robust decision laboratory

#### I1 — Scenario schema, RNG and training/validation split
- **Depends on:** F5, D1.
- **Requirements:** immutable finite scenarios with probabilities, units, source/generator, train/held-out IDs and parent seed; deterministic child streams independent of worker order; explicit normalization only on user request, preserve original weights. Validate missing scenarios, nonnegative weights, sum and disjoint split. Scenario loss evaluation typed and failure preserved.
- **Deliverables:** scenario schema, generation/split service and replay fixtures.
- **Acceptance:** identical pinned seed generates same scenarios, different split IDs independent streams; duplicate IDs and negative weights rejected; weights [0.2,0.8] valid, [0.2,0.7] rejected unless explicit normalization; held-out leakage test fails; failed scenario not dropped from denominator. Export reconstructs scenarios/hash.

#### I2 — Finite-scenario expected cost and recourse LP
- **Depends on:** I1, B5.
- **Requirements:** deterministic equivalent for two-stage linear stochastic optimization with shared first-stage and separate recourse variables, scenario probabilities, affine linking rows and expected cost; original scenario-specific feasibility verifier. Nonanticipativity explicit by construction. Infeasible recourse cannot be ignored or given arbitrary penalty without explicit model revision.
- **Deliverables:** expected-cost/recourse builder, scenario result table, analytic newsvendor fixture.
- **Acceptance:** F21 discrete demand example optimal q=3, expected cost 2.5 (see §9); compare tiny enumerated decisions, all recourse constraints satisfied; scenario-order permutation objective invariant; scenario probability zero policy explicit, no hidden drop of feasibility constraints; changing first-stage to per-scenario decisions detected as invalid formulation.

#### I3 — Robust finite scenarios and risk-aware optimization
- **Depends on:** I1, I2, G3.
- **Requirements:** min-max epigraph over enumerated losses, weighted empirical CVaR using auxiliary threshold/excess variables with α strict domain; affine loss LP baseline, optional supported SOC robust set separately labeled. Distinguish expected, worst-case and CVaR objective units and assumptions; no universal distribution guarantee. Verify epigraph and losses directly.
- **Deliverables:** robust/CVaR builders, risk plots and F22/F23 fixtures.
- **Acceptance:** F22 min max(x,2−x) on [0,2] at x=1, t=1; F23 losses [0,10,20] probabilities [.5,.3,.2], CVaR(.75)=18; compare direct piecewise enumeration of t; atom/tie case; α=0/1 rejected. Missing scenario and incorrect excess sign falsified. Scenario-only robustness explicitly labeled.

#### I4 — Sample-average and held-out evaluation
- **Depends on:** I1, I2, I3.
- **Requirements:** frozen training scenario SAA, independent validation set, report held-out mean, standard error and declared interval method with IID assumption, empirical quantiles and violation rate; no selection on validation unless new independent holdout. For finite weighted scenarios report deterministic weighted summaries rather than IID SE. Repeat seeds, count failures and cost; chance constraint empirical only.
- **Deliverables:** SAA experiment runner, uncertainty summary, replay and leakage tests.
- **Acceptance:** deterministic constant loss yields SE 0; synthetic Bernoulli violation exact count; fixed independent seeds recorded; leaked ID or same scenario reused for held-out rejected; n<2 SE unavailable, not zero. Known expectation fixture compared to Monte Carlo interval through predeclared aggregate calibration, not flaky one-run pass. No population-optimality claim.

#### I5 — Risk and scenario studio qualification
- **Depends on:** I2, I3, I4, E5.
- **Requirements:** editable scenario tables, probability diagnostics, expected/worst/CVaR trade-offs, recourse and validation charts, sensitivity to α and scenario weights; label data synthetic or sourced, training vs validation and actual sample size. Export scenario-level outcomes and uncertainty evidence. Provide CPU-only native runs, documented solver dependencies.
- **Deliverables:** I UI/SDK/CLI, editable newsvendor/risk gallery, native and regression gates.
- **Acceptance:** F21–F23 UI results match independent oracles; scenario weight change creates new revision; no interpolation across failed scenario; holdout results cannot be mistaken for training; replay metadata recovers samples. All I prerequisites evidenced; A–H regressions pass.

### Campaign J — Evolutionary and multi-objective optimization

#### J1 — Population protocol and seeded evolutionary backend
- **Depends on:** F5, D2, D3.
- **Requirements:** optional pymoo adapter for real bounded variables, explicit population size, initialization, crossover/mutation and termination; version pin and deterministic seed mapping, actual evaluated count, population archive bounded with provenance. Constraint residual convention g≤0, no penalized point reported feasible; no implicit reinitialization. Start NSGA-II and single-objective GA subset, no custom unverified algorithm clone.
- **Deliverables:** optional/evolution.py, population schema, benchmark functions and adapter tests.
- **Acceptance:** identical seed/lock yields same deterministic initial population and feasible archive within documented replay scope; integer input rejected unless supported later; evaluation cap includes initialization, partial generation handled explicitly; invalid objective/constraint points counted. Missing pymoo no effect on core imports.

#### J2 — Nondominated archive and quality metrics
- **Depends on:** J1, D3.
- **Requirements:** independent exact-value dominance, stable duplicate handling, feasible archive, 2D hypervolume with fixed worse reference, optional IGD only with declared reference sample and scale. Compute archive membership from original objectives, not normalized search penalties; cap archive with disclosed pruning and metric before/after if applicable. Objective ties and min/max mapping explicit.
- **Deliverables:** archive verifier, hypervolume implementation, metric schemas and F24 fixture.
- **Acceptance:** F24 points (1,3),(2,2),(3,1), reference (4,4) hypervolume 6 by rectangle union; duplicate/dominated additions leave value unchanged; reference better than an admitted point rejected (explicit benchmark rectangle filtering is a separately declared metric mode); randomized ≤20 points compare grid rectangle partition oracle. NaN and infeasible excluded with reason; archive not labeled global front.

#### J3 — NSGA-II experiment and nonconvex fronts
- **Depends on:** J1, J2.
- **Requirements:** run seeded NSGA-II on ZDT1 and constrained real-valued benchmark, compare weighted-sum/epsilon where compatible, keep fixed evaluation/seed/reference budgets. ZDT1 x∈[0,1]^n, f1=x1, g=1+9 mean(x2:n), f2=g(1−sqrt(f1/g)); true front g=1, f2=1−sqrt(f1). Document that approximate coverage depends on budget and seed.
- **Deliverables:** multiobjective run service, benchmark comparison, F25 analytic-front fixture.
- **Acceptance:** validate all archive points in original model; test exact ZDT1 front points with trailing zeros; fixed predeclared seed suite, report hypervolume/IGD and failure distribution; qualification target: median HV ≥0.8 of analytic reference HV (F25), fixed reference (1.1,1.1), n=10, population 100, at most 20,000 actual evaluations per run, seeds 0–19. Points outside the reference rectangle contribute no dominated area; report their count without removing them from the original archive. No seed cherry-pick; failure runs contribute zero attained HV to this qualification statistic, with failure status preserved. The metric-specific admitted subset must be explicitly identified. Nonconvex trade-off demonstrates unsupported weighted-sum points.

#### J4 — Robust evolutionary experiments and method comparisons
- **Depends on:** J2, J3, I4.
- **Requirements:** constrained population feasibility ranking for search, scenario-frozen robust loss evaluation and independent held-out assessment; support only real box variables and declared constraints initially. Multi-seed performance profile uses equal actual evaluations and separate wall costs; record feasible fraction, best observed, HV and failures. Check noise replicate identity and no hidden validation tuning.
- **Deliverables:** experiment policies, multi-seed report, constraint and noise fixtures.
- **Acceptance:** infeasible high-objective-quality candidate never in feasible archive; duplicate noise input with different replicate IDs not cached as same; held-out split leakage rejected; seed list immutable and failures retained; comparison includes unsuccessful runs in denominator. No global Pareto or SOTA claim.

#### J5 — Evolutionary visualization and qualification
- **Depends on:** J1, J2, J3, J4, E4.
- **Requirements:** actual generation snapshots, linked objective/design plots, constraint violation distribution, HV history with fixed reference, timeline and publication exports; archive sampling disclosure. Provide editable ZDT1/constrained examples, seeded CLI/SDK parity, optional native package qualification and regression of D trade-offs.
- **Deliverables:** J studio panels, gallery, data/MP4 export and evidence matrix.
- **Acceptance:** F24 metric and F25 model checked, timeline uses observed population only, archived candidate selection shows original variables and residuals; missing population snapshots display summary, not simulated scatter; replay under lock and native platform tests. G–I integrations optional but prerequisite evidence present; core stays functional without extra.

### Campaign K — Simulator, derivative and surrogate services

#### K1 — Trusted evaluator provider contract
- **Depends on:** F5, A3, D5.
- **Requirements:** explicit in-process trusted provider registration with stable ID/version, parameter schema, fidelity, units, deterministic/noisy declaration, objective/constraint shape and error status; project serialization only provider reference/config and historical data. No arbitrary module import from project or user-supplied code path. Subprocess execution only pre-registered spawn-safe provider, no remote calls.
- **Deliverables:** provider protocol, registry, safe SDK adapter and synthetic simulator.
- **Acceptance:** trusted quadratic callback matches F11, wrong shape/nonfinite/domain error invalid; provider missing on replay leaves historical result readable but unavailable; no executable code in exported project; immutable input, explicit side-effect contract; callback version change changes cache/replay identity. Core import independent of optional consumer.

#### K2 — Verified derivatives and sparse numerical service
- **Depends on:** K1, C5, G2.
- **Requirements:** optional trusted analytic Jacobian/Hessian or AD adapter with CPU baseline, directional derivative checks, sparse structure and shape consistency; finite difference fallback explicit counted, not silent if derivative required. Large sparse quadratic/least-squares service using established SciPy primitives, optional future AetherNumerics interface adapter after inspected contracts. Detect conditioning and domain failures.
- **Deliverables:** derivative service, sparse evaluator, AD capability report and F26 fixture.
- **Acceptance:** F26 directional derivative analytic vs finite difference, well-conditioned relative tolerance 1e-5; wrong transpose/shape detected; large sparse diagonal known solution residual checked without densification; nonsmooth point derivative unavailable; missing optional AD retains CPU verified methods. No speed claim without benchmark.

#### K3 — Deterministic cache, fidelity and evaluation scheduling
- **Depends on:** K1, D1.
- **Requirements:** canonical cache key includes provider/version/model/config/fidelity/input/seed/replicate; only deterministic declared providers cached across runs, noisy evaluations separate. Bounded LRU or disk content cache with verified hash, atomic writes and invalidation; actual calls vs hits counted. Batch evaluation explicit, output order stable, cancellation and errors retained, no cache poisoning by stale result.
- **Deliverables:** cache and batch service, budget/accounting and fault tests.
- **Acceptance:** identical deterministic input hit does not invoke callback, changed fidelity/version/seed miss; noisy replicates not coalesced; corrupt cache discarded with diagnostic; cancellation cannot publish partial result as complete; parallel order stable; cache disabled comparison numerically identical. Measure cache effects separately from solver improvements.

#### K4 — Bounded surrogate-assisted search
- **Depends on:** K2, K3, I4.
- **Requirements:** optional scikit-learn Gaussian process for small continuous box designs, explicit kernel/scaling/noise model, fixed seed design, expected improvement acquisition and bounded candidate search; zero-variance branch, no unsupported uncertainty calibration. Evaluate selected candidate with real provider; report surrogate vs observed best, held-out error and evaluation budget, no global guarantee. Failed evaluations not fabricated into targets.
- **Deliverables:** surrogate search adapter, acquisition and calibration report, F27 fixture.
- **Acceptance:** F27 expected improvement at zero variance equals max(best−mean,0) for minimization; nonnegative finite EI for normal cases; known quadratic run returns actual validated candidate, fixed predeclared budget; held-out evaluation disjoint; misleading surrogate optimum not accepted until real call. Missing dependency unavailable, no mandatory GPU.

#### K5 — Simulator studio and optional acceleration qualification
- **Depends on:** K1, K2, K3, K4, J5.
- **Requirements:** fidelity/evaluation provenance panel, actual sample and surrogate uncertainty views, callback capabilities and replay availability. Optional CPU/GPU batch provider only if justified by measured computational workload; GPU adapter must pass CPU parity with same inputs and tolerances, deterministic scope explicit. Document fallback and memory limits, no mandatory accelerator installation.
- **Deliverables:** K SDK/UI integration, synthetic provider gallery, CPU and optional GPU parity gates.
- **Acceptance:** trusted provider run through SDK and pre-registered GUI provider yields same result; unregistered import cannot execute; cache and derivative diagnostics visible; CPU baseline native qualification; GPU lane only if hardware/backend actually available, otherwise unverified optional and not advertised as measured. No synthetic simulator output labeled physical observation.

### Campaign L — Ecosystem interoperability, scalability and final advanced release

#### L1 — Neutral optimization service and sibling adapters
- **Depends on:** F5, G5, H5, I5, J5, K5.
- **Requirements:** inspect actual pinned versions of AetherGrid, MathStudio, Statistics, Control, Scholar and relevant consumer interfaces read-only; implement neutral exchange v1 and versioned SDK adapter fixtures, no private imports or sibling mutation. Map objective/constraint units, IDs, solver status/evidence and callback trust; explicit unsupported fields and round-trip loss report. Native parity conditional on accessible target contracts.
- **Deliverables:** integration adapters, compatibility matrix, pinned fixture/source manifests.
- **Acceptance:** standalone exchange round-trip F01/F11/F14; MathStudio trajectory and Scholar evidence packet validated against actual published schemas when available; Grid/Statistics/Control real adapter tests only after repository accessible; unavailable integrations marked UNVERIFIED, not simulated parity. No required sibling dependency; foreign executable metadata inert.

#### L2 — Large-scale and resumable experiment infrastructure
- **Depends on:** K3, I5, J5, L1.
- **Requirements:** bounded streaming sweep manifests and sparse models, resumable independent jobs by content hash, memory budgets and progress/event decimation; optional Arrow/Parquet interchange when licensed and tested, no server DB required. Stable deterministic seed mapping independent of scheduling, interrupted native solver run not falsely resumed from unsupported checkpoint. Explicit cold restart vs true provider checkpoint.
- **Deliverables:** large experiment runner, streaming export, resource and recovery tests.
- **Acceptance:** 1k small synthetic tasks with bounded concurrency, memory and deterministic result ordering; interruption/restart verifies completed hashes and repeats only uncommitted tasks; corrupt child result rejected; sparse model no accidental dense conversion; no hidden thread oversubscription. Measure actual memory and elapsed, not assume scalability.

#### L3 — Scientific benchmark laboratory and external baselines
- **Depends on:** F3, G5, H5, J5, K5, L2.
- **Requirements:** curated redistributable or user-provided benchmark sets (MIPLIB/CUTEst/COCO only with provenance and license verification), separate LP/MIP/NLP/MOO workloads, equal semantics/tolerances/budgets, predeclared seeds, direct provider baseline and optional independent solver. Performance profiles and failure rate; no unsupported novelty or SOTA claims. Retain raw data and manifests.
- **Deliverables:** benchmark suite, reproducible protocol, result artifacts and comparative report.
- **Acceptance:** ≥5 timings deterministic and ≥20 predeclared stochastic seeds where practical; timeout failures retained, common-cause roots declared; no tuning on held-out benchmark set without new split; validate objective/residual before comparison; report hardware, threads, versions, RSS, quality/time and uncertainty. Any speed claim limited to measured cases.

#### L4 — Advanced operations, documentation and assurance
- **Depends on:** L1, L2, L3, F4.
- **Requirements:** update schemas/migrations, capability extras, offline wheelhouse combinations, docs and examples for G–L; complete dependency/SBOM/license and threat model review, independent falsification of result claims and data exchange. Check portability of optional backends on native Windows/Ubuntu; unsupported provider combinations explicit rather than weakening baseline. Publish claim/evidence/limitations mapping.
- **Deliverables:** updated ops manuals, migration fixtures, advanced lockfiles, independent review ledger.
- **Acceptance:** old A–F projects open without semantic drift; all supported extra combos install and pass documented smoke; malformed exchange, huge sparse data, callback poisoning and status falsifiers blocked; no stale gates from predecessor commit. Missing native target or optional hardware recorded as scoped blocker, not green claim.

#### L5 — Advanced release qualification and successor handoff
- **Depends on:** L1, L2, L3, L4.
- **Requirements:** consolidate exact revision, full A–L regression and supported extra matrix, native/offline/browser/SDK/export qualification, audit 60 subcampaigns and all independent reference gates. Document genuine advanced capabilities vs optional unavailable integrations, measured performance and remaining scientific limitations. Preserve branch/ancestry/evidence and next steps; no tag/merge/release without authority.
- **Deliverables:** advanced qualification manifest, CI artifacts, changelog, replay archive and successor checkpoint.
- **Acceptance:** all applicable hard A–L requirements verified on exact candidate, no unexplained skipped gate; native sibling parity only for observed passing adapters; independent review confirms status/claim separation and no fabricated evidence; optional GPU unavailable scoped explicitly. If hard integration or platform missing, PARTIAL/BLOCKED not complete. Release claims match exact verified scope.

## 9. Reference solutions and executable evidence

### 9.1 Fixture registry (scientific expectations)

All rows define a mathematical reference separate from the future production solver. Fxx labels in this section denote fixture IDs, not campaign IDs (F1–F5). Use `reference/Fxx` filenames and test markers to prevent ambiguity. A–F requires F01–F16, later campaigns add F17–F27. For every fixture store source derivation, exact input, expected claim scope, tolerances, backend options and expected failure where applicable. Exact expressions use Fraction or integer arithmetic when practical. Decimal approximations are not claimed exact. Default objective tolerance on these well-scaled cases `atol=1e-8, rtol=1e-7`; vector tolerance 1e-7 unless stated; use independent feasibility checks and never require exact x if optimum nonunique. Reference script below is executable, but future production regression tests must exercise the actual application, not merely rerun SciPy directly.

| Fixture | Model / reference | Expected evidence |
|---|---|---|
| F01 | max 3x+2y, x+y≤4, x≤2, y≤3, x,y≥0. x=2,y=2, profit=10. Normalized min dual λ=(2,1,0), μ=0. From 2(x+y)+x≤10, upper bound exact. | Primal/dual stationarity, gap zero; capacity derivative +2 locally. |
| F02 | min x+2y, x+y=1, x≤−1, y free, no lower bound x. y=1−x≥2, f=2−x≥3, x=−1,y=2. Canonical ν=−2, μ_upper,x=1. | Correct free variable, equality multiplier and upper-bound sign. |
| F03 | min x subject x≤0, −x≤−1, x free. Add inequalities: 0≤−1. Farkas y=(1,1). | Backend infeasible_reported; exact synthetic contradiction witness independently checkable. |
| F04 | min −x, x≥0. Base x0=0, ray d=1. | Backend unbounded_reported; valid analytic recession direction, not provider ray claim. |
| F05 | max 3a+4b+5c, 2a+3b+4c≤5, a,b,c∈{0,1}. Enumeration best (1,1,0), value7. | Exact independent integer enumeration and original feasibility. |
| F06 | max x, 0≤x≤1.5, integer. Integer x=1; LP relaxed x=1.5. | Integer feasibility independent, relaxation upper bound 1.5, abs gap .5. |
| F07 | min (x−2)^2+1 on [−2,5]; x=2, value1. Companion endpoint case f=x on [0,2]. | Scalar best interior and exact boundary comparison. |
| F08 | Rosenbrock 100(y−x²)²+(1−x)², start (−1.2,1), analytic gradient (−400x(y−x²)+2(x−1),200(y−x²)). Unique global analytic minimizer (1,1), f=0. | BFGS fixture f≤1e-8, x distance ≤1e-4; analytic global fact not a general method guarantee. |
| F09 | min (x−3)² on [0,1], x=1, f=4, gradient −4. | Projected gradient zero, nonzero raw gradient; bound active. |
| F10 | min −x subject x²+y²≤1. x=1,y=0, f=−1, λ=1/2 for g=x²+y²−1. | Primal constraint, analytic global lower bound; local adapter only claims supported evidence. |
| F11 | min 0.5[(x−1)²+(y−2)²], x+y=1, free x,y. Q=I, c=(−1,−2), c0=2.5. x=0,y=1,f=1, equality ν=1. | Analytic KKT, strict convexity. |
| F12 | Q=diag(1,−1), quadratic convention; direction (0,1) has negative curvature. | Reject as convex QP; no PSD claim from symmetry. |
| F13 | 2D Rastrigin 20+Σ[x_i²−10cos(2πx_i)], box [−5.12,5.12]^2, seed42, population multiplier10, maxiter199, polish off, 1 worker. Each term ≥−10, global known x=0,f=0. | Best observed feasible f≤1, actual nfev≤4000; pinned deterministic fixture, not general success probability. |
| F14 | min (x,1−x), 0≤x≤1. Every x nondominated. Epsilon on second objective ε∈{0,.5,1}, minimizer x=1−ε. | Correct original objectives, endpoints/midpoint, sample-only coverage. |
| F15 | F01 with capacity in {1,2,3,4,5}. Max objective {3,6,8,10,12}. | Independent analytic piecewise optimum, status-aware sweep. |
| F16 | min x+y, x+y=1, x,y≥0. Entire line optimal f=1. | Compare objective and residual not unique vector. |
| F17 | min t, norm2((3,4))≤t. t=5; t=4.9 violates. | Analytic conic reference, later backend tests. |
| F18 | min ||x||₂², x1+x2=1. Cauchy-Schwarz gives ≥1/2, achieved (.5,.5). | Conic/QP analytic reference. |
| F19 | 3×3 assignment costs [[4,1,3],[2,0,5],[3,2,2]], bijective assignment, optimum 5. | Exhaustive six permutations independent oracle. |
| F20 | J1: M1 duration2→M2 duration1; J2: M2 duration2→M1 duration1. Both first ops [0,2), both second [2,3). Each job length3 lower bound. | Makespan3, exact half-open verifier and precedence. |
| F21 | q≥0, demand 3 with p=3/4, 7 with p=1/4; min 0.5q+E max(D−q,0). Slope −.5 below 3, +.25 between 3 and7, +.5 above. | Unique q=3, value 2.5; exact piecewise proof plus integer grid oracle. |
| F22 | min max(x,2−x), x∈[0,2]; max≥mean=1, equality x=1. | Robust finite scenario optimum 1, no population claim. |
| F23 | Losses {0,10,20}, p={.5,.3,.2}, α=.75. Upper tail weight .25 includes all 20 mass .2 plus .05 of 10. | CVaR=18, breakpoint oracle correct for atoms. |
| F24 | 2D minimization points (1,3),(2,2),(3,1), worse reference (4,4). Disjoint strips area 1+2+3=6. | Hypervolume invariance under duplicate and dominated additions. |
| F25 | ZDT1 n≥2, x=(.25,0,...,0), g=1, f=(.25,.5). For normalized reference (1.1,1.1), continuous analytic front HV = integral from 0 to1 of (.1+sqrt(x)) dx + .1*1.1 = .8766666667. | Model reference and advanced approximate coverage target; compare with same worse reference, no exact global claim. |
| F26 | f=.5 x^T diag(2,4)x, x=(1,2), d=(.5,−1); directional derivative d^TQx=−7. | Analytic vs finite difference and AD when available. |
| F27 | Minimization EI with best=3 and zero predictive variance. μ=2→EI=1, μ=4→EI=0. | Degenerate Gaussian acquisition analytic branch. |

Additional adversarial fixtures: maximize with negative objective and offset (bound order must reverse correctly); constant objective with feasible polytope; free variable default trap; zero-width and contradictory bound; integer values close to integrality tolerance; row normalization with scale 1e−9 and 1e9; large opposing coefficients (no unsupported certificate); QP asymmetry; zero gradient at saddle f=x²−y²; singular equality gradient; empty feasible Pareto archive; different objectives in incompatible units; unsupported nondominated point set {(0,2),(1,1.5),(2,0)} where middle not optimal under nonnegative weighted sum except all-zero weights disallowed. Regression for provider result success but original violation, infeasible report with spurious x, cancellation after terminal commit, malformed trace and corrupted cached model. Each must have explicit expected state, never rely on exceptions alone.

### 9.2 Executed reference harness

The following script was executed in the specification environment (Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0). This is not the proposed supported runtime matrix; it tests reference arithmetic and direct provider calls only. It returned 27/27 groups PASS. No CVXPY, OR-Tools, pymoo, direct highspy or application adapter executed in this session. Analytic/exhaustive checks for advanced methods validate the stated expected outcomes, not those provider implementations. Copy to `tests/reference/reference_arithmetic.py` or use as independent fixture generator; run `python tests/reference/reference_arithmetic.py` in a compatible environment. Do not copy direct SciPy status as the only oracle for production adapter.

```python
import sys, math, itertools
from fractions import Fraction as F
import numpy as np
import scipy
from scipy.optimize import linprog, milp, Bounds, LinearConstraint, minimize, minimize_scalar, differential_evolution
checks=[]
def check(id,description,condition):
    assert bool(condition), (id,description)
    checks.append((id,description))
A=np.array([[1.,1.],[1,0],[0,1]])
b=np.array([4.,2.,3.]); c=np.array([-3.,-2.])
r=linprog(c,A_ub=A,b_ub=b,bounds=[(0,None)]*2,method='highs')
lam=-r.ineqlin.marginals; ml=r.lower.marginals
check('F01','production LP primal and analytic dual',r.success and np.allclose(r.x,[2,2]) and abs(r.fun+10)<1e-8 and np.allclose(lam,[2,1,0]) and np.allclose(c+A.T@lam-ml,0) and abs(-b@lam-r.fun)<1e-8)
r=linprog([1,2],A_eq=[[1,1]],b_eq=[1],bounds=[(None,-1),(None,None)],method='highs')
nu=-r.eqlin.marginals; mu=-r.upper.marginals
check('F02','free variable and equality dual',r.success and np.allclose(r.x,[-1,2]) and abs(r.fun-3)<1e-8 and np.allclose(np.array([1,2])+nu[0]+mu,0) and abs(-nu[0]+mu[0]-3)<1e-8)
r=linprog([1],A_ub=[[1],[-1]],b_ub=[0,-1],bounds=[(None,None)],method='highs')
check('F03','infeasible LP, independent Farkas witness',r.status==2 and (1-1==0) and 0-1<0)
r=linprog([-1],bounds=[(0,None)],method='highs')
check('F04','unbounded LP and valid base/ray',r.status==3 and 0>=0 and 1>=0 and -1<0)
w=np.array([2,3,4]); v=np.array([3,4,5]); best=max(sum(int(a)*int(b) for a,b in zip(v,x)) for x in itertools.product([0,1],repeat=3) if w@x<=5)
r=milp(-v,integrality=np.ones(3),bounds=Bounds(0,1),constraints=LinearConstraint(w[None,:],-np.inf,5))
check('F05','knapsack vs exhaustive enumeration',best==7 and r.success and abs(r.fun+best)<1e-8 and w@r.x<=5+1e-8)
r=milp([-1],integrality=[1],bounds=Bounds(0,1.5)); q=linprog([-1],bounds=[(0,1.5)],method='highs')
check('F06','integrality gap',r.success and q.success and abs(r.x[0]-1)<1e-8 and abs(q.x[0]-1.5)<1e-8)
r=minimize_scalar(lambda x:(x-2)**2+1,bounds=(-2,5),method='bounded')
check('F07','bounded scalar',r.success and abs(r.x-2)<1e-5 and abs(r.fun-1)<1e-8)
f=lambda x:100*(x[1]-x[0]**2)**2+(1-x[0])**2
j=lambda x:np.array([-400*x[0]*(x[1]-x[0]**2)+2*(x[0]-1),200*(x[1]-x[0]**2)])
r=minimize(f,[-1.2,1],jac=j,method='BFGS')
check('F08','Rosenbrock analytic gradient',r.fun<1e-8 and np.linalg.norm(r.x-[1,1])<1e-4)
r=minimize(lambda x:(x[0]-3)**2,[0.5],jac=lambda x:2*(x-3),bounds=[(0,1)],method='L-BFGS-B')
check('F09','bound projected gradient',r.success and abs(r.x[0]-1)<1e-8 and abs(r.x[0]-np.clip(r.x[0]-2*(r.x[0]-3),0,1))<1e-8 and abs(2*(r.x[0]-3))>1)
r=minimize(lambda x:-x[0],[0.,0.],jac=lambda x:np.array([-1.,0.]),constraints=[{'type':'ineq','fun':lambda x:1-x@x,'jac':lambda x:-2*x}],method='SLSQP',options={'ftol':1e-12})
check('F10','unit disk linear objective',r.success and np.allclose(r.x,[1,0],atol=1e-7) and abs(r.fun+1)<1e-8)
target=np.array([1.,2.]); qf=lambda x:.5*np.sum((x-target)**2)
r=minimize(qf,[.5,.5],jac=lambda x:x-target,constraints=[{'type':'eq','fun':lambda x:x.sum()-1,'jac':lambda x:np.ones(2)}],method='SLSQP',options={'ftol':1e-12})
check('F11','QP analytic KKT',r.success and np.allclose(r.x,[0,1],atol=1e-7) and abs(r.fun-1)<1e-8 and np.allclose(r.x-target+1,0))
check('F12','indefinite QP witness',np.linalg.eigvalsh(np.diag([1.,-1.]))[0]==-1)
f=lambda x:20+sum(x*x-10*np.cos(2*np.pi*x))
r=differential_evolution(f,[(-5.12,5.12)]*2,rng=np.random.default_rng(42),popsize=10,maxiter=199,polish=False,workers=1)
check('F13','seeded DE Rastrigin, budget <=4000',r.fun<=1 and r.nfev<=4000 and np.all(np.abs(r.x)<=5.12))
for eps in [0,.5,1]:
    r=linprog([1],A_ub=[[-1]],b_ub=[eps-1],bounds=[(0,1)],method='highs')
    assert r.success and abs(r.x[0]-(1-eps))<1e-8
check('F14','epsilon trade-off',True)
vals=[]
for cap in [1,2,3,4,5]:
    r=linprog(c,A_ub=A,b_ub=[cap,2,3],bounds=[(0,None)]*2,method='highs'); vals.append(-r.fun)
check('F15','capacity sweep',np.allclose(vals,[3,6,8,10,12]))
r=linprog([1,1],A_eq=[[1,1]],b_eq=[1],bounds=[(0,None)]*2,method='highs')
check('F16','nonunique optimum objective not vector',r.success and abs(r.fun-1)<1e-8 and abs(r.x.sum()-1)<1e-8)
check('F17','SOC norm analytic',math.hypot(3,4)==5 and math.hypot(3,4)>4.9)
check('F18','least norm equality analytic',F(1,2)**2+F(1,2)**2==F(1,2))
C=[[4,1,3],[2,0,5],[3,2,2]]
check('F19','assignment exhaustive permutations',min(sum(C[i][p[i]] for i in range(3)) for p in itertools.permutations(range(3)))==5)
ops=[('J1','M1',0,2),('J1','M2',2,3),('J2','M2',0,2),('J2','M1',2,3)]
check('F20','job shop feasible schedule and lower bound',max(o[3] for o in ops)==3 and all(sum(o[3]-o[2] for o in ops if o[0]==job)==3 for job in ['J1','J2']) and all(a[3]<=b[2] for m in ['M1','M2'] for a,b in zip(sorted([o for o in ops if o[1]==m],key=lambda o:o[2]),sorted([o for o in ops if o[1]==m],key=lambda o:o[2])[1:])) and ops[0][3]<=ops[1][2] and ops[2][3]<=ops[3][2])
loss=lambda q:F(q,2)+F(3,4)*max(3-q,0)+F(1,4)*max(7-q,0)
check('F21','newsvendor exact enumeration',min((loss(q),q) for q in range(8))==(F(5,2),3))
check('F22','minmax analytic grid',min((max(q,2-q),q) for q in [F(i,10) for i in range(21)])==(1,1))
losses=[0,10,20]; probs=[F(1,2),F(3,10),F(1,5)]
cvar=lambda t:t+sum(p*max(z-t,0) for z,p in zip(losses,probs))/F(1,4)
check('F23','weighted CVaR via exact breakpoint enumeration',min(cvar(t) for t in losses)==18)
pts=[(1,3),(2,2),(3,1)]; cells=sum(any(x>=a and y>=b for a,b in pts) for x in range(4) for y in range(4))
check('F24','hypervolume independent cell count',cells==6)
x=np.array([.25,0,0]); g=1+9*np.mean(x[1:]); z2=g*(1-math.sqrt(x[0]/g))
check('F25','ZDT1 front point',g==1 and z2==.5)
x=np.array([1.,2.]); d=np.array([.5,-1.]); Q=np.diag([2.,4.]); fun=lambda v:.5*v@Q@v
fd=(fun(x+1e-5*d)-fun(x-1e-5*d))/(2e-5)
check('F26','directional derivative',abs(fd-d@Q@x)<1e-8 and abs(d@Q@x+7)<1e-12)
check('F27','expected improvement zero variance',max(3-2,0)==1 and max(3-4,0)==0)
print('Python',sys.version.split()[0], 'NumPy',np.__version__,'SciPy',scipy.__version__)
for i,t in checks: print(i,'PASS',t)
print(f'{len(checks)}/27 reference groups passed; provider adapters/application NOT tested')
```

Observed output:

```text
Python 3.13.5 NumPy 2.3.5 SciPy 1.17.0
F01 PASS production LP primal and analytic dual
F02 PASS free variable and equality dual
F03 PASS infeasible LP, independent Farkas witness
F04 PASS unbounded LP and valid base/ray
F05 PASS knapsack vs exhaustive enumeration
F06 PASS integrality gap
F07 PASS bounded scalar
F08 PASS Rosenbrock analytic gradient
F09 PASS bound projected gradient
F10 PASS unit disk linear objective
F11 PASS QP analytic KKT
F12 PASS indefinite QP witness
F13 PASS seeded DE Rastrigin, budget <=4000
F14 PASS epsilon trade-off
F15 PASS capacity sweep
F16 PASS nonunique optimum objective not vector
F17 PASS SOC norm analytic
F18 PASS least norm equality analytic
F19 PASS assignment exhaustive permutations
F20 PASS job shop feasible schedule and lower bound
F21 PASS newsvendor exact enumeration
F22 PASS minmax analytic grid
F23 PASS weighted CVaR via exact breakpoint enumeration
F24 PASS hypervolume independent cell count
F25 PASS ZDT1 front point
F26 PASS directional derivative
F27 PASS expected improvement zero variance
27/27 reference groups passed; provider adapters/application NOT tested
```

## 10. Verification, performance and release evidence

### 10.1 Gate hierarchy and independent evidence

Maintain requirement ledger with `id, source, criticality, owner, acceptance, dependencies, state, evidence_refs, scope, limitations`. Initial hard gates are open pending implementation. Evidence states VERIFIED, PARTIAL, UNVERIFIED, FAILED, N/A (with rationale); user explicitly accepted deviation is distinct, not VERIFIED. Gate results tied to exact tree/commit, lockfile hashes, OS/Python, command, exit, test counts and artifact hash. A test file existing is not evidence that it passed. A prior CI badge is not evidence on new branch. Record exact failed case, expected/observed, command, minimal reproducer and repair. Repair earliest invalidated phase, rerun descendants and independent oracle, do not repeat same failing action unchanged. No merge/deploy/tag authority implied. Implementation workflow can use scoped unit/reference tests on each subcampaign and cumulative smoke per campaign, then full matrix at F5 and L5. Required cross-platform failure never ignored. A–F shared budget accountant lands D1; C1–C5 can use adapter-local accounting initially but D1/D5 must replace or reconcile it and rerun C scientific tests. E5 must not depend on advanced extras.

Independent verification classes: exact rational/analytic derivations (LP dual, quadratic KKT, finite scenarios), exhaustive tiny discrete enumeration, metamorphic property tests (row permutations, objective constant/sign, scaling, constraint redundancy under correct assumptions), independent reevaluation of original model, direct provider comparison under same semantics (integration parity, not independent solver), different solver family where available (record dependencies and shared preprocessing), adversarial injected outputs and historical regression. Numerical certificate requires its actual proof conditions, not agreement between two providers. No claiming independent agents or external runtime unless observed; use separate verifier code/path and explicit common-cause analysis. Human review of mathematical and scientific claims still necessary before real research publication.

CI proposed: core test matrix `ubuntu-latest` and `windows-latest` × Python 3.11/3.12 with locked versions; Python version availability confirmed at implementation. Fast lane lint/type/schema/unit/reference/property, separate platform installed-wheel smoke, browser Playwright with actual packaged assets, offline network-denied execution after dependencies installed, optional FFmpeg lane with installed trusted executable and no-FFmpeg fallback lane. Cross-platform job lifecycle/cancellation, Unicode paths, recovery and sparse memory tests. Advanced separate extras G/H/J/K with install/import/method qualification, I no mandatory new solver unless G3 required; avoid all-extra combinatorial explosion by defining supported combinations, test all supported combinations and conflict reports. No skip of core tests because optional dependency absent; optional tests explicit skip reason and no qualified feature claim when untested. GPU optional, real hardware required for any parity/speed claim; missing GPU not initial release blocker. Full CI at final integrated revisions. Record artifacts actual browser screenshots, sample figures, dataset and MP4/frames; no synthetic image marketed as screenshot. CI timeout realistic, cancellation evidence scoped, no masking failures with `continue-on-error` on hard gates.

### 10.2 Benchmark protocol and proposed targets

Targets are engineering budgets, unmeasured here; confirm on declared reference machine (suggest 4 physical CPU cores/8 GB RAM, no GPU; report actual CPU, OS, RAM, thermal/power configuration, BLAS/provider threads, Python/versions, lock and commit). Do not assert cross-machine speed ratio. Workload generator seeded and immutable, fixtures correctness independently established before timing. Use monotonic wall and process CPU time, peak RSS (platform-specific method documented), cold import/start separately from warm solver, serialization/render separately. Record actual objective/constraint/Jac calls, native nodes/iterations only if available, incumbent/bound/gap and failures. Compare direct SciPy provider call with same model, options, tolerances, threads, budget and identical transformation cost accounting; application overhead and solver time distinct. Never compare heuristic quality to exact solver time without equal target semantics. Random runs use predeclared seeds, report all including timeout and infeasible. At least five repeats for deterministic workloads after warmup, ≥20 seeds in advanced stochastic comparisons; report median, p95 with sample count, dispersion and failures, no p95 precision claim from tiny sample. No cherry picking. Use fixed reference HV and target attainment/censored failure metrics for stochastic methods; no average over only successful runs. Benchmark input license/provenance mandatory, do not redistribute restricted CUTEst/MIPLIB assets without checking. Use synthetic cases default.

| Workload | Proposed budget, not measured | Correctness gate |
|---|---|---|
| Validate dense LP n=100,m=200 | ≤0.5 s warm, ≤128 MB incremental | Canonical shape/hash and original coefficient parity |
| Sparse LP n=10k,m=5k, nnz≤100k constructed feasible | ≤15 s warm target, ≤512 MB incremental | Known witness, primal feasibility and verified objective/bound as applicable; no dense allocation |
| Binary knapsack n=100 fixed seed | ≤10 s budget, not guarantee optimum | Incumbent checked, gap/status preserved; compare dynamic programming oracle if integer capacity bounded |
| 2D Rosenbrock / F10 | ≤2 s warm per run | Analytic reference and residuals |
| DE F13 | ≤5 s target, ≤4000 evaluations | Feasible f≤1 on pinned fixture, actual calls |
| Sweep 25 small LPs | ≤15 s target | Every child status/hash and analytic values |
| UI initial render and model edit | ≤2 s cold local load; ≤150 ms typical input response | Actual browser test, no solver on UI thread |
| Landscape 200×200, SVG/PNG | ≤3 s each target | Data bounds, invalid masks, units, nonblank and semantic checks |
| 180 frame 720p MP4 | ≤90 s target CPU, ≤1 GB peak | Real frame count/duration and observed event mapping |
| L large sweep 1k tiny LPs | ≤120 s target; bounded RSS ≤1 GB | Reproducible task ordering, interruption/resume and correct results |

If target fails, isolate adapter, provider, rendering, I/O or startup contribution. Optimize only with evidence, preserve correctness and budgets. If target is a required agreed gate and cannot be met, hold qualification; optional stretch target miss reported. Distinguish runtime budget enforced by worker from benchmark target. LP/MIP worst-case time can be exponential for MIP, no universal solve time. Report no claims of SOTA, commercial readiness, or superiority from this design.

### 10.3 Falsification matrix

| Attack | Expected disposition / future evidence |
|---|---|
| Provider returns success with x outside original row, rounded integer | Candidate infeasible/invalid, claim none; recheck independent original evaluator. |
| Max objective sign/offset error, invalid dual/gap | Certificate downgraded; F01/F02 and min/max metamorphic tests. |
| Stationary saddle, nonconvex objective, DCP rejected syntax | No local/global minimum claim without conditions; diagnostic scope. |
| Missing solver or unavailable callback | Typed unsupported/backend_unavailable, historical run still viewable. |
| Infeasible and unbounded conflated | Separate raw/report states; witness only if validated. |
| Numeric overflow, ill-conditioning, extreme scales | Reject invalid arithmetic, warn unresolved certificate; no tolerance relaxation. |
| Trace fabricated, decimated events missing, population unavailable | Distinct event types, gaps disclosed; no fabricated simplex or population. |
| Model change while job runs | Run bound to immutable original revision; UI stale marker. |
| Cancellation/timeout races, worker crash | Exactly one terminal commit; flushed evidence only, no orphan. |
| Path/zip traversal, AST injection, malicious callback string | Reject before I/O/compute; no arbitrary execution. |
| Seed reuse, held-out leakage, cached stochastic loss | Explicit streams, disjoint IDs, no unsafe cache. |
| Hypervolume reference shift, filtered failures | Reject invalid comparison, retain failures, compare same reference/scale. |
| Native Windows path, optional extra absent, no FFmpeg | Native installed smoke; real frames and explicit capabilities. |
| CI evidence on old revision, missing platform | UNVERIFIED or PARTIAL, never qualify. |

## 11. Installation, licensing and operational runbook

Implementation scripts use the selected supported Python interpreter (check version before creating `.venv`), install locked runtime wheel requirements with verified hashes, then package wheel or documented editable development install. Don't combine editable local package with hashed index requirements in one command if pip cannot verify; install dependencies from platform lock first, then `pip install --no-deps .` or wheel. `install.ps1` PowerShell supports explicit Python path or `py -3.11`/`-3.12`, checks exit codes, uses `Join-Path`, no permanent execution policy change. `install.sh` bash `set -euo pipefail`, resolve checkout path, quote, check `python3` version and venv availability. Repeated install verifies current env or upgrades under explicit flag; don't delete user env on failure. Native Linux `python3-venv` as documented prerequisite; FFmpeg optional. No privileged installs in script. Wrapper scripts use venv executable explicitly, propagate exit status. Core should run from installed package without source tree; no network after install.

```powershell
git clone https://github.com/SaridakisStamatisChristos/AetherOptimization.git
cd AetherOptimization
powershell -ExecutionPolicy Bypass -File .\install.ps1
.\aetheropt.ps1 doctor
.\aetheropt.ps1 examples copy production-lp examples-local\production-lp.json
.\aetheropt.ps1 solve examples-local\production-lp.json --output runs\first
.\aetheropt.ps1 serve
```

```bash
git clone https://github.com/SaridakisStamatisChristos/AetherOptimization.git
cd AetherOptimization
bash install.sh
bash aetheropt.sh doctor
bash aetheropt.sh examples copy production-lp examples-local/production-lp.json
bash aetheropt.sh solve examples-local/production-lp.json --output runs/first
bash aetheropt.sh serve
```

Doctor: runtime/version/platform, package paths, core provider versions/capabilities, optional extras absent/present, FFmpeg/ffprobe discovered and version, storage writeability only for chosen data path, loopback port availability, thread env, deterministic mode, schema versions. No network by default. Offline wheelhouse prep on matching target OS/Python ABI via pinned lock (`pip download --require-hashes -r locks/<platform>.txt -d wheelhouse` or equivalent verified workflow), include application wheel and build requirements if source install needed; offline install `pip install --no-index --find-links wheelhouse --require-hashes -r ...` then installed app wheel `--no-deps`. Document actual lock paths. Verify hashes before install, no arbitrary wheel URL from project. If unsupported platform or wheel missing, actionable error, no fallback cloud. FFmpeg trusted external executable with license obligations based on actual distribution; don't bundle unreviewed codecs. Offline packaging doesn't mean no initial dependency acquisition.

License policy: preserve existing repository license if present; if new/empty and user hasn't selected license, do not silently assign a proprietary or open-source grant; record decision pending user for redistribution, implementation may proceed under owner control. Evaluate actual version metadata, licenses of bundled native libraries, transitive runtime/dev/optional providers, fonts/assets and example data. NumPy/SciPy/HiGHS typically permissive upstream but exact distribution license and notices verified from pinned artifacts; CVXPY/OR-Tools/pymoo optional have their own transitive native components. SCIP distribution may bundle third-party obligations; no adoption on reputation alone. FFmpeg build configuration changes licensing. No copying JASP/jamovi/MATLAB UI/assets. Third-party notices list name, version, source URL, SPDX/license text and modifications; SBOM SPDX/CycloneDX, wheel hashes and provenance, reproducible lock per platform. Development tools separate from distributed runtime. Benchmark dataset license and data source documented; synthetic datasets generated under project terms, never misrepresented as measured. No telemetry or external API calls. Threat model local untrusted project and browser origin, local OS user trust, malicious inputs, resource exhaustion, archive paths and executable providers. Enterprise auth/distributed infrastructure N/A because no remote/multi-user service. No auto update or cloud backup. Backups portable project copy, verify manifest; recover via explicit command, preserve original corrupted files.

## 12. Complete repository agent instructions

Use the following as complete initial `AGENTS.md` unless existing instructions contain compatible stronger constraints. Reconcile existing instructions, never overwrite silently. `CLAUDE.md` follows. Both describe the same contract; the handoff is authoritative for campaign scope, not permission to exceed user authority.

### AGENTS.md

```markdown
# AetherOptimization agent instructions

## Mission and authority
Build a local-first CPU-capable scientific optimization workbench and reusable SDK. Read the Master Implementation Handoff, current requirement ledger, actual repo instructions, current branch/head, CI and dependency locks before editing. A–F initial release; G–L only when requested. Preserve existing behavior and license. Never modify sibling repositories, merge, publish, tag, deploy or change credentials without explicit authority. Do not invent a clean repo or prior success. Record actual head and dirty state; do not discard user changes.

## Scientific invariants
Original model is authoritative: explicit objective sense/constant, variable domain/bounds, row direction/scale, parameter values and revision. No implicit nonnegative bounds, constraint dropping, penalty relaxation, integer rounding, tolerance loosening or silent model rewrite. Validate all returned candidates in original units and coordinates. Separate termination, candidate feasibility and optimality claim. Provider success is not a certificate. Infeasible/unbounded reported vs independently witnessed distinct. Numerical KKT requires conditions and evidence; nonconvex stationarity does not prove a minimum. Unknown counts/gaps/candidates are null with reason, never zero or fabricated. Preserve seed/stream, actual calls, budget, trace event semantics, failed runs, dependency versions and provenance. Multiobjective front is relative to observed archive unless proven otherwise. No hidden benchmark tuning or SOTA claims.

## Architecture
Python src layout; core/model/verifier independent of UI and optional solvers. SciPy/HiGHS reference CPU path. Reuse mature providers, public APIs only, optional extras lazy and explicitly discovered. No paid API, mandatory cloud/GPU/Blender/Node, telemetry or arbitrary executable projects. Browser loopback only, static assets packaged. Spawn-safe worker and bounded resources; cancellation and errors preserve actual evidence. Immutable projects/run hashes and safe paths; atomic publish. Trusted SDK callback registration only, never deserialize code. No sibling private imports; neutral exchange before actual native adapter verification.

## Implementation process
Use campaign dependency graph. Each subcampaign has requirements, concrete deliverables and measurable acceptance. Keep narrow changes and evidence/requirements.json, evidence/gates.json; record command, tree/commit, environment, exit, counts, output artifact/hash and limitations. Before coding map requirements to files and gates. Test actual production API/CLI, not just direct providers. Use scoped tests while developing, cumulative smoke and full final integrated CI. If a gate fails, preserve minimal reproducer, diagnose earliest invalid phase, repair affected surfaces, rerun descendants and independent reference checks. Never skip or weaken gates to obtain green. Do not call an absent tool or unavailable CI PASS. Three same-cause failed repairs without new evidence: mark blocker, change premise or escalate. No unrelated refactors.

## Tests and verification
Analytic, exact integer/Fraction, exhaustive small oracles, original-model reevaluation, metamorphic/property tests, malicious inputs, provider-status injection, resource/cancellation and portability. Shared provider or parser is common-cause evidence; do not count as independent. Test objective sign/offset, free variables, equality signs, PSD/indefinite, infeasible/unbounded, false success, integer gaps, projected gradients, nonconvex and Pareto edge cases. Verify UI/SDK/CLI parity and actual exports; no fake animations or screenshots. Benchmark same semantics/options/budget and retain failures, raw results and hardware. No claims beyond measured evidence.

## Operations and completion
Install native Windows and Ubuntu with locked dependencies, offline wheelhouse, optional FFmpeg frames fallback. Check actual package/lock/licenses/SBOM, assets and data provenance. Run installed wheel in isolated directory, native OS matrix, browser and offline smoke, full F5/L5 only when integrated. Document supported and unsupported features. States VERIFIED/PARTIAL/UNVERIFIED/FAILED/N/A with rationale. Hard gates close only with actual evidence or explicit accepted deviation (not VERIFIED). Report blockers, decisions, changed files, exact tests/CI and revision, remaining requirements and next dependency-ready work. Do not declare v1.0 or advanced release until all scoped hard gates met.
```

### CLAUDE.md

```markdown
# AetherOptimization execution guide

Read AGENTS.md, Master Implementation Handoff, current repo and evidence ledger. AGENTS.md scientific and authority rules are mandatory. Do not reread unrelated long history if causal checkpoint and actual branch evidence suffice. Reconcile current head and superseded decisions; never resurrect stale green gates. Work forward from dependency-ready campaign IDs; use core-code-first design. Maintain compact progress checkpoint at campaign boundary: target repo, branch/head, completed/open IDs, changed files, actual commands/results, blockers and next action.

Use SciPy/HiGHS and NumPy for A–F; no custom solver clone. G–L only after initial gates and explicit request. Preserve canonical model, original feasibility, status/claim separation, actual traces, budgets and seed lineage. Do not interpret solver success as mathematical proof. No guessed sibling API or arbitrary project code. Validate model/units, exact integer where declared, and original residuals; independent reference fixtures from handoff. No unsupported readiness, performance or SOTA claims. No placeholders in released feature scope. No paid/cloud/GPU requirement. Native Windows and Ubuntu and installed-package tests mandatory.

Plan narrow file batches and acceptance tests; implement real functionality, verify actual public path; adversarial review then selective repair/reverify. Use scoped CI during development; complete matrix on exact integrated revision at F5/L5. Preserve failed attempts and evidence. Never fabricate output, skip hard gates, silently alter tolerances or re-label failed scope complete. Do not merge/tag/publish without user authority. Deliver concise final report of verified claims, actual tests, unresolved blockers and next dependency-ready subcampaigns.
```

## 13. Implementation and expansion session prompts

### Initial execution prompt

```text
Execute the attached AetherOptimization Master Implementation Handoff end to end.
Activate Trillion Protocol.
Use UCS-Pro R7, Trillion Developer++, Algorithm Foundry, Cognitive Expansion Operator v2.0, OmO Controller, Aether Synthesis, Adversarial Reviewer, Assurance Kernel and any other relevant available skills.
Target repository: https://github.com/SaridakisStamatisChristos/AetherOptimization
Inspect the actual repository, current branch, existing code, instructions and CI. Implement Campaigns A–F, all 30 subcampaigns A1–F5, in full. Follow core-code-first. Reuse mature SciPy/HiGHS numerical providers; build a genuinely usable local-first, offline, CPU-capable optimization workstation and reusable SDK with native Windows/Ubuntu support, scientific figures and real animations. Preserve objective sense/constant, original-model feasibility, integer/constraint/dual/gap semantics, actual trace and seed/budget contracts. Separate solver termination, candidate feasibility and optimality evidence. Do not claim global optimum from heuristic or local solver output. Execute independent analytic and exhaustive reference fixtures, property/adversarial/regression tests and actual CLI/SDK/UI parity. Maintain requirement and evidence ledger. Use scoped verification during development and reserve full matrix for final integrated qualification and needed native checks. No placeholders, fabricated benchmarks, superficial functionality or weakened gates. Make autonomous engineering decisions within scope; preserve existing licenses and repository work. No sibling repository changes. Report exact revision, actual tests/CI, blockers and decisions. Qualify v1.0 only after all hard A–F gates pass. Preserve G–L as subsequent expansions.
```

### Subsequent expansion prompt

```text
Continue AetherOptimization from the attached Master Implementation Handoff and actual current repository state. Activate Trillion Protocol; use UCS-Pro R7, Trillion Developer++, Algorithm Foundry, Cognitive Expansion Operator v2.0, OmO Controller, Aether Synthesis, Adversarial Reviewer, Assurance Kernel and relevant skills. Target https://github.com/SaridakisStamatisChristos/AetherOptimization. Inspect actual branch/head, previous campaign evidence, CI and current implementation; reconcile ancestry and any superseded decisions. Verify initial A–F baseline before opening G–L. Execute the requested advanced campaigns in dependency order, all five subcampaigns per selected campaign; do not silently skip cross-campaign prerequisites. Reuse mature CVXPY/OSQP/Clarabel, OR-Tools, pymoo and trusted provider adapters only as scoped. Preserve initial contracts, optional dependencies and CPU baseline, native Windows/Ubuntu, actual scientific evidence and backwards-compatible projects. Independent mathematical/algorithmic reference tests, adversarial falsification, property/regression, SDK/CLI/UI parity and measured benchmarking. No fabricated global/Pareto/robustness claims, no data leakage, no unobserved sibling compatibility. Read-only inspect integration targets; no modifications there. Scoped verification during development, full applicable integrated matrix at L5. Record exact revisions, tested capabilities, remaining blockers, evidence and next action. Do not declare complete or merge without authority.
```

## 14. Requirement mapping, assumptions and closure policy

| Requirement family | Campaign ownership | Evidence required |
|---|---|---|
| Product vision, non-goals, local CPU/offline | A1, D5, E1, F2, F4, F5 | Installed app, network-denied smoke, no prohibited dependencies |
| Canonical model, numerical and scientific contracts | A2–A4, B1–B4, C1–C5, D1–D4, F1 | Original evaluator, analytic/exhaustive/property/adversarial checks |
| CLI, SDK, project schema, APIs | A5, D5, E1, E5, F2 | Installed public interfaces and round-trip |
| Visualization, editable experiments and export | B5, D4, E2–E5, F5 | Actual editable gallery, browser capture and validated output artifacts |
| Windows/Ubuntu, installation, license/provenance | F2, F4, F5, L4/L5 | Native lock/install matrix, SBOM, notices, actual CI |
| Performance targets, honest methodology | F3, L2, L3 | Measured results, correctness and baseline parity |
| Advanced convex/discrete/stochastic/evolutionary | G1–G5, H1–H5, I1–I5, J1–J5 | Actual optional backends, independent reference and UI/CLI/SDK parity |
| Trusted simulator/derivatives/surrogate, optional GPU | K1–K5 | CPU parity, actual optional acceleration evidence when available |
| Ecosystem service, nonduplication and compatibility | A1, D5, E5, L1, L4 | Neutral fixture now, real native adapter at pinned target when accessible |
| Expanded release, complete 60 campaign closure | L5 | Full applicable CI and evidence bound to exact revision |

Assumptions/decisions: Python 3.11/3.12 and browser workbench selected to match observed MathStudio ecosystem; target existing stack may require reconciliation (A1). SciPy/HiGHS baseline, CVXPY/OR-Tools/pymoo deferred to avoid initial dependency and complexity burden. Initial QP limited to small smooth affine-constrained model, not universal conic solver. Neutral exchange is proposed, not observed sibling API. User did not choose license, port, specific UI toolkit, numeric tolerance defaults or benchmark hardware; selected reversible defaults documented here, license decision reserved. Core proof/certificate scope numerical not exact unless independently exact witness; no real-world decision validation. Target repository access 404 blocks exact code/branch inspection, not design; implementation must inspect actual target before mutation. Neighbor repos unavailable scope noted in §2. No external OmO runtime exposed; planning used native bounded fallback and requested skills as methodological guidance, not actual spawned independent agents. No remote writes. No CI or full app implementation in this session. Advanced provider tests future; exact reference fixture arithmetic executed. Two-day sprint aspiration not guarantee.

## 15. Specification audit and progress checkpoint

Executed structural checks on the delivered Markdown: exactly 60 unique ordered campaign IDs A1–L5; five in each campaign; four nonempty labeled contract fields for each; 177 direct dependency edges, all referencing earlier valid IDs, hence acyclic; F5 transitively covers all preceding 29 initial packages, L5 covers all preceding 59 packages; 27 unique reference registry IDs with 27 executed reference PASS lines; paired code fences and both repository agent instructions present. The checker validates structure and dependency closure, not future implementation. Manual consistency pass addressed objective sign/offset, equality dual sign, integer rounding, QP half factor, discrete CVaR atoms, Pareto reference coverage and fixture budget. Reference script execution is observed direct arithmetic/provider behavior only. All application, UI, native Windows/Ubuntu, optional solver, CI and performance gates remain UNVERIFIED pending implementation. No remote writes. No real external OmO worker runtime was available.

Wave III handoffs delivered after this file: 2/10, 120/600 subcampaigns specified. Prior waves as user reported: 13/13, 780 subcampaigns. Total: 15/23 handoffs, 900/1380 subcampaigns specified. Next: AetherGraph.
