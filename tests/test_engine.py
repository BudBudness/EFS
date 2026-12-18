from efs.engine import analyze_timeframe, detect_market_structure_shifts
from efs.structure import Candle
from efs.timeframes import Timeframe


def test_timeframe_analysis_builds_confirmed_structure_and_features():
    candles = [
        Candle(str(i), 1.0, high, low, close)
        for i, (high, low, close) in enumerate([
            (1.01, 0.99, 1.00), (1.02, 0.98, 1.01), (1.04, 0.97, 1.02),
            (1.03, 0.98, 1.01), (1.02, 0.99, 1.00), (1.01, 1.00, 1.005),
            (1.03, 0.995, 1.02),
        ])
    ]
    result = analyze_timeframe(candles, Timeframe.FOUR_HOUR)
    assert result.timeframe == Timeframe.FOUR_HOUR
    assert result.pivots
    assert result.labels
    assert isinstance(result.direction, str)


def test_timeframe_analysis_rejects_unordered_candles():
    candles = [
        Candle("2", 1, 1.1, 0.9, 1),
        Candle("1", 1, 1.1, 0.9, 1),
        Candle("3", 1, 1.1, 0.9, 1),
        Candle("4", 1, 1.1, 0.9, 1),
        Candle("5", 1, 1.1, 0.9, 1),
    ]
    import pytest
    with pytest.raises(ValueError):
        analyze_timeframe(candles, Timeframe.FOUR_HOUR)


def test_market_structure_shift_requires_combined_evidence():
    from efs.engine import MarketStructure
    from efs.liquidity import LiquidityPool, LiquiditySweep
    from efs.price_delivery import Displacement
    from efs.structure import Pivot, StructureBreak

    pivot = Pivot(1, "1", 1.1, "HIGH", "3")
    pool = LiquidityPool("SSL", 1.0, (1, 2), "3", 2.0)
    sweep = LiquiditySweep(pool, "4", "bullish", 0.99, 1.01)
    displacement = Displacement(5, "5", "bullish", 0.01, 0.002, 5.0)
    event = StructureBreak("6", "bullish", pivot, 1.11, "BOS")
    structure = MarketStructure(
        Timeframe.FOUR_HOUR, "bullish", (pivot,), (), (event,), (pool,),
        (sweep,), (), (displacement,)
    )
    shifts = detect_market_structure_shifts(structure)
    assert len(shifts) == 1
    assert shifts[0].timestamp == "6"

def test_full_hierarchy_requires_all_canonical_timeframes_and_waits_without_structure():
    import pytest

    from efs.decisions import Recommendation
    from efs.engine import analyze_market

    candles = [
        Candle(str(i), 1.0, 1.01, 0.99, 1.0)
        for i in range(6)
    ]
    with pytest.raises(ValueError):
        analyze_market({"1W": candles, "H4": candles})
    result = analyze_market({"6M": candles, "3M": candles, "1W": candles, "H4": candles})
    assert result.decision.recommendation == Recommendation.WAIT
    assert result.higher_timeframe_alignment == "insufficient"

def test_market_structure_shifts_deduplicate_repeated_support_for_same_break():
    from efs.engine import MarketStructure
    from efs.liquidity import LiquidityPool, LiquiditySweep
    from efs.price_delivery import Displacement
    from efs.structure import Pivot, StructureBreak

    pivot = Pivot(1, "1", 1.1, "HIGH", "3")
    pool = LiquidityPool("SSL", 1.0, (1, 2), "3", 2.0)
    sweep = LiquiditySweep(pool, "4", "bullish", 0.99, 1.01)
    displacement = Displacement(5, "5", "bullish", 0.01, 0.002, 5.0)
    event = StructureBreak("6", "bullish", pivot, 1.11, "BOS")
    structure = MarketStructure(
        Timeframe.FOUR_HOUR, "bullish", (pivot,), (), (event,), (pool,),
        (sweep, sweep), (), (displacement,)
    )

    shifts = detect_market_structure_shifts(structure)
    assert len(shifts) == 1
    assert shifts[0].structural_break == event


