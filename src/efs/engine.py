""""Deterministic multi-timeframe EFS analysis orchestration."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace

from .decisions import EntryDecision, evaluate_entry
from .liquidity import LiquidityPool, LiquiditySweep, detect_sweeps, equal_high_low_pools
from .price_delivery import (
    Displacement,
    FairValueGap,
    OrderBlock,
    detect_displacements,
    fair_value_gaps,
    identify_order_blocks,
)
from .structure import (
    Candle,
    Pivot,
    StructureBreak,
    StructureLabel,
    _time_order,
    classify_swings,
    confirmed_fractal_pivots,
    detect_breaks,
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
    order_blocks: tuple[OrderBlock, ...] = ()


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


def _qualified_displacements(
    candles: Sequence[Candle], pivots: Sequence[Pivot], breaks: Sequence[StructureBreak]
) -> tuple[Displacement, ...]:
    raw = detect_displacements(candles)
    return tuple(
        replace(event, structural_break_confirmed=any(
            item.direction == event.direction
            and _time_order(item.timestamp) >= _time_order(event.timestamp)
            for item in breaks
        ))
        for event in raw
    )


def analyze_timeframe(candles: Sequence[Candle], timeframe: Timeframe) -> MarketStructure:
    """Compute causal structure, liquidity, imbalance and break-qualified displacement."""
    if len(candles) < 5:
        raise ValueError(f"{timeframe.value} requires at least five completed candles")
    if any(_time_order(candles[i].timestamp) >= _time_order(candles[i + 1].timestamp)
           for i in range(len(candles) - 1)):
        raise ValueError("candles must be strictly increasing by timestamp")
    pivots = confirmed_fractal_pivots(candles)
    labels = classify_swings(pivots)
    breaks = detect_breaks(candles, pivots)
    pools = equal_high_low_pools(pivots)
    sweeps = detect_sweeps(candles, pools)
    displacements = _qualified_displacements(candles, pivots, breaks)
    return MarketStructure(
        timeframe=timeframe,
        direction=_direction(labels),
        pivots=tuple(pivots),
        labels=tuple(labels),
        breaks=tuple(breaks),
        liquidity_pools=tuple(pools),
        sweeps=tuple(sweeps),
        fair_value_gaps=tuple(fair_value_gaps(candles)),
        displacements=displacements,
        order_blocks=tuple(identify_order_blocks(candles, displacements)),
    )


def detect_market_structure_shifts(structure: MarketStructure) -> list[MarketStructureShift]:
    """Return one MSS per distinct structural break, not one per matching liquidity sweep.

    A break can be supported by several earlier sweeps. Keep the earliest causal
    sweep/displacement chain for that break; retain separate breaks of distinct pivots.
    """
    shifts: list[MarketStructureShift] = []
    seen_breaks: set[tuple[str, str, int, str]] = set()
    ordered_sweeps = sorted(
        structure.sweeps,
        key=lambda item: (
            _time_order(item.timestamp), item.pool.kind, item.pool.level,
            item.pool.pivot_indices,
        ),
    )
    for sweep in ordered_sweeps:
        candidates = sorted(
            (event for event in structure.displacements
             if event.direction == sweep.direction
             and _time_order(event.timestamp) >= _time_order(sweep.timestamp)),
            key=lambda event: (_time_order(event.timestamp), event.index),
        )
        for displacement in candidates:
            later_breaks = sorted(
                (event for event in structure.breaks
                 if event.direction == sweep.direction
                 and _time_order(event.timestamp) >= _time_order(displacement.timestamp)),
                key=lambda event: (
                    _time_order(event.timestamp), event.pivot.index, event.pivot.kind,
                ),
            )
            matched_break = False
            for event in later_breaks:
                identity = (
                    event.timestamp, event.direction, event.pivot.index, event.pivot.kind,
                )
                if identity in seen_breaks:
                    continue
                seen_breaks.add(identity)
                shifts.append(MarketStructureShift(
                    event.timestamp, sweep.direction, sweep, displacement, event
                ))
                matched_break = True
                break
            if matched_break:
                break
    return sorted(
        shifts,
        key=lambda item: (
            _time_order(item.timestamp), item.structural_break.pivot.index,
            item.structural_break.pivot.kind,
        ),
    )


def analyze_market(candles_by_timeframe: Mapping[str | Timeframe, Sequence[Candle]]) -> MarketAnalysis:
    """Analyze 6M→3M→1W→H4 and resolve the approved entry recommendation."""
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

    context_directions = (
        structures[Timeframe.SIX_MONTH].direction,
        structures[Timeframe.THREE_MONTH].direction,
    )
    if any(d not in {"unknown", "neutral", weekly} for d in context_directions):
        higher_alignment = "divergent"
    elif any(d == "unknown" for d in context_directions):
        higher_alignment = "insufficient"
    else:
        higher_alignment = "aligned"

    shifts = detect_market_structure_shifts(h4_structure)
    qualifying = [shift for shift in shifts if shift.direction == weekly]
    gaps = [
        gap for gap in h4_structure.fair_value_gaps
        if gap.direction == weekly and qualifying
        and _time_order(gap.formed_at) >= _time_order(qualifying[-1].timestamp)
    ]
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
    decision = evaluate_entry(weekly, h4, setup_valid, zone, rationale)
    return MarketAnalysis(structures, decision, higher_alignment)
"