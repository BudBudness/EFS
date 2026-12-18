#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

python - <<'PY'
import sys
if sys.version_info < (3, 11):
    raise SystemExit("EFS requires Python 3.11 or newer")
PY

python -m pip install -e ".[dev]"
python -m compileall -q src tests scripts
python -m pytest -q
echo "PASS: EFS package, source compilation and deterministic tests."
