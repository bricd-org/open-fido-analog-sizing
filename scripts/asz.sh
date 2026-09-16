#!/usr/bin/env bash
# Convenience wrapper: run the `asz` CLI in the conda environment (default
# "gmid") without activating it first.
#
#   ./scripts/asz.sh status
#   ./scripts/asz.sh run ota_5t -s M1.W=16
set -euo pipefail
exec conda run -n "${ASZ_CONDA_ENV:-gmid}" --no-capture-output asz "$@"
