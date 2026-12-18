"""Deterministic liquidity-pool and sweep classification."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from .structure import Candle, Pivot, _time_order, candle_available_at

PIP_SIZE = 0.0001


@dataclass(frozen=True)
class LiquidityPool:
    kind: str
    level: float
    pivot_indices: tuple[int, ...]
    formed_at: str
    tolerance_pips: float

    def __post_init__(self) -> None:
        if self.kind not in {"BSL", "SSL"}:
            raise ValueError("kind must be BSL or SSL")
        if len(self.pivot_indices) < 2:
            raise ValueError("a clustered pool requires at least two pivots")
        if self.tolerance_pips < 0:
            raise ValueError("tolerance_pips cannot be negative")


@dataclass(frozen=True)
class LiquiditySweep:
    pool: LiquidityPool
    timestamp: str
    direction: str
    extreme: float
    reclaim_close: float


def equal_high_low_pools(pivots: Sequence[Pivot], tolerance_pips: float = 2.0,
                         pip_size: float = PIP_SIZE) -> list[LiquidityPool]:
    """Cluster same-side pivots within the configured absolute pip tolerance."""
    if tolerance_pips < 0 or pip_size <= 0:
        raise ValueError("tolerance and pip size must be valid")
    tolerance = tolerance_pips * pip_size
    pools: list[LiquidityPool] = []
    for kind, pivot_kind in (("BSL", "HIGH"), ("SSL", "LOW")):
        candidates = sorted((p for p in pivots if p.kind == pivot_kind),
                            key=lambda p: (p.price, p.index))
        clusters: list[list[Pivot]] = []
        for pivot in candidates:
            if not clusters or pivot.price - clusters[-1][0].price > tolerance:
                clusters.append([pivot])
            else:
                clusters[-1].append(pivot)
        for cluster in clusters:
            if len(cluster) < 2:
                continue
            level = sum(p.price for p in cluster) / len(cluster)
            pools.append(LiquidityPool(
                kind, level, tuple(p.index for p in cluster),
                max((p.confirmed_at for p in cluster), key=_time_order), tolerance_pips
            ))
    return sorted(pools, key=lambda p: (p.formed_at, p.kind, p.level))


def detect_sweeps(candles: Sequence[Candle], pools: Sequence[LiquidityPool]) -> list[LiquiditySweep]:
    """BSL sweep = trade above pool then close below; SSL is the inverse."""
    events: list[LiquiditySweep] = []
    for pool in pools:
        for candle in candles:
            available_at = candle_available_at(candle)
            if _time_order(available_at) <= _time_order(pool.formed_at):
                continue
            if pool.kind == "BSL" and candle.high > pool.level and candle.close < pool.level:
                events.append(LiquiditySweep(pool, available_at, "bearish",
                                             candle.high, candle.close))
            elif pool.kind == "SSL" and candle.low < pool.level and candle.close > pool.level:
                events.append(LiquiditySweep(pool, available_at, "bullish",
                                             candle.low, candle.close))
    return events
