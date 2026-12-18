"""Canonical UTC OHLC aggregation and dataset provenance for EUR/USD."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from typing import Sequence

from .structure import Candle, candle_available_at


SUPPORTED_TIMEFRAMES = {"H4", "1W", "3M", "6M"}


def _parse_utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() != timedelta(0):
        raise ValueError("timestamps must be timezone-aware UTC")
    return parsed.astimezone(timezone.utc)


def _add_months(value: datetime, months: int) -> datetime:
    month_index = value.year * 12 + value.month - 1 + months
    year, month_zero = divmod(month_index, 12)
    return datetime(year, month_zero + 1, 1, tzinfo=timezone.utc)


def _period_key(timestamp: datetime, timeframe: str) -> tuple[int, ...]:
    if timeframe == "H4":
        return (timestamp.year, timestamp.month, timestamp.day, timestamp.hour // 4)
    if timeframe == "1W":
        iso = timestamp.isocalendar()
        return (iso.year, iso.week)
    if timeframe == "3M":
        return (timestamp.year, (timestamp.month - 1) // 3)
    if timeframe == "6M":
        return (timestamp.year, (timestamp.month - 1) // 6)
    raise ValueError(f"unsupported canonical timeframe: {timeframe}")


def _period_start(key: tuple[int, ...], timeframe: str) -> datetime:
    if timeframe == "H4":
        year, month, day, block = key
        return datetime(year, month, day, block * 4, tzinfo=timezone.utc)
    if timeframe == "1W":
        year, week = key
        return datetime.fromisocalendar(year, week, 1).replace(tzinfo=timezone.utc)
    year, block = key
    month = block * (3 if timeframe == "3M" else 6) + 1
    return datetime(year, month, 1, tzinfo=timezone.utc)


def _period_end(start: datetime, timeframe: str) -> datetime:
    if timeframe == "H4":
        return start + timedelta(hours=4)
    if timeframe == "1W":
        return start + timedelta(days=7)
    return _add_months(start, 3 if timeframe == "3M" else 6)


def aggregate_ohlc(candles: Sequence[Candle], timeframe: str) -> list[Candle]:
    """Aggregate UTC source candles and omit any target period not yet fully closed."""
    if timeframe not in SUPPORTED_TIMEFRAMES:
        raise ValueError(f"unsupported canonical timeframe: {timeframe}")
    parsed = [(_parse_utc(c.timestamp), _parse_utc(candle_available_at(c)), c)
              for c in candles]
    if any(parsed[i][0] >= parsed[i + 1][0] for i in range(len(parsed) - 1)):
        raise ValueError("source candles must be strictly increasing and unique")
    if not parsed:
        return []
    as_of = max(item[1] for item in parsed)
    buckets: dict[tuple[int, ...], list[Candle]] = {}
    for timestamp, _, candle in parsed:
        buckets.setdefault(_period_key(timestamp, timeframe), []).append(candle)
    result: list[Candle] = []
    for key, group in sorted(buckets.items()):
        start = _period_start(key, timeframe)
        end = _period_end(start, timeframe)
        if end > as_of:
            continue
        start_text = start.isoformat().replace("+00:00", "Z")
        end_text = end.isoformat().replace("+00:00", "Z")
        result.append(Candle(
            start_text, group[0].open, max(c.high for c in group),
            min(c.low for c in group), group[-1].close, end_text
        ))
    return result


@dataclass(frozen=True)
class DatasetManifest:
    provider: str
    instrument: str
    source_timeframe: str
    utc_start: str
    utc_end: str
    retrieved_at: str
    schema_version: str
    sha256_hex: str

    def __post_init__(self) -> None:
        if self.instrument != "EUR/USD":
            raise ValueError("EFS accepts EUR/USD datasets only")
        if not self.provider.strip() or not self.schema_version.strip():
            raise ValueError("provider and schema_version are required")
        if len(self.sha256_hex) != 64 or any(c not in "0123456789abcdef" for c in self.sha256_hex):
            raise ValueError("sha256_hex must be a lowercase SHA-256 digest")
        start, end, retrieved = map(_parse_utc, (self.utc_start, self.utc_end, self.retrieved_at))
        if start > end or retrieved < end:
            raise ValueError("manifest time range or retrieval timestamp is invalid")


def content_sha256(raw: bytes) -> str:
    """Return the lowercase SHA-256 digest of the exact acquired source bytes."""
    return sha256(raw).hexdigest()
