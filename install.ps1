param([string]$Python = "python", [string]$Wheelhouse = "")
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
function Invoke-Checked {
    param([string]$Exe,[string[]]$Arguments)
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Command failed: $Exe ($LASTEXITCODE)" }
}
Invoke-Checked $Python @("-c","import sys; assert sys.version_info[:2] in ((3,11),(3,12)), 'Python 3.11/3.12 required'")
if (-not $Wheelhouse) { $Wheelhouse = Join-Path $root "wheelhouse" }
$tool = Join-Path $root "tools/wheelhouse.py"
if (-not (Test-Path $Wheelhouse)) { Invoke-Checked $Python @($tool,"prepare",$Wheelhouse) }
Invoke-Checked $Python @($tool,"verify",$Wheelhouse)
$envPath = Join-Path $root ".venv"
if (-not (Test-Path $envPath)) { Invoke-Checked $Python @("-m","venv",$envPath) }
$venv = Join-Path $envPath "Scripts/python.exe"
Invoke-Checked $venv @($tool,"verify",$Wheelhouse)
Invoke-Checked $venv @("-m","pip","install","--no-index","--find-links",$Wheelhouse,"--require-hashes","-r",(Join-Path $Wheelhouse "requirements.lock"))
Invoke-Checked $venv @("-m","pip","check")
Invoke-Checked $venv @("-m","aetheroptimization","doctor","--json")
