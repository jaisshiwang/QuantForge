# QuantForge Copilot Instructions

## Project purpose

QuantForge is a research-first platform for quantitative crypto trading. It is intended for learning, historical research, backtesting, paper trading, and strategy development. It is not a live-trading system and must not be described as profitable or production-ready without evidence.

## Current architecture

- `src/quantforge/models.py` contains the shared domain objects: candles, signals, trades, and backtest results.
- `src/quantforge/data.py` contains deterministic synthetic OHLCV data used for examples and tests.
- `src/quantforge/strategy.py` contains baseline trading strategies. Strategies should return one `Signal` per input candle and must not use future data.
- `src/quantforge/backtest.py` contains the transparent, long-only backtest engine, including fees, position sizing, equity, and drawdown calculations.
- `src/quantforge/cli.py` and `src/quantforge/__main__.py` expose the local command-line workflow.
- `tests/` contains the automated test suite.
- `app/` is the framework-neutral home for the future interactive dashboard, controls, app-facing API, shared contracts, assets, and app tests.

Keep domain logic in the package modules rather than in the CLI. Prefer small, composable functions and standard-library solutions until a dependency is justified by data volume or research needs.

## File-by-file workflow

When creating new code, create and present one file at a time so the user can read, review, and understand each change before moving on. Do not create a batch of new files in one step unless the user explicitly says to make all files together. For a multi-file feature, explain the intended file order briefly, then pause after each file when user review is expected.

## Folder structure

Keep the repository organized by responsibility:

```text
QuantForge/
├── src/quantforge/       # Application package and domain logic
├── tests/                # Automated tests mirroring package responsibilities
├── app/                  # Interactive dashboard and trading-control application
│   ├── frontend/         # UI, once a framework is selected
│   ├── backend/          # App-facing API and orchestration
│   ├── shared/           # Shared schemas and contracts
│   ├── assets/           # App-specific static assets
│   └── tests/             # Application-level tests
├── data/                 # Local datasets or documented data fixtures, when needed
├── notebooks/            # Exploratory research, when needed
├── docs/                 # Design notes and research documentation, when needed
└── README.md             # Project overview and runnable workflows
```

Do not place production code in the repository root. Keep temporary files, generated reports, caches, credentials, and virtual environments out of version control. Add a focused subfolder when a new concern grows beyond a single module, and keep tests and documentation close to the feature they explain without duplicating the package structure unnecessarily.

## Development rules

1. Preserve reproducibility. Any generated or simulated data must accept an explicit seed, and tests must not depend on network services, wall-clock time, or external exchange state.
2. Prevent look-ahead bias. Features and signals at candle `i` may only use information available at or before the simulated decision point. Document the execution-price assumption when adding a strategy.
3. Model trading frictions. Backtests should account for fees and, when relevant, slippage, spread, liquidity, latency, and minimum order constraints.
4. Make risk visible. Do not add unrestricted leverage, unlimited position sizing, or live order submission as a default. Risk limits should be explicit configuration values and covered by tests.
5. Keep interfaces provider-neutral. Real exchange adapters should sit behind a data or execution interface and must not leak vendor-specific types into core domain logic.
6. Do not hard-code credentials, API keys, private endpoints, or personal financial information. Use environment variables and document required configuration safely.
7. Avoid claims based on a single backtest. Report the test period, costs, assumptions, benchmark, drawdown, and whether the result is in-sample or out-of-sample.
8. Update tests and README usage examples whenever public behaviour or commands change.

## Code style

- Support Python 3.9+.
- Use type hints and focused docstrings for public functions.
- Use immutable dataclasses or enums for domain values where practical.
- Prefer clear names such as `initial_cash`, `fee_rate`, `max_position_fraction`, and `equity_curve` over abbreviations.
- Keep calculations explicit and easy to audit; avoid clever one-liners in portfolio or risk code.
- Do not introduce pandas, NumPy, exchange SDKs, machine-learning frameworks, or web services without explaining the need and updating the project setup.

## Verification

Run the following from the repository root after changes:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m quantforge backtest --bars 240 --seed 7
```

Add regression tests for every bug fix. At minimum, test input validation, deterministic behaviour, accounting with fees, signal alignment, and edge cases such as empty data or no trades.

## Roadmap priorities

When no specific task is given, work in this order:

1. Add a CSV historical-data provider with schema validation.
2. Add benchmark comparison, trade-level metrics, and clearer backtest reports.
3. Add slippage and execution assumptions.
4. Discuss and define the dashboard’s first user workflows before selecting an app framework.
5. Add train/test and walk-forward evaluation utilities before introducing ML models.
6. Add paper-trading execution behind an explicit safety boundary.

Never enable live trading merely because an exchange connector or strategy exists; require an explicit user request, configuration review, and paper-trading validation first.

## Evolving design decisions

This instruction file is a living project reference. Add significant architectural, data, testing, risk, or workflow decisions here as they are agreed, keeping guidance concise and updating older guidance when the project direction changes.
