# Native and offline installation

Python 3.11 or 3.12, x86-64 Windows or Ubuntu. No GPU or Node required. For Linux install the distribution's python3-venv package if needed. No administrator action is performed by scripts.

Online preparation (matching target OS and Python ABI): python tools/wheelhouse.py prepare wheelhouse. This resolves the pinned top-level runtime packages, builds the application wheel, records all selected transitive wheel hashes and creates the platform-specific requirements.lock, manifest.json and SBOM. The manifest is a reproducibility inventory, not authenticated package provenance or legal approval. Preserve the complete wheelhouse as a release artifact; verify its source independently before trusting it.

Offline Ubuntu: bash install.sh /path/to/wheelhouse. Offline Windows: powershell -ExecutionPolicy Bypass -File install.ps1 -Wheelhouse C:\path\to\wheelhouse. Use -Python with the exact supported executable if needed. The scripts do not delete existing environments and install only local hashed wheels. An already prepared wheelhouse is not regenerated silently. An absent wheelhouse triggers online preparation; use the explicit verify command first in fully offline deployment. Re-run the installer to check repeatability.

Then use bash aetheropt.sh doctor or .\aetheropt.ps1 doctor, examples copy F01-production model.json, solve model.json --output runs/first, and serve. Server binds only to 127.0.0.1:8767 by default. No runtime network requirement. Optional FFmpeg and ffprobe must come from a trusted local installation; no bundled executable.

Release lockfiles are generated per OS/Python and require retained native CI evidence. The top-level requirements file is not itself a full hashed lock. Licensing disposition remains pending review.
