import pytest

from efs.validation import DecisionLabel, classification_report, deterministic_replay


def test_classification_report_computes_perfect_agreement():
    records = [
        DecisionLabel("2024-01-01T00:00:00Z", "BUY", "BUY"),
        DecisionLabel("2024-01-02T00:00:00Z", "SELL", "SELL"),
        DecisionLabel("2024-01-03T00:00:00Z", "WAIT", "WAIT"),
        DecisionLabel("2024-01-04T00:00:00Z", "NO TRADE", "NO TRADE"),
    ]
    report = classification_report(records)
    assert report.sample_count == 4
    assert report.accuracy == 1.0
    assert report.cohens_kappa == 1.0


def test_classification_report_detects_disagreement():
    records = [
        DecisionLabel("1", "BUY", "BUY"),
        DecisionLabel("2", "BUY", "SELL"),
        DecisionLabel("3", "WAIT", "WAIT"),
    ]
    report = classification_report(records)
    assert report.accuracy == pytest.approx(2 / 3)
    assert report.per_class["SELL"].recall == 0.0


def test_classification_requires_chronological_unique_labels():
    with pytest.raises(ValueError):
        classification_report([
            DecisionLabel("2", "BUY", "BUY"),
            DecisionLabel("1", "BUY", "BUY"),
        ])
    with pytest.raises(ValueError):
        classification_report([
            DecisionLabel("1", "BUY", "BUY"),
            DecisionLabel("1", "BUY", "BUY"),
        ])


def test_deterministic_replay_is_exact():
    assert deterministic_replay(["BUY", "WAIT"], ["BUY", "WAIT"])
    assert not deterministic_replay(["BUY", "WAIT"], ["BUY", "SELL"])
