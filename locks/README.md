# Qualified runtime locks

The four files contain the actual resolved versions and SHA-256 hashes of third-party wheels observed in native run [47500240134](https://github.com/SaridakisStamatisChristos/AetherOptimization/actions/runs/47500240134), head e965c0b7769d0b531b14851e87bba6c02516752c.

| Target | Artifact ID |
|---|---:|
| Linux CPython 3.11 | 15924093795 |
| Linux CPython 3.12 | 15924970906 |
| Windows CPython 3.11 | 15924516908 |
| Windows CPython 3.12 | 15924302268 |

The platform lock pins runtime wheel bytes, not a future application build. The wheelhouse script builds the application from the current revision, hashes it and includes it in the final installation lock. Network is needed only to prepare the wheelhouse. Replacing a pinned dependency requires a deliberate update of the lock and native requalification. Linux x86-64 Ubuntu 24.04 and Windows x86-64 are the declared initial targets.