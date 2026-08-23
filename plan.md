# QuantForge Project Plan

## 1. Vision

QuantForge will be a local-first crypto research and paper-trading platform with an interactive application. It will collect market and relevant news data, store reproducible datasets, engineer features, run forecast models, evaluate strategies, track experiments, and expose the results and controls through a dashboard.

The first goal is not to build an autonomous money-making machine. The first goal is to build a system whose data, assumptions, signals, risks, and results can be inspected and tested.

Default operating mode:

- free or locally hosted components;
- paper trading and simulation only;
- no real exchange credentials required;
- no live order submission;
- reproducible experiments;
- explicit fees, slippage, latency, and risk limits.

## 2. Scope of the first usable version

The first usable version should support one exchange-independent research workflow:

1. Select a small set of assets and timeframes in the app.
2. Ingest historical OHLCV data into the local data store.
3. Optionally run a live public market-data feed and persist incoming candles.
4. Generate validated technical and market features.
5. Train and evaluate a simple forecast model.
6. Convert forecasts into signals through explicit strategy and risk rules.
7. Backtest with costs and realistic execution assumptions.
8. Run the same strategy in paper trading.
9. Display prices, signals, positions, equity, drawdown, model versions, and system health.
10. Track the run and its artifacts in MLflow.

The UI should make it possible to inspect what happened, not only click “trade”.

## 3. Proposed system shape

```text
Exchange/news providers
          │
          ▼
  Ingestion adapters ──► Raw data store ──► Normalized data store
                                                  │
                                                  ▼
                                        Feature engineering layer
                                                  │
                             ┌────────────────────┴───────────────────┐
                             ▼                                        ▼
                      Forecast models                         News/information scores
                             │                                        │
                             └────────────────────┬───────────────────┘
                                                  ▼
                                      Strategy + risk decision layer
                                                  │
                              ┌───────────────────┴──────────────────┐
                              ▼                                      ▼
                       Backtest engine                         Paper executor
                              │                                      │
                              └───────────────────┬──────────────────┘
                                                  ▼
                                     App API + dashboard
                                                  │
                                                  ▼
                              Telemetry, audit events, and MLflow
```

Keep these boundaries explicit. The UI should call an app-facing API, not import trading internals directly. The strategy should consume versioned features and forecasts, not fetch data from an exchange. The executor should be the only component allowed to turn a decision into an order request, and initially it should only simulate orders.

## 4. Repository structure

```text
QuantForge/
├── app/
│   ├── frontend/          # Interactive dashboard; framework to be decided
│   ├── backend/           # API, jobs, orchestration, and app services
│   ├── shared/            # API schemas and shared configuration contracts
│   ├── assets/            # Static app assets
│   ├── tests/             # App and API tests
│   └── README.md
├── src/quantforge/
│   ├── data/              # Provider adapters, ingestion, validation, storage
│   ├── features/          # Feature definitions and feature pipelines
│   ├── models/            # Forecast model interfaces and implementations
│   ├── strategies/        # Signal generation and trade-selection logic
│   ├── risk/              # Sizing, limits, exposure, and safety checks
│   ├── execution/         # Backtest and paper-execution interfaces
│   ├── news/              # News ingestion, relevance, scoring, and features
│   ├── telemetry/         # Logs, metrics, traces, and audit events
│   ├── config/            # Typed configuration and environment handling
│   └── ...
├── tests/                 # Core unit, integration, and backtest tests
├── data/                  # Local ignored datasets and database files
├── notebooks/             # Exploratory research only
├── docs/                  # Design decisions, schemas, and runbooks
├── plan.md
├── copilot-instruction.md
└── README.md
```

Create new code one file at a time unless the user explicitly requests a batch. Keep the implementation framework-neutral until the relevant design decision is made.

## 5. Work phases

### Phase 0 — Decisions, safety, and contracts

- Current draft: [Decision 0001 — MVP scope, trading modes, and safety boundaries](docs/decisions/0001-mvp-scope-and-safety.md). This is provisional and must be revisited before implementation depends on its operating scope.
- Define the initial asset universe, exchange type, quote currency, timeframes, and spot-versus-derivatives scope.
- Define the difference between research, backtest, paper, and live modes.
- Define configuration, secrets, audit events, and kill-switch behaviour.
- Write schemas for candles, trades, orders, positions, forecasts, features, news items, and experiment runs.
- Decide timestamps, timezone, symbol naming, missing-data handling, and data versioning rules.
- Record important decisions in `docs/decisions/` as short decision records.

