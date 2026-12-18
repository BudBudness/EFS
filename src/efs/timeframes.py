"""Canonical EFS timeframe hierarchy and authority checks."""

from enum import StrEnum


class Timeframe(StrEnum):
    SIX_MONTH = "6M"
    THREE_MONTH = "3M"
    WEEKLY = "1W"
    FOUR_HOUR = "H4"


CANONICAL_HIERARCHY = (
    Timeframe.SIX_MONTH,
    Timeframe.THREE_MONTH,
    Timeframe.WEEKLY,
    Timeframe.FOUR_HOUR,
)


def directional_conflict(weekly_bias: str, h4_direction: str) -> bool:
    """Return True only when both directions are known and directly opposed."""
    valid = {"bullish", "bearish", "neutral", "unknown"}
    if weekly_bias not in valid or h4_direction not in valid:
        raise ValueError("bias values must be bullish, bearish, neutral, or unknown")
    return {weekly_bias, h4_direction} == {"bullish", "bearish"}


def entry_authority(weekly_bias: str, h4_direction: str) -> str:
    """Resolve directional authority without generating a trade signal."""
    if directional_conflict(weekly_bias, h4_direction):
        return "WAIT"
    if weekly_bias in {"unknown", "neutral"} or h4_direction in {"unknown", "neutral"}:
        return "WAIT"
    return "ALIGNED"
