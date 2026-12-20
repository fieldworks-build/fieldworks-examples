#!/usr/bin/env bash
# Healthy output ends with VERIFY OK.
#   scripts/verify.sh          black --check, then every example against its README
#   scripts/verify.sh 03 07    only those examples
#   scripts/verify.sh --setup  build .venv from requirements.txt (needs uv)
set -euo pipefail
cd "$(dirname "$0")/.."

if [ "${1:-}" = "--setup" ]; then
  uv venv --python 3.11 .venv
  uv pip install --python .venv -r requirements.txt black
  exit 0
fi

[ -x .venv/bin/python ] || { echo "No .venv here. Run: scripts/verify.sh --setup" >&2; exit 1; }

echo "== black"
.venv/bin/black --check .
echo "== examples (scripts/check_examples.py)"
.venv/bin/python -I scripts/check_examples.py "$@"

echo "VERIFY OK"
