"""Reference-label classification metrics and deterministic replay checks."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import isclose

from .decisions import Recommendation

LABELS = tuple(item.value for item in Recommendation)


@dataclass(frozen=True)
class DecisionLabel:
    timestamp: str
    predicted: str
    reference: str

    def __post_init__(self) -> None:
        if self.predicted not in LABELS or self.reference not in LABELS:
            raise ValueError(f"labels must be one of {LABELS}")
        if not self.timestamp:
            raise ValueError("timestamp is required")


@dataclass(frozen=True)
class ClassMetrics:
    precision: float
    recall: float
    f1: float
    support: int


@dataclass(frozen=True)
class ValidationReport:
    sample_count: int
    accuracy: float
    cohens_kappa: float
    per_class: dict[str, ClassMetrics]
    confusion_matrix: dict[str, dict[str, int]]


def classification_report(records: Sequence[DecisionLabel]) -> ValidationReport:
    """Compute fixed-label confusion matrix, per-class metrics and Cohen's kappa."""
    if not records:
        raise ValueError("at least one independently labelled decision is required")
    ordered = sorted(records, key=lambda item: item.timestamp)
    if list(records) != ordered:
        raise ValueError("decision labels must be supplied in chronological order")
    if len({item.timestamp for item in records}) != len(records):
        raise ValueError("decision timestamps must be unique")

    matrix = {actual: {predicted: 0 for predicted in LABELS} for actual in LABELS}
    for item in records:
        matrix[item.reference][item.predicted] += 1

    total = len(records)
    correct = sum(matrix[label][label] for label in LABELS)
    actual_counts = {label: sum(matrix[label].values()) for label in LABELS}
    predicted_counts = {
        label: sum(matrix[actual][label] for actual in LABELS) for label in LABELS
    }
    metrics: dict[str, ClassMetrics] = {}
    for label in LABELS:
        tp = matrix[label][label]
        fp = predicted_counts[label] - tp
        fn = actual_counts[label] - tp
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        metrics[label] = ClassMetrics(precision, recall, f1, actual_counts[label])

    observed = correct / total
    expected = sum(actual_counts[label] * predicted_counts[label] for label in LABELS) / (total ** 2)
    kappa = 1.0 if isclose(observed, 1.0) and isclose(expected, 1.0) else (
        (observed - expected) / (1.0 - expected) if not isclose(expected, 1.0) else 0.0
    )
    return ValidationReport(total, observed, kappa, metrics, matrix)


def deterministic_replay(first: Sequence[str], second: Sequence[str]) -> bool:
    """Return True only when repeated chronological decision outputs match exactly."""
    return tuple(first) == tuple(second)
