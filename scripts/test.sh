#!/usr/bin/env bash
# Run the test suite with the shared Home Assistant environment (Linux or WSL).
set -euo pipefail
cd "$(dirname "$0")/.."
exec "${HA_DEV_VENV:-$HOME/ha-dev/venv}/bin/python" -m pytest "$@"
