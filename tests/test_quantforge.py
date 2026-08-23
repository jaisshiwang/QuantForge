import unittest

from quantforge.backtest import run_backtest
from quantforge.data import synthetic_ohlcv
from quantforge.models import Signal
from quantforge.strategy import moving_average_crossover


class QuantForgeTests(unittest.TestCase):
    def test_synthetic_data_is_deterministic_and_ohlc_valid(self):
        first = synthetic_ohlcv(10, seed=11)
        second = synthetic_ohlcv(10, seed=11)
        self.assertEqual(first, second)
        for candle in first:
            self.assertGreaterEqual(candle.high, max(candle.open, candle.close))
            self.assertLessEqual(candle.low, min(candle.open, candle.close))

    def test_strategy_returns_one_signal_per_candle(self):
        candles = synthetic_ohlcv(100)
        signals = moving_average_crossover(candles)
        self.assertEqual(len(candles), len(signals))
        self.assertTrue(all(signal is Signal.HOLD for signal in signals[:36]))

    def test_backtest_accounts_for_fees_and_closes_position(self):
        candles = synthetic_ohlcv(3, start_price=100)
        signals = [Signal.BUY, Signal.HOLD, Signal.SELL]
        result = run_backtest(candles, signals, fee_rate=0.01)
        self.assertEqual(result.trade_count, 2)
        self.assertLess(result.final_equity, 10_000)
        self.assertGreaterEqual(result.max_drawdown, 0)

    def test_mismatched_inputs_are_rejected(self):
        candles = synthetic_ohlcv(2)
        with self.assertRaises(ValueError):
            run_backtest(candles, [Signal.HOLD])


if __name__ == "__main__":
    unittest.main()
