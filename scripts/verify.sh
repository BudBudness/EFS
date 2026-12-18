#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

python - <<'PY'
import sys
if sys.version_info < (3, 11):
    raise SystemExit("EFS requires Python 3.11 or newer")
PY

# Install the package without platform-specific development tools.
# Termux/Android ARM64 cannot currently build Ruff through its maturin
# source distribution, so linting remains a mandatory Linux CI check.
python -m pip install -e .
if ! python -c 'import pytest' >/dev/null 2>&1; then
    python -m pip install 'pytest>=8.0'
fi

python -m compileall -q src tests scripts
python -m pytest -q

if python -c 'import ruff' >/dev/null 2>&1; then
    python -m ruff check src tests scripts
else
    echo "INFO: Ruff unavailable on this platform; lint is enforced by EFS CI."
fi

echo "PASS: EFS package, source compilation and deterministic tests."
