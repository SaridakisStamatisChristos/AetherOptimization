$ErrorActionPreference = "Stop"
$python = Join-Path $PSScriptRoot ".venv/Scripts/python.exe"
& $python -m aetheroptimization @args
exit $LASTEXITCODE
