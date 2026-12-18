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

def evaluate_entry(
    weekly_bias: str,
    h4_direction: str,
    setup_valid: bool,
    entry_zone: tuple[float, float] | None = None,
    rationale: tuple[str, ...] = (),
    thesis_invalidated: bool = False,
) -> EntryDecision:
    """Resolve the approved BUY/SELL/WAIT/NO TRADE vocabulary deterministically."""
    if weekly_bias not in {"bullish", "bearish", "neutral", "unknown"}:
        raise ValueError("invalid weekly bias")
    if h4_direction not in {"bullish", "bearish", "neutral", "unknown"}:
        raise ValueError("invalid H4 direction")
    if thesis_invalidated:
        return EntryDecision(Recommendation.NO_TRADE, None,
                             ("Analytical thesis invalidated.",), weekly_bias, h4_direction)
    if weekly_bias != h4_direction or weekly_bias in {"neutral", "unknown"}:
        return EntryDecision(Recommendation.WAIT, None,
                             ("1W and H4 authority are not directionally aligned.",),
                             weekly_bias, h4_direction)
    if not setup_valid:
        return EntryDecision(Recommendation.NO_TRADE, None,
                             ("No qualifying H4 setup is present.",),
                             weekly_bias, h4_direction)
    recommendation = Recommendation.BUY if weekly_bias == "bullish" else Recommendation.SELL
    return EntryDecision(recommendation, entry_zone, rationale, weekly_bias, h4_direction)
