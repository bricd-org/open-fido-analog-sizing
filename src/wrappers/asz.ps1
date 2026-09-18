# Convenience wrapper: run the `asz` CLI in the "gmid" conda environment
# without having to activate it first. (Linux/macOS: use src/wrappers/asz.sh.)
#
#   .\src\wrappers\asz.ps1 status
#   .\src\wrappers\asz.ps1 ngspice results\example_ota_5t\diso_amp_AC.spice
#   .\src\wrappers\asz.ps1 xschem topologies\my_ota.sch

$ErrorActionPreference = "Stop"
conda run -n gmid --no-capture-output asz @args
exit $LASTEXITCODE
