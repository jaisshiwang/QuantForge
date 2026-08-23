"""Command-line entry point for the first QuantForge workflow."""

import argparse

from .backtest import run_backtest
from .data import synthetic_ohlcv
from .strategy import moving_average_crossover


def main() -> None:
    parser = argparse.ArgumentParser(prog="quantforge")
    subparsers = parser.add_subparsers(dest="command", required=True)
    backtest = subparsers.add_parser("backtest", help="run the baseline strategy")
    backtest.add_argument("--bars", type=int, default=240)
    backtest.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()

    if args.command == "backtest":
        candles = synthetic_ohlcv(bars=args.bars, seed=args.seed)
        signals = moving_average_crossover(candles)
        result = run_backtest(candles, signals)
        print(f"bars: {len(candles)}")
        print(f"trades: {result.trade_count}")
        print(f"final equity: ${result.final_equity:,.2f}")
        print(f"total return: {result.total_return:.2%}")
        print(f"max drawdown: {result.max_drawdown:.2%}")