### Phase 1 — Data foundation

- Build a provider interface for historical and live market data.
- Start with one public exchange market-data adapter and keep a second adapter as a later compatibility test.
- A practical first comparison is Binance public market-data REST/WebSocket documentation and Kraken’s public unauthenticated WebSocket feed. Provider choice must be verified against availability, geography, rate limits, symbol coverage, historical depth, and terms before implementation. [Binance Spot API documentation](https://github.com/binance/binance-spot-api-docs), [Kraken WebSocket FAQ](https://support.kraken.com/articles/360022326871-kraken-websocket-api-frequently-asked-questions)
- Store immutable raw responses where useful, plus normalized candles and ingestion metadata.
- Begin locally with SQLite for metadata and Parquet files for historical tabular data; revisit the choice when scale or concurrent access requires a different store.
- Add validation for duplicates, gaps, bad timestamps, impossible OHLC values, symbol mismatches, and partial candles.
- Make ingestion resumable and idempotent.

### Phase 2 — Backtesting and feature engineering

- Move the existing baseline modules into clear data, features, strategies, risk, and execution boundaries gradually.
- Add a feature registry with feature name, input columns, window, availability time, version, and null policy.
- Start with lagged returns, volatility, volume changes, moving averages, momentum, and regime indicators.
- Test every feature for look-ahead bias and calculate it identically in historical and live modes.
- Add benchmarks, trade-level metrics, exposure, turnover, fees, slippage, drawdown, and out-of-sample splits.

### Phase 3 — Forecast models

- Define the forecasting target before choosing model complexity. Prefer a measurable future return, direction, or probability over an unqualified future price.
- Establish naive and statistical baselines first: buy-and-hold, persistence, moving-average, logistic regression, and regularized linear models where appropriate.
- Add a model interface with `fit`, `predict`, `predict_proba` where relevant, version, feature schema, and artifact location.
- Use time-ordered train/validation/test splits and walk-forward evaluation.
- Track dataset version, feature version, code version, parameters, metrics, and artifacts.
- Add more advanced ML only when it improves an out-of-sample metric and survives cost-aware backtesting.

### Phase 4 — Information and news pipeline

- Build a source adapter interface for RSS, official project announcements, exchange notices, and other permitted public sources.
- Store the original URL, publisher, timestamp, retrieved timestamp, text hash, assets mentioned, and source reliability metadata.
- Score information with separate, inspectable components: source quality, asset relevance, recency decay, novelty, direction, confidence, and conflict with other sources.
- Treat sentiment or LLM-generated summaries as features with uncertainty, not as ground truth.
- Prevent duplicate articles and avoid using information before its publication or ingestion timestamp.
- Compare news-derived features against a no-news baseline to measure whether they add value.

### Phase 5 — Optimisation and decision layer

Defer optimisation until forecasting and risk baselines work. An optimiser may be useful for position sizing, portfolio allocation, or selecting among strategy candidates, but it can also overfit easily.

- Begin with explicit rules and constrained position sizing.
- Define the objective, constraints, turnover penalty, transaction costs, and validation method before selecting an optimiser.
- Compare any optimiser against simple baselines and a no-trade option.
- Keep forecast, strategy, risk, and execution decisions separate so each can be tested independently.

### Phase 6 — MLflow and telemetry

- Run MLflow locally first with a local tracking store and artifact directory; keep the tracking URI configurable. MLflow supports metric and artifact logging, and its current tracing documentation includes OpenTelemetry integration. [MLflow tracking API](https://mlflow.org/docs/latest/api_reference/python_api/mlflow.html), [MLflow OpenTelemetry integration](https://mlflow.org/docs/latest/genai/tracing/opentelemetry/ingest/)
- Log experiment parameters, dataset and feature versions, model artifacts, forecasts, backtest outputs, and evaluation reports.
- Use structured JSON logs for debugging and auditability.
- Start telemetry with OpenTelemetry-compatible traces and metrics plus a local Prometheus-compatible metrics endpoint; add a collector and Grafana only when the local workflow needs them.
- Capture ingestion latency, data gaps, job failures, model latency, prediction counts, paper-order outcomes, API errors, and resource health.
- Keep secrets, raw sensitive payloads, and unnecessary personal data out of telemetry.
- Separate business audit events from operational telemetry so trade decisions remain queryable even if observability tooling changes.

### Phase 7 — Interactive application

- Choose the frontend and backend framework after defining the first user workflows.
- First dashboard views: market watchlist, chart with indicators, data health, latest news, feature/forecast view, backtest results, paper portfolio, experiment runs, and system health.
- First controls: select asset/timeframe, start ingestion, run backtest, train model, select strategy, configure risk limits, enable paper mode, pause/stop jobs, and export results.
- Add clear mode indicators and confirmation steps for every action that could create an order.
- Make every UI result link back to the dataset, model, strategy, and configuration that produced it.

### Phase 8 — Testing and quality

- Core unit tests: schemas, time handling, feature calculations, indicators, signals, sizing, fees, slippage, and metrics.
- Data integration tests: provider fixtures, pagination, reconnects, duplicates, gaps, and malformed payloads.
- Backtest tests: no look-ahead, deterministic replay, position accounting, benchmark comparison, and edge cases.
- Model tests: reproducible training, feature-schema checks, leakage checks, serialization, drift checks, and baseline comparisons.
- App/API tests: validation, permissions, job lifecycle, error states, audit events, and paper-order controls.
- News/AI tests: parsing, deduplication, relevance, prompt/schema compliance, fallback behaviour, and evaluation against labelled examples.
- End-to-end smoke test: ingest fixture → features → forecast → strategy → paper order → portfolio update → dashboard/API response → telemetry.
- Add CI later through GitHub Actions with formatting, static checks, tests, and a small deterministic smoke run.

## 6. LLM and AI-provider strategy

Create a provider interface rather than coupling the application to one model:

```text
LLMProvider
├── LocalProvider       # Local model runtime, when available
├── HostedProvider      # Configurable low-cost or free-tier API
└── FakeProvider        # Deterministic tests
```

The Codex or ChatGPT assistant used during development should not be assumed to be an application runtime dependency. If the app needs an LLM, it should call an explicit provider configured through the application. LLMs may summarize or classify information, but deterministic code should control schemas, timestamps, feature calculations, risk, and order permissions.

## 7. Free-first constraints

“Free” still has limits and operational costs. Before choosing a provider, record:

- rate limits and historical depth;
- geographic or account restrictions;
- commercial-use and redistribution terms;
- uptime and reconnect behaviour;
- symbol and timeframe coverage;
- whether data is raw, delayed, aggregated, or exchange-specific;
- local CPU, memory, disk, and electricity requirements;
- whether a hosted service can change or remove its free tier.

The default should be local storage, local MLflow, open-source libraries, public market-data feeds, permitted public news sources, and a deterministic fake provider for tests. Do not build the core system around a free tier that cannot be replaced.

## 8. GitHub professional workflow — later

Once the first architecture decisions are stable:

- reconnect the intended GitHub account and verify repository ownership;
- create a feature branch for each change;
- use issues with acceptance criteria and labels;
- organize work into milestones and a project board;
- add pull requests, review checklists, and branch protection;
- add GitHub Actions for tests and static checks;
- keep secrets in GitHub Actions secrets, never in the repository;
- use releases or tags for model and application milestones;
- document setup, data licensing, risk limits, and operational runbooks.

## 9. Immediate next steps

1. Confirm the initial asset/timeframe scope and spot-versus-derivatives boundary.
2. Add the first domain schemas and configuration model, one file at a time.
3. Add a CSV provider and schema validation before connecting to live feeds.
4. Add SQLite/Parquet storage interfaces and fixture-backed tests.
5. Add a provider comparison decision record.
6. Define the first five dashboard workflows before choosing the frontend framework.
7. Add MLflow locally after the first reproducible training run exists.
8. Add telemetry after the first ingestion and backtest jobs have lifecycle events to observe.
9. Define the news sources and scoring rubric before adding LLM summarisation.
10. Revisit optimisation only after simple baselines have been measured.

## 10. Open decisions to discuss

- Which assets and timeframes should the MVP support?
- Spot only, or derivatives later?
- Which exchange should be the first adapter?
- SQLite plus Parquet, or another local storage approach?
- Which frontend and backend style best fits the desired dashboard?
- Which first forecast target and baseline model should we use?
- Which news sources are acceptable and legally usable?
- Should telemetry remain local-only initially?
- Which local and hosted LLM providers should the provider interface support first?
- What paper-trading safety controls are mandatory before any exchange credentials are considered?
