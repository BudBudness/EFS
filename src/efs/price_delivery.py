"""Completed-candle price-delivery primitives for EUR/USD."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from statistics import median

from .structure import Candle, candle_available_at


@dataclass(frozen=True)
class FairValueGap:
    direction: str
    lower: float
    upper: float
    formed_at: str
    first_index: int
    third_index: int

    def __post_init__(self) -> None:
        if self.direction not in {"bullish", "bearish"} or self.lower >= self.upper:
            raise ValueError("invalid fair-value gap")


@dataclass(frozen=True)
class Displacement:
    index: int
    timestamp: str
    direction: str
    body: float
    baseline_median: float
    ratio: float
    structural_break_confirmed: bool = False


@dataclass(frozen=True)
class OrderBlock:
    direction: str
    candle_index: int
    timestamp: str
    lower: float
    upper: float
    displacement_index: int


def fair_value_gaps(candles: Sequence[Candle]) -> list[FairValueGap]:
    """Three-candle imbalance; gap is confirmed when candle three has closed."""
    gaps: list[FairValueGap] = []
    for i in range(2, len(candles)):
        first, third = candles[i - 2], candles[i]
        if first.high < third.low:
            gaps.append(FairValueGap("bullish", first.high, third.low,
                                     candle_available_at(third), i - 2, i))
        elif first.low > third.high:
            gaps.append(FairValueGap("bearish", third.high, first.low,
                                     candle_available_at(third), i - 2, i))
    return gaps


def detect_displacements(candles: Sequence[Candle], lookback: int = 20,
                         threshold: float = 1.5) -> list[Displacement]:
    """Flag body expansion against the median of prior completed candle bodies."""
    if lookback < 1 or threshold <= 0:
        raise ValueError("lookback and threshold must be positive")
    result: list[Displacement] = []
    for i in range(lookback, len(candles)):
        prior_bodies = [abs(c.close - c.open) for c in candles[i - lookback:i]]
        baseline = median(prior_bodies)
        body = abs(candles[i].close - candles[i].open)
        if baseline > 0 and body >= threshold * baseline:
            result.append(Displacement(
                i, candle_available_at(candles[i]),
                "bullish" if candles[i].close > candles[i].open else "bearish",
                body, baseline, body / baseline
            ))
    return result


def identify_order_blocks(candles: Sequence[Candle],
                          displacements: Sequence[Displacement]) -> list[OrderBlock]:
    """Return nearest prior opposing candle only when displacement has a confirmed break."""
    blocks: list[OrderBlock] = []
    for event in displacements:
        if not event.structural_break_confirmed:
            continue
        for i in range(event.index - 1, -1, -1):
            candle = candles[i]
            opposing = ((event.direction == "bullish" and candle.close < candle.open)
                        or (event.direction == "bearish" and candle.close > candle.open))
            if opposing:
                blocks.append(OrderBlock(
                    event.direction, i, candle.timestamp, candle.low, candle.high, event.index
                ))
                break
    return blocks


def dealing_range(high: float, low: float) -> dict[str, float]:
    """Return equilibrium and premium/discount boundaries for a valid range."""
    if high <= low:
        raise ValueError("dealing-range high must exceed low")
    equilibrium = (high + low) / 2
    return {"high": high, "low": low, "equilibrium": equilibrium}
