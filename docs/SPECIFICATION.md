# EFS Product Specification

## Mission
Provide independent EUR/USD market intelligence, multi-timeframe structural interpretation and evidence-based entry decisions. EFS is an analytical decision-support system, not a broker, execution terminal or trade-management system.

## Instrument
EUR/USD only. Other instruments are out of scope.

## Timeframe hierarchy
- 6M: broad higher-timeframe context.
- 3M: intermediate higher-timeframe context.
- 1W: primary directional authority.
- H4: setup confirmation and entry-analysis authority.
- 6M informs 3M; 3M informs 1W; 1W establishes bias; H4 determines actionable setup status.
- A 1W/H4 directional conflict must produce WAIT.
- No 12M or lower execution timeframe is part of the canonical hierarchy.

## Analytical domains
1. Market structure: confirmed swing highs/lows, HH/HL/LH/LL, internal/external structure, BOS, CHoCH, MSS, continuation, reversal and structural invalidation.
2. Liquidity: BSL, SSL, EQH, EQL, internal/external pools, sweeps, inducement and objectives.
3. Price delivery: FVG, OB, Breaker, Mitigation, Rejection, IFVG, BPR, displacement, premium/discount/equilibrium, dealing ranges and OTE.
4. Macro intelligence: material US/Eurozone central-bank, inflation, employment and growth developments; monetary expectations; geopolitics only when materially relevant to EUR/USD.
5. Entry intelligence: BUY, SELL, WAIT or NO TRADE, with proposed entry price/zone and explicit confirmation state.

## Macro data policy
Classify events Critical, High or Routine; routine events are not actionable intelligence. Preserve source, publication timestamp, affected currency, actual/expected values when available and contemporaneous interpretation. Macro context is not an automatic signal. Historical replay must use information available at the decision timestamp, not later revisions.

## Entry decision contract
- BUY/SELL only when 1W directional authority and H4 setup conditions align and all required evidence is present.
- WAIT when evidence is incomplete, confirmation is pending, or 1W and H4 conflict.
- NO TRADE when the evaluated context is structurally invalid or no qualifying setup exists.
- Any proposed entry must identify its price/zone, rationale, timeframe evidence and invalidation of the analytical thesis. This is not a stop-loss instruction.
- Missing or stale data must never be silently treated as neutral or valid.

## Exclusions
Charting, TradingView, Claude MCP, broker connectivity, OANDA, execution/order placement, stop-loss, take-profit, position sizing, risk limits, trade management, trading sessions, a separate volatility subsystem, 12M, and non-EUR/USD instruments are prohibited scope.

## Independence
No imports, runtime services, schemas, labels, stored decisions, databases or analytical rules may be inherited from Henry's SMC. Public raw market data may be independently reacquired from its original provider with provenance. Any source data must be independently validated before acceptance.
