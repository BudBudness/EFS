"""Deterministic, availability-aware EUR/USD market structure primitives."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Sequence


def _time_order(value: str) -> tuple[int, object]:
    """Compare numeric fixtures and real ISO timestamps by actual time."""
    if value.isdigit():
        return (0, int(value))
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return (1, parsed.timestamp())
    except ValueError:
        return (2, value)


def candle_available_at(candle: "Candle") -> str:
    """Return when a candle became knowable, falling back for legacy test fixtures."""
    return candle.available_at or candle.timestamp


@dataclass(frozen=True)
class Candle:
    timestamp: str
    open: float
    high: float
    low: float
    close: float
    available_at: str | None = None

    def __post_init__(self) -> None:
        if not self.timestamp:
            raise ValueError("timestamp is required")
        if self.low > min(self.open, self.close) or self.high < max(self.open, self.close):
            raise ValueError("OHLC values are inconsistent")
        if self.low > self.high:
            raise ValueError("low must not exceed high")
        if self.available_at is not None and (
            _time_order(self.available_at) <= _time_order(self.timestamp)
        ):
            raise ValueError("available_at must be after candle open timestamp")


@dataclass(frozen=True)
class Pivot:
    index: int
    timestamp: str
    price: float
    kind: str
    confirmed_at: str

    def __post_init__(self) -> None:
        if self.kind not in {"HIGH", "LOW"}:
            raise ValueError("pivot kind must be HIGH or LOW")
        if self.index < 0 or not self.timestamp or not self.confirmed_at:
            raise ValueError("pivot index and timestamps are required")
        if _time_order(self.confirmed_at) < _time_order(self.timestamp):
            raise ValueError("pivot cannot be confirmed before its occurrence")


@dataclass(frozen=True)
class StructureLabel:
    pivot: Pivot
    label: str


@dataclass(frozen=True)
class StructureBreak:
    timestamp: str
    direction: str
    pivot: Pivot
    close: float
    kind: str


def confirmed_fractal_pivots(candles: Sequence[Candle]) -> list[Pivot]:
    """Find strict 2-left/2-right fractals; availability begins after the second right close."""
    pivots: list[Pivot] = []
    for i in range(2, len(candles) - 2):
        window = candles[i - 2 : i + 3]
        candidate = candles[i]
        others = [c for j, c in enumerate(window) if j != 2]
        confirmation_time = candle_available_at(candles[i + 2])
        if candidate.high > max(c.high for c in others):
            pivots.append(Pivot(i, candidate.timestamp, candidate.high, "HIGH",
                                confirmation_time))
        if candidate.low < min(c.low for c in others):
            pivots.append(Pivot(i, candidate.timestamp, candidate.low, "LOW",
                                confirmation_time))
    return sorted(pivots, key=lambda p: (p.index, p.kind))


def structural_break(candle: Candle, pivot: Pivot, direction: str) -> bool:
    """Require a completed close strictly after pivot availability; wicks do not count."""
    if direction not in {"up", "down"}:
        raise ValueError("direction must be 'up' or 'down'")
    if _time_order(candle_available_at(candle)) <= _time_order(pivot.confirmed_at):
        return False
    if direction == "up":
        return pivot.kind == "HIGH" and candle.close > pivot.price
    return pivot.kind == "LOW" and candle.close < pivot.price


def classify_swings(pivots: Sequence[Pivot]) -> list[StructureLabel]:
    """Classify each swing against the preceding confirmed swing of the same type."""
    previous: dict[str, float] = {}
    result: list[StructureLabel] = []
    for pivot in sorted(pivots, key=lambda p: (p.index, p.kind)):
        prior = previous.get(pivot.kind)
        if prior is None:
            label = "SH" if pivot.kind == "HIGH" else "SL"
        elif pivot.kind == "HIGH":
            label = "HH" if pivot.price > prior else "LH" if pivot.price < prior else "EH"
        else:
            label = "LL" if pivot.price < prior else "HL" if pivot.price > prior else "EL"
        result.append(StructureLabel(pivot, label))
        previous[pivot.kind] = pivot.price
    return result


def detect_breaks(candles: Sequence[Candle], pivots: Sequence[Pivot],
                  established_direction: str | None = None) -> list[StructureBreak]:
    """Detect causal close-throughs; the first opposing break is CHoCH, then BOS."""
    if established_direction not in {None, "bullish", "bearish"}:
        raise ValueError("established_direction must be bullish, bearish, or None")
    events: list[StructureBreak] = []
    used: set[tuple[int, str]] = set()
    active_direction = established_direction
    ordered_pivots = sorted(pivots, key=lambda p: (p.index, p.kind))
    for candle in candles:
        for pivot in ordered_pivots:
            key = (pivot.index, pivot.kind)
            if key in used:
                continue
            direction = "up" if pivot.kind == "HIGH" else "down"
            if not structural_break(candle, pivot, direction):
                continue
            bullish = direction == "up"
            event_direction = "bullish" if bullish else "bearish"
            reversal = active_direction is not None and active_direction != event_direction
            events.append(StructureBreak(
                candle_available_at(candle), event_direction, pivot, candle.close,
                "CHoCH" if reversal else "BOS"
            ))
            active_direction = event_direction
            used.add(key)
    return events
