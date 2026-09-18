#!/usr/bin/env bash
# One-time setup on Linux/macOS: install the framework into the conda
# environment (default "gmid").
#
#   ./src/wrappers/setup_env.sh [env-name]
#
# Re-run only if dependencies change; the package is installed editable, so
# changes under src/ take effect immediately.
set -euo pipefail

ENV_NAME="${1:-gmid}"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

echo "Installing analog-sizing (editable) into conda env '$ENV_NAME'..."
conda run -n "$ENV_NAME" python -m pip install -e "$REPO"

echo
echo "Checking the toolchain..."
conda run -n "$ENV_NAME" --no-capture-output asz doctor
