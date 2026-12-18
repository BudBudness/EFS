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


@pytest.mark.parametrize("recommendation,weekly,h4", [
    (Recommendation.BUY, "bullish", "bearish"),
    (Recommendation.BUY, "bearish", "bullish"),
    (Recommendation.SELL, "bearish", "bullish"),
    (Recommendation.SELL, "bullish", "bearish"),
    (Recommendation.BUY, "unknown", "bullish"),
])
def test_directional_recommendation_requires_aligned_authority(recommendation, weekly, h4):
    with pytest.raises(ValueError):
        EntryDecision(recommendation, (1.1, 1.2), ("evidence",), weekly, h4)


def test_aligned_buy_sell_are_valid():
    EntryDecision(Recommendation.BUY, (1.1, 1.2), ("structure",), "bullish", "bullish")
    EntryDecision(Recommendation.SELL, (1.1, 1.2), ("structure",), "bearish", "bearish")
