from __future__ import annotations

import runpy
from pathlib import Path

import pytest


load_m1 = runpy.run_path("scripts/analyze_eurusd.py")["load_m1"]


def write_csv(tmp_path: Path, rows: str) -> Path:
    path = tmp_path / "eurusd.csv"
    path.write_text(
        "timestamp,open,high,low,close\n" + rows,
        encoding="utf-8",
    )
    return path


def test_load_m1_normalizes_offset_timestamps_to_utc(tmp_path):
    path = write_csv(
        tmp_path,
        "2026-01-01T02:00:00+02:00,1,1.1,0.9,1.01\n"
        "2026-01-01T00:01:00Z,1.01,1.1,0.9,1.02\n",
    )

    candles = load_m1(path)

    assert [item.timestamp for item in candles] == [
        "2026-01-01T00:00:00Z",
        "2026-01-01T00:01:00Z",
    ]
    assert candles[0].available_at == "2026-01-01T00:01:00Z"


def test_load_m1_rejects_timezone_naive_timestamp(tmp_path):
    path = write_csv(tmp_path, "2026-01-01T00:00:00,1,1.1,0.9,1\n")

    with pytest.raises(ValueError, match="UTC offset"):
        load_m1(path)


def test_load_m1_rejects_non_monotonic_utc_instants(tmp_path):
    path = write_csv(
        tmp_path,
        "2026-01-01T00:00:00Z,1,1.1,0.9,1\n"
        "2026-01-01T02:00:00+02:00,1,1.1,0.9,1\n",
    )

    with pytest.raises(ValueError, match="strictly increasing"):
        load_m1(path)
