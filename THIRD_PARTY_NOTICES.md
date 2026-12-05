# Third-party notices and redistribution boundary

AetherOptimization's original source is MIT licensed. Third-party components retain their own licenses. The project does not relicense dependencies.

| Runtime component | Upstream license family / disposition |
|---|---|
| NumPy, SciPy (including HiGHS and native mathematical libraries) | BSD family; retain bundled native library notices |
| Pydantic and pydantic-core | MIT |
| Matplotlib | Matplotlib license (PSF-derived); retain font and bundled notices |
| FastAPI | MIT |
| Uvicorn, Starlette, threadpoolctl | BSD-3-Clause |
| Other transitive dependencies | Exact metadata and original notice copies are recorded per native wheelhouse |

The native preparation script records every resolved wheel's SHA-256, license metadata, exact notice members and copies with hashes, native library/font inventory, and a CycloneDX component inventory. The original wheels are not modified. The wheelhouse is platform-specific; a package's metadata is not a legal review of all bundled components. The per-wheel disposition remains review-required before public redistribution of third-party binary bundles.

Python, optional FFmpeg/ffprobe and qualification tools are external to the application wheel. No proprietary solver, font, or third-party artwork is included in the repository. Gallery examples are synthetic mathematical fixtures from the handoff.

See [LICENSE](LICENSE), [installation](docs/install.md), and native Actions artifacts for exact version and notice records.

The per-platform locked inventory is checked by `tools/license_audit.py` against the reviewed package families and exact retained license members. Its report binds version, wheel hash, project metadata, notice hashes, and bundled library/font inventory. Local installation obtains unmodified upstream wheels; the source release and application wheel do not bundle those third-party wheels. This technical inventory does not grant blanket permission for redistribution of a third-party binary bundle.
