# QuantForge

QuantForge is an AI-powered crypto trading research platform for learning, backtesting, paper trading, and strategy development. It combines market data, machine learning, risk management, portfolio logic, and execution simulation to build and evaluate intelligent trading systems before considering live deployment.

## First milestone

The initial vertical slice is deliberately small and inspectable:

- deterministic synthetic OHLCV data for local development;
- a moving-average crossover strategy as a baseline;
- a fee-aware, long-only backtest engine with position sizing limits;
- basic return, drawdown, and trade metrics;
- tests for data generation, signals, and portfolio accounting.
- an application scaffold reserved for an interactive dashboard and trading controls.

This is a research scaffold, not financial advice or a live-trading system. Real exchange data, slippage modelling, walk-forward validation, and paper execution should be added before any live integration.

## Run it

Requires Python 3.9+.

```bash
PYTHONPATH=src python -m quantforge backtest --bars 240 --seed 7
PYTHONPATH=src python -m unittest discover -s tests -v
```

The package is intentionally dependency-free at this stage so the first research loop is easy to run anywhere. The next natural milestone is a provider interface for real historical candles, followed by a pandas-based research layer when the data volume justifies it.

The framework-neutral application scaffold lives in [`app/`](app/README.md). Its dashboard, controls, and detailed interaction design will be defined before selecting a UI framework.
