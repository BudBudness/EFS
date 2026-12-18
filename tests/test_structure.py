import pytest

from efs.structure import (
    Candle,
    Pivot,
    classify_swings,
    confirmed_fractal_pivots,
    detect_breaks,
    structural_break,
)


def test_fractal_is_only_available_after_two_right_candles():
    candles = [
        Candle(str(i), 1, h, l, 1)
        for i, (h, l) in enumerate([
            (2, 1), (3, 1), (5, 0), (4, 1), (3, 1), (2, 1)
        ])
    ]
    pivots = confirmed_fractal_pivots(candles)
    high = next(p for p in pivots if p.kind == "HIGH")
    assert high.index == 2
    assert high.confirmed_at == "4"


def test_structural_break_uses_close_and_never_preconfirmation_data():
    pivot = Pivot(1, "1", 1.2, "HIGH", "3")
    wick_only = Candle("4", 1.1, 1.21, 1.09, 1.19)
    close_break = Candle("5", 1.1, 1.22, 1.09, 1.21)
    before_confirmation = Candle("2", 1.1, 1.22, 1.09, 1.21)
    at_confirmation = Candle("3", 1.1, 1.22, 1.09, 1.21)
    assert not structural_break(wick_only, pivot, "up")
    assert not structural_break(before_confirmation, pivot, "up")
    assert not structural_break(at_confirmation, pivot, "up")
    assert structural_break(close_break, pivot, "up")


def test_break_direction_must_match_pivot_type():
    pivot = Pivot(1, "1", 1.2, "HIGH", "3")
    candle = Candle("4", 1.1, 1.22, 1.09, 1.21)
    assert not structural_break(candle, pivot, "down")


def test_swing_classification_and_choch():
    pivots = [
        Pivot(2, "2", 1.2, "HIGH", "4"),
        Pivot(5, "5", 1.1, "LOW", "7"),
        Pivot(8, "8", 1.3, "HIGH", "10"),
        Pivot(11, "11", 1.15, "LOW", "13"),
    ]
    labels = classify_swings(pivots)
    assert [item.label for item in labels] == ["SH", "SL", "HH", "HL"]
    candles = [Candle("14", 1.1, 1.16, 1.09, 1.12)]
    events = detect_breaks(candles, pivots, established_direction="bullish")
    assert len(events) == 1
    assert events[0].kind == "CHoCH"
    assert events[0].direction == "bearish"


def test_invalid_ohlc_rejected():
    with pytest.raises(ValueError):
        Candle("1", 1.2, 1.1, 1.0, 1.15)


def test_pivot_confirmation_uses_right_candle_close_availability():
    candles = [
        Candle(str(i), 1, high, low, 1, str(i + 1))
        for i, (high, low) in enumerate([
            (2, 1), (3, 1), (5, 0), (4, 1), (3, 1), (2, 1)
        ])
    ]
    high = next(p for p in confirmed_fractal_pivots(candles) if p.kind == "HIGH")
    assert high.confirmed_at == "5"
    at_confirmation = Candle("4", 1, 6, 0.9, 5.5, "5")
    after_confirmation = Candle("6", 1, 6, 0.9, 5.5, "7")
    assert not structural_break(at_confirmation, high, "up")
    assert structural_break(after_confirmation, high, "up")
