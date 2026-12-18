import pytest
from efs.decisions import EntryDecision, Recommendation


def test_buy_sell_require_entry_zone_and_evidence():
    with pytest.raises(ValueError):
        EntryDecision(Recommendation.BUY, None, ("weekly and H4 aligned",), "bullish", "bullish")
    with pytest.raises(ValueError):
        EntryDecision(Recommendation.SELL, (1.1, 1.2), (), "bearish", "bearish")


def test_entry_zone_bounds_are_ordered():
    with pytest.raises(ValueError):
        EntryDecision(Recommendation.BUY, (1.2, 1.1), ("evidence",), "bullish", "bullish")
