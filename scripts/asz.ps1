# Convenience wrapper: run the `asz` CLI in the "gmid" conda environment
# without having to activate it first. (Linux/macOS: use scripts/asz.sh.)
#
#   .\scripts\asz.ps1 status
#   .\scripts\asz.ps1 ngspice simulations\testbenches\nfet_op.spice
#   .\scripts\asz.ps1 xschem topologies\my_ota.sch

$ErrorActionPreference = "Stop"
conda run -n gmid --no-capture-output asz @args
exit $LASTEXITCODE
