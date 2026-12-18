# EFS Analytical Engine

## Implemented deterministic primitives

- Candle open time and data-availability time are separate. Five-candle fractals require two completed right-side candles before pivot availability.
- Structural breaks require a completed close strictly after pivot confirmation. Wick-only breaks are ignored. Structural, liquidity, FVG and displacement events are timestamped at candle availability, not candle open.
- Swing labels are assigned against the preceding confirmed pivot of the same type.
- BOS/CHoCH state transitions are processed chronologically; after an opposing CHoCH, the active direction changes.
- BSL/SSL pools are clustered from same-side confirmed pivots using a configurable pip tolerance (2.0 pips baseline).
- A sweep requires penetration and a completed reclaim close.
- FVGs use the three-candle non-overlap definition.
- Displacement compares the current body against the median of the preceding 20 completed bodies (1.5x baseline).
- Order-block candidates are emitted only when a same-direction structural close-break occurs at or after the displacement.
- MSS requires a liquidity sweep, same-direction displacement and subsequent same-direction structural close-break.
- Entry-zone candidates are taken from same-direction FVGs formed after the qualifying H4 MSS.

## Multi-timeframe authority

The engine requires 6M, 3M, 1W and H4 candle series. 6M/3M are contextual; 1W is the directional authority; H4 determines whether the setup is actionable. BUY/SELL is rejected unless 1W and H4 agree. Missing canonical timeframe data raises an error instead of being treated as neutral.

## Data acquisition and execution\n\n`scripts/acquire_dukascopy.sh FROM TO` invokes the pinned `dukascopy-node` 1.52.0 CLI for bid-side EUR/USD M1 candles, uses bounded batches, retries and a local cache, then validates the resulting CSV and writes a SHA-256 provenance manifest. `scripts/analyze_eurusd.py` derives the four canonical timeframes from that one M1 source and emits a JSON structural analysis. Raw datasets and generated reports are git-ignored.\n\n## Data integrity

Canonical aggregation accepts strictly ordered, unique, timezone-aware UTC source candles. It does not synthesize missing bars and omits a target period until its period-end availability timestamp has passed. Dataset manifests require EUR/USD identity, provider, UTC range, retrieval time, schema version and SHA-256 digest. Macro events preserve source and availability timestamps; an event is invisible to historical analysis before its availability time.

## Explicit limitations

The current code is a deterministic analytical baseline, not a fully calibrated institutional market model. Breaker, mitigation, rejection, IFVG, BPR, OTE and inducement lifecycle logic are not implemented as decision-triggering classifications. Macro event ingestion is a provenance-safe record/filter layer, not a live economic-calendar connector. The public Dukascopy acquisition path, complete historical replay, independent expert labels, walk-forward evaluation and locked holdout results remain unverified. No predictive accuracy or profitability claim is made.
