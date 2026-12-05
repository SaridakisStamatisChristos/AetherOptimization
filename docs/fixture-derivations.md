# Initial scientific fixture references

These are independent reference expectations from the master handoff, not claims about arbitrary provider output. Solver status, feasibility and evidence remain distinct. Nonunique solutions are judged by the objective and original constraints.

| Fixture | Independent reference / interpretation |
|---|---|
| F01 | Intersect the active capacity rows at (2,2); objective 10. Normalized minimization dual multipliers (2,1,0) give the matching bound. |
| F02 | Free-variable linear problem: optimum 3, with a negative coordinate; original bounds/equality and dual signs matter. |
| F03 | Inconsistent linear constraints; reported infeasibility is not a fabricated primal point. |
| F04 | Unbounded linear objective; no finite optimum asserted. |
| F05 | Enumerate the finite binary choices; optimum 7, weight at most 5. |
| F06 | Integer optimum 1, continuous relaxation 1.5, absolute gap 0.5. The fractional point is not integer feasible. |
| F07 | Scalar quadratic minimum 1 at x=2; endpoint cases independently compared. |
| F08 | Rosenbrock nonnegative sum of squares; zero at (1,1). A local method is evaluated against the reference, not automatically certified global. |
| F09 | Bound solution x=1; projected residual can vanish with nonzero raw gradient. |
| F10 | Unit disk constraint bounds x by 1; minimization of -x gives -1 at (1,0). |
| F11 | Equality-constrained convex quadratic: optimum (0,1), value 1 under the handoff's 0.5 convention. |
| F12 | Indefinite quadratic curvature: unsupported by the convex-only adapter, not an asserted optimum. |
| F13 | Rastrigin has global reference value 0; seeded finite exploration is accepted at feasible f<=1 within the disclosed budget, not as a global certificate. |
| F14 | Trade-off line; endpoint and midpoint references, original feasibility and observed nondominance. |
| F15 | Capacities 1 through 5 give objective values 3,6,8,10,12. Infeasible children have missing objectives rather than zero. |
| F16 | Degenerate/nonunique reference: compare objective and original constraints instead of imposing one arbitrary vector. |
| T01 | Transportation fixture: check balances, nonnegativity and the independent linear reference; it is an additional synthetic example. |

See the actual gallery JSON and independent acceptance tests for coefficients, tolerances and alternative cases. Reproduced artifacts are tied to the model hash and request, not merely the fixture label.
