#!/usr/bin/env python3
"""Run the EFS deterministic analysis against a validated Dukascopy M1 CSV."""

from __future__ import annotations

import argparse
import csv
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

from efs.engine import analyze_market, detect_market_structure_shifts
from efs.ingestion import aggregate_ohlc
from efs.structure import Candle


def load_m1(path: Path) -> list[Candle]:
    candles: list[Candle] = []
    previous_opened: datetime | None = None
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"timestamp", "open", "high", "low", "close"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"CSV must include {sorted(required)}")
        for row_number, row in enumerate(reader, start=2):
            try:
                opened = datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
                if opened.utcoffset() is None:
                    raise ValueError("timestamp must include a UTC offset")
                opened = opened.astimezone(UTC)
                if previous_opened is not None and opened <= previous_opened:
                    raise ValueError("timestamps must be strictly increasing by UTC instant")
                available = opened + timedelta(minutes=1)
                candle = Candle(
                    opened.isoformat().replace("+00:00", "Z"),
                    float(row["open"]), float(row["high"]), float(row["low"]),
                    float(row["close"]),
                    available.isoformat().replace("+00:00", "Z"),
                )
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid M1 row {row_number}: {exc}") from exc
            candles.append(candle)
            previous_opened = opened
    if not candles:
        raise ValueError("M1 dataset is empty")
    return candles


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="validated EUR/USD M1 bid CSV")
    parser.add_argument("--output", type=Path, help="write JSON output to this path")
    args = parser.parse_args()

    m1 = load_m1(args.csv)
    series = {
        "6M": aggregate_ohlc(m1, "6M"),
        "3M": aggregate_ohlc(m1, "3M"),
        "1W": aggregate_ohlc(m1, "1W"),
        "H4": aggregate_ohlc(m1, "H4"),
    }
    result = analyze_market(series)
    structures = {}
    for timeframe, structure in result.structures.items():
        structures[timeframe.value] = {
            "direction": structure.direction,
            "candles": len(series[timeframe.value]),
            "confirmed_pivots": len(structure.pivots),
            "structural_breaks": [
                {
                    "timestamp": event.timestamp,
                    "direction": event.direction,
                    "kind": event.kind,
                    "pivot_index": event.pivot.index,
                    "pivot_timestamp": event.pivot.timestamp,
                    "pivot_kind": event.pivot.kind,
                    "pivot_price": event.pivot.price,
                    "close": event.close,
                }
                for event in structure.breaks
            ],
            "liquidity_pools": len(structure.liquidity_pools),
            "liquidity_sweeps": len(structure.sweeps),
            "fair_value_gaps": len(structure.fair_value_gaps),
            "displacements": len(structure.displacements),
            "order_blocks": len(structure.order_blocks),
            "market_structure_shifts": len(detect_market_structure_shifts(structure)),
        }
    decision = result.decision
    output = {
        "instrument": "EUR/USD",
        "source_file": args.csv.name,
        "source_timeframe": "M1",
        "last_source_timestamp": m1[-1].timestamp,
        "timeframe_authority": {"6M": "context", "3M": "context",
                                "1W": "directional", "H4": "setup"},
        "higher_timeframe_alignment": result.higher_timeframe_alignment,
        "structures": structures,
        "decision": {
            "recommendation": decision.recommendation.value,
            "entry_zone": decision.entry_zone,
            "weekly_bias": decision.weekly_bias,
            "h4_direction": decision.h4_direction,
            "rationale": list(decision.rationale),
            "rulebook_version": decision.rulebook_version,
        },
        "limitations": [
            "Historical structural analysis only; not a live quote.",
            "No order execution, stop-loss, take-profit, sizing or trade management.",
            "Macro event records are not ingested by this CSV-only command.",
            "A software decision is not evidence of predictive accuracy or profitability.",
        ],
    }
    rendered = json.dumps(output, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
