# EFS — EUR/USD Framework for Structure

Independent EUR/USD market-intelligence, structural-analysis and entry-decision framework.

EFS studies multi-timeframe market structure, liquidity, institutional price-delivery concepts and material macroeconomic intelligence. It may classify an opportunity as **BUY**, **SELL**, **WAIT** or **NO TRADE**, and identify a proposed entry price/zone when justified. It does not execute trades or manage positions.

## Canonical timeframe authority

| Timeframe | Authority |
|---|---|
| 6M | Broad context |
| 3M | Intermediate context |
| 1W | Primary directional authority |
| H4 | Setup confirmation and entry-analysis authority |

Hierarchy: 6M informs 3M; 3M informs 1W; 1W establishes directional bias; H4 determines whether a setup is actionable. A conflict between 1W and H4 results in WAIT.

## Scope

- EUR/USD only.
- Deterministic structure, liquidity and price-delivery analysis.
- Important US and Eurozone macroeconomic intelligence.
- Independent historical research, replay, backtesting and performance validation.
- Entry recommendation only; no order execution.

## Explicit exclusions

No charting subsystem, TradingView, Claude MCP, broker integration, OANDA, order placement, stop-loss, take-profit, position sizing, risk-limit or trade-management functionality, trading-session subsystem, separate volatility subsystem, 12M timeframe, or other instruments. No runtime, code, labels, databases or analytical-rule dependency on Henry's former SMC project.

## Historical data

Primary: public Dukascopy feed using `dukascopy-node`; AWS credentials are not required. HistData may be used as a separately identified comparison source. Never silently blend provider datasets. Every acquired dataset must carry provider, instrument, timeframe, UTC range, retrieval time, schema/version and SHA-256 provenance.

Acquire a bounded M1 range with `bash scripts/acquire_dukascopy.sh YYYY-MM-DD YYYY-MM-DD` (end date exclusive). Validate and analyze it with `python scripts/analyze_eurusd.py data/raw/dukascopy/eurusd-m1-bid-START-END.csv --output reports/generated/analysis.json`.

## Implemented analytical core

- Confirmed two-left/two-right fractal pivots with strict availability-time enforcement.
- HH/HL/LH/LL swing classification and causal BOS/CHoCH transitions.
- Equal-high/equal-low liquidity pools and reclaim-confirmed BSL/SSL sweeps.
- Three-candle FVGs, median-body displacement and break-qualified order-block candidates.
- UTC OHLC aggregation from a single source series into H4, 1W, 3M and 6M.
- Timestamp-safe macro event records and historical decision-time filtering.
- Multi-timeframe analysis orchestration with 1W/H4 directional authority and BUY/SELL/WAIT/NO TRADE resolution.

## Development and validation status

The deterministic analytical core and unit-test suite are under active implementation. Public Dukascopy download execution, full historical replay, independent expert labels, walk-forward testing and locked holdout validation have not yet been completed. Passing software tests does not establish analytical accuracy or profitability. See [the validation plan](docs/VALIDATION.md).
