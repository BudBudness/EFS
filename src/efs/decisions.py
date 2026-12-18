"""EFS recommendation vocabulary and output contract."""

from dataclasses import dataclass
from enum import StrEnum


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
        if self.recommendation in {Recommendation.BUY, Recommendation.SELL}:
            if self.entry_zone is None:
                raise ValueError("BUY/SELL decisions require a proposed entry zone")
            if not self.rationale:
                raise ValueError("BUY/SELL decisions require evidence rationale")
        if self.entry_zone is not None and self.entry_zone[0] > self.entry_zone[1]:
            raise ValueError("entry_zone lower bound must not exceed upper bound")
