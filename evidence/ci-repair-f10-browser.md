# Native browser qualification F10 repair

Candidate fa206d7669f28327de9badb23741b1c2a29a4687, run 47497306057.
Both Python 3.11 lanes passed; both Python 3.12 lanes passed all 74 scientific tests and failed at F10 browser capture.

Observed candidate on both platforms: x=(1.000000046461146,0), objective=-1.000000046461146, unit-disk residual=9.292229430357679e-8. Original feasibility threshold=1.1000000929222942e-7. The generic browser helper erroneously required absolute objective error <1e-8. The master handoff §9.1 specifies atol=1e-8 and rtol=1e-7 for these fixtures and vector tolerance 1e-7. Its independent reference harness §9.2 uses a different starting point and derivative implementation, not the application path.

Repair: apply the declared combined tolerance specifically to F10, and independently assert analytic candidate coordinates, disk residual, original objective consistency, and permissible local claim. All other browser thresholds and production verifier/solver settings are unchanged. Requalify the new revision. No prior failure is relabeled as pass.
