#!/usr/bin/env bash
# Start a throwaway Home Assistant with this integration linked in (Linux or WSL).
# Open http://localhost:8123 afterwards. Stop with Ctrl+C.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
VENV="${HA_DEV_VENV:-$HOME/ha-dev/venv}"
CONFIG="${HA_DEV_CONFIG:-$HOME/ha-dev/config}"

mkdir -p "$CONFIG/custom_components"
ln -sfn "$REPO/custom_components/rename_everywhere" "$CONFIG/custom_components/rename_everywhere"

exec "$VENV/bin/hass" -c "$CONFIG"
