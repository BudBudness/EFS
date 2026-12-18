# EFS Deterministic Rulebook — Baseline

This is the initial rule baseline, not a claim of empirical validation. Parameter values marked baseline must be frozen before a validation run and may only be changed through versioned change control.

## Swing points
A swing high/low is a five-candle fractal: the candidate candle exceeds the highs / undercuts the lows of the two candles on either side. A pivot becomes knowable only after the two right-side candles close. No pivot may be used before its confirmation timestamp.

## Structure labels
Classify confirmed swing highs and lows relative to the preceding confirmed swing of the same type: HH, LH, HL or LL. Maintain internal and external structure as separately scoped series; do not infer a break from an unconfirmed pivot.

## BOS and CHoCH
- BOS: a completed candle closes beyond the relevant confirmed structural swing in the established direction.
- CHoCH: a completed candle closes beyond the relevant opposing confirmed swing against the established structural direction.
- Wick-only penetration is not a structural break.

## MSS
MSS requires an opposing liquidity event or structural failure, qualifying displacement, and a completed close beyond opposing structure. All components must be timestamped and independently evidenced.

## Liquidity
- EQH/EQL baseline tolerance: 2.0 pips; freeze and validate before use.
- A sweep requires price to trade through an identified pool and a completed candle to reclaim the pool.
- Inducement requires an internal liquidity event preceding an external objective and subsequent evidence of delivery toward that objective. Do not label inducement retrospectively without recording the decision-time evidence.

## Displacement and FVG
- Displacement baseline: candle body at least 1.5 times the median body of the preceding 20 completed candles, plus a qualifying structural break.
- Bullish FVG: candle 1 high is below candle 3 low.
- Bearish FVG: candle 1 low is above candle 3 high.
- All measurements use completed candles and consistent price-side conventions.

## Order blocks and dealing ranges
- OB baseline: last opposing candle before qualifying displacement and confirmed structural break.
- Dealing range: relevant confirmed external swing high/low.
- Equilibrium: 50% of the dealing range; premium above and discount below.
- OTE baseline: 62–79% retracement of a specifically identified impulse; contextual evidence only.

## Deferred classifications
Breaker Blocks, Mitigation Blocks, Rejection Blocks, IFVG and BPR remain descriptive-only until qualification, invalidation, mitigation and lifecycle rules are fully specified. They must not independently trigger BUY/SELL.

## Decision hierarchy
6M context -> 3M context -> 1W directional authority -> H4 setup/entry authority. A 1W/H4 directional conflict yields WAIT. BUY/SELL requires aligned authority and complete qualifying evidence. No missing evidence may be fabricated or inferred from future candles.

## Non-negotiable integrity
Use event time and availability time separately. Prevent look-ahead leakage, revised-data leakage and unconfirmed-pivot leakage. Every output must be reproducible from versioned inputs and rules.
