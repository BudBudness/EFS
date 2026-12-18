"""Deterministic confirmed-fractal and structural-break primitives."""

from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class Candle:
    timestamp: str
    open: float
    high: float
    low: float
    close: float


@dataclass(frozen=True)
class Pivot:
    index: int
    timestamp: str
    price: float
    kind: str
    confirmed_at: str


def confirmed_fractal_pivots(candles: Sequence[Candle]) -> list[Pivot]:
    """Find 2-left/2-right pivots; availability begins at the second right close."""
    pivots: list[Pivot] = []
    for i in range(2, len(candles) - 2):
        window = candles[i - 2 : i + 3]
        c = candles[i]
        if c.high > max(x.high for j, x in enumerate(window) if j != 2):
            pivots.append(Pivot(i, c.timestamp, c.high, "HIGH", candles[i + 2].timestamp))
        if c.low < min(x.low for j, x in enumerate(window) if j != 2):
            pivots.append(Pivot(i, c.timestamp, c.low, "LOW", candles[i + 2].timestamp))
    return sorted(pivots, key=lambda p: (p.index, p.kind))


def structural_break(candle: Candle, pivot: Pivot, direction: str) -> bool:
    """A structural break requires a completed close beyond a confirmed pivot."""
    if direction == "up":
        return candle.close > pivot.price
    if direction == "down":
        return candle.close < pivot.price
    raise ValueError("direction must be 'up' or 'down'")
