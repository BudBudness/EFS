#!/usr/bin/env python3
"""Validate a Dukascopy EUR/USD M1 CSV and write a provenance manifest."""

from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from efs.ingestion import DatasetManifest, content_sha256
from efs.structure import Candle


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: validate_dataset.py PATH.csv")
    path = Path(sys.argv[1]).resolve()
    digest = content_sha256(path.read_bytes())
    count = 0
    first = last = None
    previous = None
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"timestamp", "open", "high", "low", "close"}
        if not required.issubset(reader.fieldnames or []):
            raise SystemExit(f"invalid CSV header; required columns: {sorted(required)}")
        for row in reader:
            stamp = row["timestamp"]
            candle = Candle(stamp, float(row["open"]), float(row["high"]),
                            float(row["low"]), float(row["close"]))
            instant = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            if instant.tzinfo is None or instant.utcoffset() != timezone.utc.utcoffset(instant):
                raise SystemExit(f"non-UTC timestamp at row {count + 2}: {stamp}")
            if previous is not None and instant <= previous:
                raise SystemExit(f"duplicate or unordered timestamp at row {count + 2}: {stamp}")
            previous = instant
            first = first or stamp
            last = stamp
            count += 1
    if count == 0 or first is None or last is None:
        raise SystemExit("dataset contains no candle rows")
    retrieved = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    manifest = DatasetManifest(
        provider="Dukascopy public feed via dukascopy-node",
        instrument="EUR/USD",
        source_timeframe="M1",
        utc_start=first,
        utc_end=last,
        retrieved_at=retrieved,
        schema_version="efs-dataset-v1",
        sha256_hex=digest,
    )
    output = path.with_suffix(path.suffix + ".manifest.json")
    output.write_text(json.dumps({
        "provider": manifest.provider,
        "instrument": manifest.instrument,
        "source_timeframe": manifest.source_timeframe,
        "utc_start": manifest.utc_start,
        "utc_end": manifest.utc_end,
        "retrieved_at": manifest.retrieved_at,
        "schema_version": manifest.schema_version,
        "sha256": manifest.sha256_hex,
        "rows": count,
        "file": path.name,
    }, indent=2) + "\n", encoding="utf-8")
    print(f"rows={count}")
    print(f"sha256={digest}")
    print(f"manifest={output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
