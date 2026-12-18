import pytest

from efs.liquidity import detect_sweeps, equal_high_low_pools
from efs.structure import Candle, Pivot


def test_equal_high_pool_and_bsl_sweep():
    pivots = [
        Pivot(1, "1", 1.1000, "HIGH", "3"),
        Pivot(5, "5", 1.1001, "HIGH", "7"),
    ]
    pools = equal_high_low_pools(pivots, tolerance_pips=2.0)
    assert len(pools) == 1
    assert pools[0].kind == "BSL"
    sweep = Candle("8", 1.0990, 1.1004, 1.0988, 1.0995)
    events = detect_sweeps([sweep], pools)
    assert len(events) == 1
    assert events[0].direction == "bearish"


def test_equal_low_pool_and_ssl_sweep():
    pivots = [
        Pivot(1, "1", 1.0900, "LOW", "3"),
        Pivot(5, "5", 1.0901, "LOW", "7"),
    ]
    pools = equal_high_low_pools(pivots)
    sweep = Candle("8", 1.0910, 1.0912, 1.0898, 1.0905)
    events = detect_sweeps([sweep], pools)
    assert len(events) == 1
    assert events[0].direction == "bullish"


def test_invalid_tolerance_rejected():
    with pytest.raises(ValueError):
        equal_high_low_pools([], tolerance_pips=-1)
