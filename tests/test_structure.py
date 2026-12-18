from efs.structure import Candle, confirmed_fractal_pivots, structural_break, Pivot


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


def test_structural_break_uses_close_not_wick():
    pivot = Pivot(1, "1", 1.2, "HIGH", "3")
    wick_only = Candle("4", 1.1, 1.21, 1.09, 1.19)
    close_break = Candle("5", 1.1, 1.22, 1.09, 1.21)
    assert not structural_break(wick_only, pivot, "up")
    assert structural_break(close_break, pivot, "up")
