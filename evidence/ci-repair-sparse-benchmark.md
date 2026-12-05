# Sparse workload budget repair

Run 47494100151: Windows 3.12 passed, Ubuntu 24.04 browser and scientific tests passed. Sparse LP SDK and direct baseline both failed five out of five correctness checks. Other five benchmark workloads passed.

Independent local SciPy 1.17 reproduction, equivalent 10,000 variables and 5,000 independent pair constraints, 15-second time limit: maxiter=1000 terminates at the iteration limit (1000 iterations, no returned objective); maxiter=10000 returns optimum 5000 after 5000 iterations. This reproduction is not the pinned CI runtime.

Correct benchmark contract: supply both SDK and baseline with identical explicit max_iterations=2*n and unchanged 15-second limit. Preserve problem size, all repetitions and analytic expected optimum. Add a smaller above-default-size regression with independent pair residual checks. Log failed benchmark row diagnostics to CI. Do not change global solver defaults or interpret a budget termination as convergence. Pending fresh native CI.
