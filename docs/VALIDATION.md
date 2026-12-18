# EFS Empirical Validation Plan

Software tests establish implementation behavior; they do not establish analytical accuracy or profitability.

## Historical design
Proposed chronological partitions:
- Development: 2003–2015.
- Validation: 2016–2020.
- Locked out-of-sample holdout: 2021–2026-11.
- Supplement with rolling walk-forward evaluation.

Do not tune against the locked holdout. Preserve a decision-time information boundary for market and macro data.

## Proposed acceptance targets (not yet measured)
- Deterministic replay: 100%.
- Expert-label agreement: Cohen's kappa >= 0.80.
- Structural precision >= 85%, recall >= 80%.
- Liquidity precision >= 85%.
- Entry-rule reproducibility >= 95%.
- Timeframe-authority violations: 0.
- Look-ahead leakage: 0.
- Unexplained missing decisions: 0.

These are analytical quality targets, not return or profitability guarantees.

## Implemented validation tooling\n\n`efs.validation.classification_report` computes a fixed four-class confusion matrix, per-class precision/recall/F1, accuracy and Cohen's kappa from chronologically ordered independent labels. `deterministic_replay` checks exact output reproducibility. These functions are measurement tooling only; no expert-labelled dataset or measured EFS accuracy result is currently present.\n\n## Evidence requirements
Versioned raw data, provider provenance, UTC timestamps, checksums, data-quality reports, frozen rulebook/configuration, independent reference labels, confusion matrices, precision/recall, agreement statistics, error taxonomy, out-of-sample reports and walk-forward results.

## Data providers
Dukascopy public feed via dukascopy-node is the primary source. HistData is an independent comparison source only. Keep source datasets and derived results segregated; do not blend them without an explicit, documented reconciliation protocol.
