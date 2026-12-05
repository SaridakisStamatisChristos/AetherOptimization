# Third-party dependency disposition

The application uses NumPy, SciPy (including bundled HiGHS and native mathematical libraries), Pydantic, Matplotlib, FastAPI, Uvicorn and threadpoolctl. The exact runtime versions are selected by requirements-runtime.txt and native wheelhouse locks. Python, optional FFmpeg/ffprobe and test tooling are external to the application wheel.

tools/wheelhouse.py records wheel hashes, package metadata, declared license expression/classifiers, bundled license-file paths and a CycloneDX component inventory. License metadata is not a substitute for review of bundled native libraries, fonts and transitive dependencies. The inventory intentionally marks each package review-required. No third-party artwork or proprietary solver is included. Gallery examples are synthetic mathematical fixtures from the handoff.

Repository license: pending owner selection as required by the handoff. No redistribution clearance or release qualification is implied.
