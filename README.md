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

## Development status

This repository is the EFS migration baseline. The specification and interfaces are being established before full engine implementation. No empirical accuracy or profitability claim is made by passing software tests.
