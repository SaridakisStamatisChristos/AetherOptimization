# Local threat model

Trust boundary: local OS user and trusted installed Python code versus untrusted declarative models, CSV and browser requests. Loopback-only binding; Host and Origin checks; per-session write nonce; restrictive content security policy; no remote assets. No multi-user service or cloud deployment.

Controls: restricted AST, strict JSON duplicate and nonfinite checks, dimensional and size guards, finite-value evaluation, original model verification, bounded worker process, immutable result publication with hash checks, no shell interpolation in FFmpeg calls. Native uninterruptible calls can be terminated at a process boundary. Cancellation retains only committed evidence; current worker design does not flush live trace events.

Remaining release checks include complete archive and path hardening, resource exhaustion/fault injection, immutable project revision behavior, full native and browser qualification, dependency license review and verified platform locks. Do not expose this development server to a network.
