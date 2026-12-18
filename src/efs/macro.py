"""Source-attributed macro event records with strict decision-time filtering."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum


class EventImportance(StrEnum):
    CRITICAL = "critical"
    HIGH = "high"
    ROUTINE = "routine"


@dataclass(frozen=True)
class MacroEvent:
    event: str
    currency: str
    importance: EventImportance
    published_at: str
    source: str
    actual: float | None = None
    consensus: float | None = None
    previous: float | None = None
    available_at: str | None = None

    def __post_init__(self) -> None:
        if not self.event.strip() or not self.source.strip():
            raise ValueError("event and source are required")
        if self.currency not in {"USD", "EUR"}:
            raise ValueError("EFS macro currency must be USD or EUR")
        if not self.published_at:
            raise ValueError("published_at is required")
        if self.available_at is not None and self.available_at < self.published_at:
            raise ValueError("available_at cannot precede publication")


def events_known_at(events: Sequence[MacroEvent], decision_time: str) -> list[MacroEvent]:
    """Return only events actually available by the decision timestamp."""
    return sorted(
        (event for event in events
         if (event.available_at or event.published_at) <= decision_time),
        key=lambda event: (event.available_at or event.published_at, event.currency, event.event)
    )


def actionable_macro_context(events: Sequence[MacroEvent], decision_time: str) -> list[MacroEvent]:
    """Routine events are retained in the record but excluded from actionable context."""
    return [
        event for event in events_known_at(events, decision_time)
        if event.importance in {EventImportance.CRITICAL, EventImportance.HIGH}
    ]
