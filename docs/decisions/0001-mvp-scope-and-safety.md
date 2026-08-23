# Decision 0001: MVP Scope, Trading Modes, and Safety Boundaries

- Status: First draft — revisit before implementation
- Date: 2026-08-23
- Related issue: [#8](https://github.com/jaisshiwang/QuantForge/issues/8)

## Context

QuantForge needs a small, explicit operating scope before selecting exchange providers, designing the dashboard, or building model and execution components. The project must remain understandable and safe while the research workflow is being established.

## Important draft note

This is a deliberately provisional first draft. The operating scope, assets, timeframes, quote currency, and safety limits below are placeholders to guide early design. They must be reviewed and changed as we learn more about the data, application, models, and intended trading workflow. Do not treat this document as approval for live trading or as a final product specification.

## Proposed MVP scope

These are proposed defaults for discussion, not final trading advice:

- Market: spot crypto only; no margin, futures, leverage, or shorting.
- Initial assets: `BTC/USDT` and `ETH/USDT`.
- Initial timeframes: `1h` for the primary research loop and `4h` for comparison.
- Quote currency: `USDT` for the first implementation, with symbol and quote handling kept configurable.
- Data: OHLCV first; order-book, funding, on-chain, and derivatives data are out of scope for the MVP.
- Execution: simulated paper execution only; exchange order submission is disabled.
- Research horizon: use a configurable historical period and report the exact dataset range with every run.

## Operating modes

| Mode | Reads market data | Generates features/signals | Simulates orders | Sends exchange orders |
| --- | --- | --- | --- | --- |
| Research | Yes | On demand | No | No |
| Backtest | Historical only | Yes | Yes | No |
| Paper | Live public data | Yes | Yes | No |
| Live | Not enabled | Not enabled | Not enabled | Not enabled |

The application must display the current mode prominently. A mode change must be explicit and recorded as an audit event. Live mode remains unavailable until a separate decision, implementation, and review are completed.

## Proposed safety defaults

These limits apply to the paper-trading simulator initially and should be configurable but conservative:

- No leverage and no short positions.
- Maximum position size: 25% of paper equity per asset.
- Maximum total invested exposure: 50% of paper equity.
- Maximum simulated daily loss: 2% of start-of-day paper equity.
- Maximum session drawdown: 10% from the session high-water mark.
- Stop opening new positions when market data is stale by more than two expected bars.
- Stop opening new positions when the data pipeline, feature pipeline, model, or executor reports an error.
- Stop the paper executor on invalid OHLC data, unknown symbols, missing model artifacts, or unhandled order errors.
- Every simulated order must record the decision timestamp, input data timestamp, strategy/model versions, price, quantity, fee, slippage assumption, and rejection reason when applicable.

These are engineering defaults, not recommendations for real trading. They must be tested independently from the strategy.

## Kill switch

The kill switch must:

1. stop new simulated orders;
2. cancel pending simulated orders;
3. preserve the current state and audit trail;
4. show the reason and activation time in the app;
5. require an explicit user action to resume paper trading.

The kill switch should activate on a user command and on critical system conditions. It must fail closed: uncertainty should stop new orders rather than create one.

## Consequences

This scope keeps the first system small enough to test end-to-end. It excludes potentially useful but complexity-heavy areas—derivatives, order books, on-chain data, live execution, and multi-asset optimisation—until the data, feature, model, risk, and paper-trading foundations are working.

## Open confirmation points

- Confirm whether `BTC/USDT` and `ETH/USDT` are the right initial assets.
- Confirm whether `1h` and `4h` are the right initial timeframes.
- Confirm whether USDT is acceptable as the initial quote currency.
- Confirm or adjust the proposed paper-risk limits.
- Decide how long the initial historical dataset should cover after the first provider is selected.

## Next step

Before implementation depends on these choices, review the open confirmation points, update the scope as needed, and change the status to Accepted only when the first MVP contract is agreed. Until then, use this document as a changeable design draft for the provider, data schema, and app workflow issues.
