"""EFS recommendation vocabulary and strict timeframe-authority contract."""

from dataclasses import dataclass
from enum import StrEnum
from math import isfinite


class Recommendation(StrEnum):
    BUY = "BUY"
    SELL = "SELL"
    WAIT = "WAIT"
    NO_TRADE = "NO TRADE"


@dataclass(frozen=True)
class EntryDecision:
    recommendation: Recommendation
    entry_zone: tuple[float, float] | None
    rationale: tuple[str, ...]
    weekly_bias: str
    h4_direction: str
    rulebook_version: str = "1.0-baseline"

    def __post_init__(self) -> None:
        valid = {"bullish", "bearish", "neutral", "unknown"}
        if self.weekly_bias not in valid or self.h4_direction not in valid:
            raise ValueError("bias values must be bullish, bearish, neutral, or unknown")
        if self.entry_zone is not None:
            if len(self.entry_zone) != 2 or not all(isfinite(x) for x in self.entry_zone):
                raise ValueError("entry_zone must contain two finite prices")
            if self.entry_zone[0] > self.entry_zone[1]:
                raise ValueError("entry_zone lower bound must not exceed upper bound")
        if self.recommendation in {Recommendation.BUY, Recommendation.SELL}:
            expected = "bullish" if self.recommendation == Recommendation.BUY else "bearish"
            if self.weekly_bias != expected or self.h4_direction != expected:
                raise ValueError("BUY/SELL requires aligned 1W and H4 directional authority")
            if self.entry_zone is None:
                raise ValueError("BUY/SELL decisions require a proposed entry zone")
            if not self.rationale or any(not item.strip() for item in self.rationale):
                raise ValueError("BUY/SELL decisions require non-empty evidence rationale")
        if not self.rulebook_version.strip():
            raise ValueError("rulebook_version is required")
