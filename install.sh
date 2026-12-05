#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
py="${PYTHON:-python3}"
"$py" -c 'import sys; assert sys.version_info[:2] in ((3,11),(3,12)), "Python 3.11/3.12 required"'
wheelhouse="${1:-$root/wheelhouse}"
if [[ ! -d "$wheelhouse" ]]; then "$py" "$root/tools/wheelhouse.py" prepare "$wheelhouse"; fi
"$py" "$root/tools/wheelhouse.py" verify "$wheelhouse"
if [[ ! -d "$root/.venv" ]]; then "$py" -m venv "$root/.venv"; fi
venv="$root/.venv/bin/python"
"$venv" "$root/tools/wheelhouse.py" verify "$wheelhouse"
"$venv" -m pip install --no-index --find-links "$wheelhouse" --require-hashes -r "$wheelhouse/requirements.lock"
"$venv" -m pip check
"$venv" -m aetheroptimization doctor --json
