# Native rc1 qualification evidence

Qualified implementation head: `bdd577bf1721c2846a20b1c45c35357a96dce064`.
Scoped run [47518386596](https://github.com/SaridakisStamatisChristos/AetherOptimization/actions/runs/47518386596): 109 passed, 2 warnings.
Native run [47518392089](https://github.com/SaridakisStamatisChristos/AetherOptimization/actions/runs/47518392089): all four jobs passed.

| Job | Artifact | SHA-256 |
|---|---:|---|
| Ubuntu 3.12 | 15932306218 | fa243d1a5f2320bccc15c960ff993718ee48e4c63794ad0ea85fc80c7af492e2 |
| Windows 3.12 | 15932121605 | 79d67afb732691a2fdaa6845e5f0a905ed963caeaa6d7a38c5a038ebdf406666 |
| Windows 3.11 | 15932500753 | aba8c046ec68ad45121c5ca626b195df34b4fd87f2a1bc0d3de54fbca4d72dd1 |
| Ubuntu 3.11 | 15931976922 | 7a033ebb2e9d688d32d4af518f2b7aec9f9a2b33134b6f862253f43e4f9a01ee |

The two Python 3.12 ZIPs were retrieved, their complete SHA-256 digests independently matched, and their recovery results and animation manifests inspected. The desktop production capture was visually reviewed. The 3.11 digests are provider-reported; those ZIPs were not independently downloaded in this review.

Both browser recoveries retain the first completed run, return objectives [3,6,8], and charge 40/40 evaluations. The actual Linux/Windows browser frame archives report frames_only, two 720p PNG frames. Linux headless qualification reports 180 actual PNG frames mapped at 30 fps for six seconds. FFmpeg and ffprobe were absent; MP4 encoding is not independently verified. Offline installs, package schemas, notice inventory and installed SDK/CLI smoke passed in all four lanes. Linux benchmark reported 12 workloads, 5 repetitions, zero correctness failures; benchmark checkout commit efdf949310bca1c49603e4cdd1af00dd21771f44 (PR integration checkout, not the branch head). No independent legal clearance for redistribution of bundled third-party wheels.

The subsequent README/evidence commit does not alter application runtime source or tests. The release designation remains 1.0.0rc1. Native qualification attaches to the implementation revision above, not a fabricated fresh native run on the documentation commit. Individual requirement packages retain conservative PARTIAL states where their complete original acceptance has not been separately established. Merge authorization is for the current candidate, not a stable-release certificate.
