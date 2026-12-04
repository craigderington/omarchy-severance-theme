#!/usr/bin/env bash
# Remove the integration without touching any unrelated desktop settings.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
python3 scripts/uninstall.py
