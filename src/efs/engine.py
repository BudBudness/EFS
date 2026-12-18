"""Deterministic multi-timeframe EFS analysis orchestration."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from .decisions import EntryDecision, Recommendation, evaluate_entry
from .liquidity import LiquidityPool, LiquiditySweep, detect_sweeps, equal_high_low_pools
from .price_delivery import Displacement, FairValueGap, detect_displacements, fair_value_gaps
from .structure import (
    Candle, Pivot, StructureBreak, StructureLabel, classify_swings,
    confirmed_fractal_pivots, detect_breaks,
)
from .timeframes import CANONICAL_HIERARCHY, Timeframe


@dataclass(frozen=True)
class MarketStructure:
    timeframe: Timeframe
    direction: str
    pivots: tuple[Pivot, ...]
    labels: tuple[StructureLabel, ...]
    breaks: tuple[StructureBreak, ...]
    liquidity_pools: tuple[LiquidityPool, ...]
    sweeps: tuple[LiquiditySweep, ...]
    fair_value_gaps: tuple[FairValueGap, ...]
    displacements: tuple[Displacement, ...]


@dataclass(frozen=True)
class MarketAnalysis:
    structures: Mapping[Timeframe, MarketStructure]
    decision: EntryDecision
    higher_timeframe_alignment: str


@dataclass(frozen=True)
class MarketStructureShift:
    timestamp: str
    direction: str
    sweep: LiquiditySweep
    displacement: Displacement
    structural_break: StructureBreak


def _direction(labels: Sequence[StructureLabel]) -> str:
    highs = [item.label for item in labels if item.pivot.kind == "HIGH"]
    lows = [item.label for item in labels if item.pivot.kind == "LOW"]
    if not highs or not lows:
        return "unknown"
    latest_high, latest_low = highs[-1], lows[-1]
    if latest_high == "HH" and latest_low == "HL":
        return "bullish"
    if latest_high == "LH" and latest_low == "LL":
        return "bearish"
    return "neutral"


def analyze_timeframe(candles: Sequence[Candle], timeframe: Timeframe) -> MarketStructure:
    """Compute causal structure, liquidity, imbalance and displacement features."""
    if len(candles) < 5:
        raise ValueError(f"{timeframe.value} requires at least five completed candles")
    if any(candles[i].timestamp >= candles[i + 1].timestamp
           for i in range(len(candles) - 1)):
        raise ValueError("candles must be strictly increasing by timestamp")
    pivots = confirmed_fractal_pivots(candles)
    labels = classify_swings(pivots)
    pools = equal_high_low_pools(pivots)
    return MarketStructure(
        timeframe=timeframe,
        direction=_direction(labels),
        pivots=tuple(pivots),
        labels=tuple(labels),
        breaks=tuple(detect_breaks(candles, pivots)),
        liquidity_pools=tuple(pools),
        sweeps=tuple(detect_sweeps(candles, pools)),
        fair_value_gaps=tuple(fair_value_gaps(candles)),
        displacements=tuple(detect_displacements(candles)),
    )


def detect_market_structure_shifts(structure: MarketStructure) -> list[MarketStructureShift]:
    """MSS = sweep, same-direction displacement, then same-direction close break."""
    shifts: list[MarketStructureShift] = []
    index_by_time = {event.timestamp: i for i, event in enumerate(structure.breaks)}
    del index_by_time
    for sweep in structure.sweeps:
        for displacement in structure.displacements:
            if displacement.direction != sweep.direction:
                continue
            if displacement.timestamp < sweep.timestamp:
                continue
            for event in structure.breaks:
                if event.direction != sweep.direction or event.timestamp < displacement.timestamp:
                    continue
                shifts.append(MarketStructureShift(
                    event.timestamp, sweep.direction, sweep, displacement, event
                ))
                break
    return shifts


def analyze_market(candles_by_timeframe: Mapping[str | Timeframe, Sequence[Candle]]) -> MarketAnalysis:
    """Analyze the complete 6M→3M→1W→H4 hierarchy and resolve entry authority."""
    normalized: dict[Timeframe, Sequence[Candle]] = {}
    for timeframe in CANONICAL_HIERARCHY:
        source = candles_by_timeframe.get(timeframe, candles_by_timeframe.get(timeframe.value))
        if source is None:
            raise ValueError(f"missing canonical timeframe: {timeframe.value}")
        normalized[timeframe] = source
    structures = {
        timeframe: analyze_timeframe(normalized[timeframe], timeframe)
        for timeframe in CANONICAL_HIERARCHY
    }
    weekly = structures[Timeframe.WEEKLY].direction
    h4_structure = structures[Timeframe.FOUR_HOUR]
    h4 = h4_structure.direction

    context_directions = [
        structures[Timeframe.SIX_MONTH].direction,
        structures[Timeframe.THREE_MONTH].direction,
    ]
    higher_alignment = (
        "aligned" if all(d in {"unknown", "neutral", weekly} for d in context_directions)
        else "divergent"
    )

    shifts = detect_market_structure_shifts(h4_structure)
    qualifying = [shift for shift in shifts if shift.direction == weekly]
    gaps = [gap for gap in h4_structure.fair_value_gaps if gap.direction == weekly]
    setup_valid = bool(qualifying and gaps)
    selected_gap = gaps[-1] if setup_valid else None
    zone = (selected_gap.lower, selected_gap.upper) if selected_gap else None
    rationale: tuple[str, ...] = ()
    if setup_valid and selected_gap is not None:
        shift = qualifying[-1]
        rationale = (
            f"1W directional authority: {weekly}.",
            f"H4 market structure shift confirmed at {shift.timestamp}.",
            f"H4 {weekly} fair-value gap confirmed at {selected_gap.formed_at}.",
            "MSS includes a reclaimed liquidity pool, displacement and structural close-break.",
        )
    decision = evaluate_entry(
        weekly, h4, setup_valid, zone, rationale,
    )
    return MarketAnalysis(structures, decision, higher_alignment)
