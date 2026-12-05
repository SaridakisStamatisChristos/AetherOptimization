# SDK and CLI

Public package functions use immutable ProblemSpec and SolveRequest models. solve returns a mapping-compatible SolveResult; verify_report returns an immutable structured report and verify_result retains the mapping interface. import_csr/export_csr preserve row identity and validate pointers/indices; derivative_audit compares independent analytic derivatives to bounded finite differences.

Examples (copy the gallery model into your working directory first):

```sh
aetheropt examples copy F01-production model.json
aetheropt solve model.json --method highs-lp --require-claim numerical-global --output runs/first
aetheropt render runs/first --plot feasible-region --format svg --output first.svg
aetheropt exchange export runs/first --output exchange/first
aetheropt exchange import exchange/first --output runs/imported
aetheropt examples copy F14-tradeoff tradeoff.json
aetheropt pareto tradeoff.json --weights '[[1,0],[0.5,0.5],[0,1]]' --scales '[1,1]' --seed 42 --output tradeoff-result.json
aetheropt examples copy F15-capacity capacity.json
aetheropt sweep capacity.json --parameter capacity --values 1,2,3,4,5 --seed 42 --total-evaluations 50000 --output sweep.json
aetheropt sweep capacity.json --parameter capacity --values 1,2,3,4,5 --seed 42 --total-evaluations 50000 --resume sweep.json --output resumed.json
aetheropt examples copy F08-rosenbrock rosenbrock.json
aetheropt compare rosenbrock.json --methods bfgs,lbfgsb --seed 42 --output compare.json
aetheropt animate compare.json --child 0 --fps 30 --duration 6 --output trajectory.mp4
```

On PowerShell, use single quotes around JSON arguments too. Experiment render/animation selects an explicit child index (default 0, not the best observed). Imported evidence is historical and not recertified; the original candidate and request identity are revalidated. Native provider objective counts remain unknown; a fixed child allocation is charged rather than pretending zero. A completed compatible child may be reused on resume; interrupted attempts remain distinct. SDK solves do not write files unless a storage/export function is explicitly called.

Termination, feasibility and claim are independent. Exit codes: 0 requested gate met; 2 input error; 3 unsupported; 4 no feasible result or required claim unmet; 5 limit/cancel without requested gate; 6 I/O/backend fault. The diagnostic --allow-no-candidate flag does not change mathematical status.
