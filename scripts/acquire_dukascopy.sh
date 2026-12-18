#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FROM_DATE="${1:-}"
TO_DATE="${2:-}"

if [[ ! "$FROM_DATE" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ || ! "$TO_DATE" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]; then
  echo "Usage: $0 YYYY-MM-DD YYYY-MM-DD"
  echo "Example: $0 2024-01-01 2024-01-08"
  exit 2
fi

if [[ "$FROM_DATE" > "$TO_DATE" || "$FROM_DATE" == "$TO_DATE" ]]; then
  echo "ERROR: end date must be after start date (end is exclusive)."
  exit 2
fi

OUT_DIR="$ROOT/data/raw/dukascopy"
CACHE_DIR="$ROOT/data/cache/dukascopy"
FILE_BASE="eurusd-m1-bid-${FROM_DATE}-${TO_DATE}"
mkdir -p "$OUT_DIR" "$CACHE_DIR"

command -v node >/dev/null || { echo "ERROR: Node.js 20+ is required."; exit 1; }
NODE_MAJOR="$(node -p 'Number(process.versions.node.split(".")[0])')"
(( NODE_MAJOR >= 20 )) || { echo "ERROR: Node.js 20+ required; found $(node --version)."; exit 1; }
command -v python >/dev/null || { echo "ERROR: Python 3.11+ is required."; exit 1; }
python -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else "Python 3.11+ is required")'

echo "Downloading EUR/USD M1 bid candles from Dukascopy."
echo "Range: $FROM_DATE inclusive to $TO_DATE exclusive"
echo "Output: $OUT_DIR/$FILE_BASE.csv"

npx --yes dukascopy-node@1.52.0 \
  -i eurusd \
  -from "$FROM_DATE" \
  -to "$TO_DATE" \
  -t m1 \
  -p bid \
  -f csv \
  -dir "$OUT_DIR" \
  -fn "$FILE_BASE" \
  -df iso \
  --batch-size 5 \
  --batch-pause 2000 \
  --retries 3 \
  --cache \
  --cache-path "$CACHE_DIR"

CSV="$OUT_DIR/$FILE_BASE.csv"
[[ -s "$CSV" ]] || { echo "ERROR: expected non-empty output not found: $CSV"; exit 1; }

PYTHONPATH="$ROOT/src${PYTHONPATH:+:$PYTHONPATH}" python "$ROOT/scripts/validate_dataset.py" "$CSV"
echo "PASS: EUR/USD M1 dataset acquired, validated and checksummed."
