import pytest

from efs.price_delivery import (
    dealing_range, detect_displacements, fair_value_gaps, identify_order_blocks,
)
from efs.structure import Candle
from efs.price_delivery import Displacement


def test_bullish_and_bearish_fair_value_gaps():
    candles = [
        Candle("0", 1.0, 1.01, 0.99, 1.0),
        Candle("1", 1.0, 1.02, 1.0, 1.015),
        Candle("2", 1.03, 1.04, 1.025, 1.035),
        Candle("3", 1.03, 1.035, 1.01, 1.02),
        Candle("4", 1.0, 1.005, 0.98, 0.99),
    ]
    gaps = fair_value_gaps(candles)
    assert any(g.direction == "bullish" for g in gaps)
    assert any(g.direction == "bearish" for g in gaps)


def test_displacement_uses_only_preceding_completed_bodies():
    candles = [Candle(str(i), 1.0, 1.001, 0.999, 1.0002) for i in range(20)]
    candles.append(Candle("20", 1.0, 1.01, 0.999, 1.009))
    events = detect_displacements(candles)
    assert len(events) == 1
    assert events[0].index == 20
    assert events[0].ratio > 1.5


def test_order_block_is_last_opposing_candle_before_displacement():
    candles = [
        Candle("0", 1.0, 1.01, 0.99, 0.995),
        Candle("1", 1.0, 1.01, 0.99, 1.005),
        Candle("2", 1.005, 1.02, 1.0, 1.018),
    ]
    event = Displacement(2, "2", "bullish", 0.013, 0.001, 13.0, True)
    blocks = identify_order_blocks(candles, [event])
    assert len(blocks) == 1
    assert blocks[0].candle_index == 0


def test_dealing_range():
    result = dealing_range(1.2, 1.0)
    assert result["equilibrium"] == pytest.approx(1.1)
    with pytest.raises(ValueError):
        dealing_range(1.0, 1.0)
