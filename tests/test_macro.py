from efs.macro import (
    EventImportance,
    MacroEvent,
    actionable_macro_context,
    events_known_at,
)


def test_future_publication_is_not_visible_to_historical_decision():
    events = [
        MacroEvent("CPI", "USD", EventImportance.CRITICAL, "2024-01-11T13:30:00Z", "BLS"),
        MacroEvent("ECB rate", "EUR", EventImportance.HIGH, "2024-01-10T12:15:00Z", "ECB"),
    ]
    known = events_known_at(events, "2024-01-10T13:00:00Z")
    assert [event.event for event in known] == ["ECB rate"]


def test_delayed_data_availability_uses_available_at():
    event = MacroEvent(
        "Inflation revision", "EUR", EventImportance.HIGH,
        "2024-02-01T09:00:00Z", "Eurostat",
        available_at="2024-02-01T10:00:00Z",
    )
    assert events_known_at([event], "2024-02-01T09:30:00Z") == []
    assert events_known_at([event], "2024-02-01T10:00:00Z") == [event]


def test_routine_event_is_not_actionable():
    routine = MacroEvent("Routine release", "USD", EventImportance.ROUTINE,
                         "2024-01-01T00:00:00Z", "Source")
    assert actionable_macro_context([routine], "2024-01-02T00:00:00Z") == []
