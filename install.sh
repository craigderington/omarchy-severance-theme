#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
case ${1:-} in ""|--activate) ;; *) printf 'Usage: ./install.sh [--activate]\n' >&2; exit 2;; esac
for tool in omarchy qs python3 hyprctl; do
  command -v "$tool" >/dev/null || { printf 'Required command missing: %s\n' "$tool" >&2; exit 1; }
done
python3 scripts/install.py "${1:-}"
