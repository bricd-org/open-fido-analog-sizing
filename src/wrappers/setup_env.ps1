# One-time setup on Windows: install the framework into the "gmid" conda
# environment. (Linux/macOS: use src/wrappers/setup_env.sh instead.)
#
#   powershell -ExecutionPolicy Bypass -File src\wrappers\setup_env.ps1
#
# Re-run this only if dependencies change; the package is installed editable,
# so code changes under src/ take effect immediately.

param(
    [string]$EnvName = "gmid"
)

$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)

Write-Host "Installing analog-sizing (editable) into conda env '$EnvName'..."
conda run -n $EnvName python -m pip install -e $repo
if ($LASTEXITCODE -ne 0) { throw "pip install failed" }

Write-Host ""
Write-Host "Checking the toolchain..."
conda run -n $EnvName --no-capture-output asz doctor
