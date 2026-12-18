from efs.timeframes import CANONICAL_HIERARCHY, Timeframe, directional_conflict, entry_authority


def test_canonical_hierarchy_contains_only_four_approved_timeframes():
    assert CANONICAL_HIERARCHY == (
        Timeframe.SIX_MONTH, Timeframe.THREE_MONTH, Timeframe.WEEKLY, Timeframe.FOUR_HOUR
    )


def test_weekly_h4_conflict_requires_wait():
    assert directional_conflict("bullish", "bearish")
    assert entry_authority("bullish", "bearish") == "WAIT"


def test_unknown_or_neutral_context_waits():
    assert entry_authority("unknown", "bullish") == "WAIT"
    assert entry_authority("bullish", "neutral") == "WAIT"


def test_aligned_context_is_not_itself_a_trade_signal():
    assert entry_authority("bullish", "bullish") == "ALIGNED"
