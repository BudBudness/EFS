"""Source-attributed macro event records with strict decision-time filtering."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from .structure import _time_order


def _validate_timestamp(value: str, field: str) -> None:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a UTC offset")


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
        _validate_timestamp(self.published_at, "published_at")
        if self.available_at is not None:
            _validate_timestamp(self.available_at, "available_at")
            if _time_order(self.available_at) < _time_order(self.published_at):
                raise ValueError("available_at cannot precede publication")


def events_known_at(events: Sequence[MacroEvent], decision_time: str) -> list[MacroEvent]:
    """Return only events actually available by the decision timestamp."""
    _validate_timestamp(decision_time, "decision_time")
    known = (
        event for event in events
        if _time_order(event.available_at or event.published_at) <= _time_order(decision_time)
    )
    return sorted(
        known,
        key=lambda event: (
            _time_order(event.available_at or event.published_at),
            event.currency,
            event.event,
        ),
    )


def actionable_macro_context(events: Sequence[MacroEvent], decision_time: str) -> list[MacroEvent]:
    """Routine events are retained in the record but excluded from actionable context."""
    return [
        event for event in events_known_at(events, decision_time)
        if event.importance in {EventImportance.CRITICAL, EventImportance.HIGH}
    ]