def test_market_structure_shifts_preserve_distinct_pivots_broken_on_same_candle():
    from efs.engine import MarketStructure
    from efs.liquidity import LiquidityPool, LiquiditySweep
    from efs.price_delivery import Displacement
    from efs.structure import Pivot, StructureBreak

    first = Pivot(1, "1", 1.1, "HIGH", "3")
    second = Pivot(2, "2", 1.2, "HIGH", "3")
    pool = LiquidityPool("SSL", 1.0, (1, 2), "3", 2.0)
    first_sweep = LiquiditySweep(pool, "4", "bullish", 0.99, 1.01)
    second_sweep = LiquiditySweep(pool, "4", "bullish", 0.99, 1.01)
    displacement = Displacement(5, "5", "bullish", 0.01, 0.002, 5.0)
    breaks = (
        StructureBreak("6", "bullish", first, 1.21, "BOS"),
        StructureBreak("6", "bullish", second, 1.21, "BOS"),
    )
    structure = MarketStructure(
        Timeframe.FOUR_HOUR, "bullish", (first, second), (), breaks, (pool,),
        (first_sweep, second_sweep), (), (displacement,)
    )

    shifts = detect_market_structure_shifts(structure)
    assert len(shifts) == 2
    assert {item.structural_break.pivot.index for item in shifts} == {1, 2}


def test_repeated_market_analysis_is_deterministic():
    from efs.engine import analyze_market

    candles = [
        Candle(str(i), 1.0, 1.01, 0.99, 1.0)
        for i in range(8)
    ]
    source = {"6M": candles, "3M": candles, "1W": candles, "H4": candles}

    first = analyze_market(source)
    second = analyze_market(source)

    assert first == second
    for timeframe in first.structures:
        assert first.structures[timeframe].breaks == second.structures[timeframe].breaks
        assert detect_market_structure_shifts(first.structures[timeframe]) == (
            detect_market_structure_shifts(second.structures[timeframe])
        )

def test_market_structure_shifts_deduplicate_repeated_support_for_same_break():
    from efs.engine import MarketStructure
    from efs.liquidity import LiquidityPool, LiquiditySweep
    from efs.price_delivery import Displacement
    from efs.structure import Pivot, StructureBreak

    pivot = Pivot(1, "1", 1.1, "HIGH", "3")
    pool = LiquidityPool("SSL", 1.0, (1, 2), "3", 2.0)
    sweep = LiquiditySweep(pool, "4", "bullish", 0.99, 1.01)
    displacement = Displacement(5, "5", "bullish", 0.01, 0.002, 5.0)
    event = StructureBreak("6", "bullish", pivot, 1.11, "BOS")
    structure = MarketStructure(
        Timeframe.FOUR_HOUR, "bullish", (pivot,), (), (event,), (pool,),
        (sweep, sweep), (), (displacement,)
    )

    shifts = detect_market_structure_shifts(structure)
    assert len(shifts) == 1
    assert shifts[0].structural_break == event


def test_market_structure_shifts_preserve_distinct_pivots_broken_on_same_candle():
    from efs.engine import MarketStructure
    from efs.liquidity import LiquidityPool, LiquiditySweep
    from efs.price_delivery import Displacement
    from efs.structure import Pivot, StructureBreak

    first = Pivot(1, "1", 1.1, "HIGH", "3")
    second = Pivot(2, "2", 1.2, "HIGH", "3")
    pool = LiquidityPool("SSL", 1.0, (1, 2), "3", 2.0)
    first_sweep = LiquiditySweep(pool, "4", "bullish", 0.99, 1.01)
    second_sweep = LiquiditySweep(pool, "4", "bullish", 0.99, 1.01)
    displacement = Displacement(5, "5", "bullish", 0.01, 0.002, 5.0)
    breaks = (
        StructureBreak("6", "bullish", first, 1.21, "BOS"),
        StructureBreak("6", "bullish", second, 1.21, "BOS"),
    )
    structure = MarketStructure(
        Timeframe.FOUR_HOUR, "bullish", (first, second), (), breaks, (pool,),
        (first_sweep, second_sweep), (), (displacement,)
    )

    shifts = detect_market_structure_shifts(structure)
    assert len(shifts) == 2
    assert {item.structural_break.pivot.index for item in shifts} == {1, 2}


def test_repeated_market_analysis_is_deterministic():
    from efs.engine import analyze_market

    candles = [
        Candle(str(i), 1.0, 1.01, 0.99, 1.0)
        for i in range(8)
    ]
    source = {"6M": candles, "3M": candles, "1W": candles, "H4": candles}

    first = analyze_market(source)
    second = analyze_market(source)

    assert first == second
    for timeframe in first.structures:
        assert first.structures[timeframe].breaks == second.structures[timeframe].breaks
        assert detect_market_structure_shifts(first.structures[timeframe]) == (
            detect_market_structure_shifts(second.structures[timeframe])
        )

