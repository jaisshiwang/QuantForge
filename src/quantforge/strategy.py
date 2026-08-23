"""Baseline strategies. More advanced ML strategies can implement the same API."""

from .models import Candle, Signal


def moving_average_crossover(
    candles: list[Candle],
    fast_window: int = 12,
    slow_window: int = 36,
) -> list[Signal]:
    """Generate close-to-close crossover signals without look-ahead bias."""
    if fast_window < 1 or slow_window <= fast_window:
        raise ValueError("slow_window must be greater than fast_window >= 1")

    closes = [candle.close for candle in candles]
    signals = [Signal.HOLD] * len(closes)
    for index in range(slow_window + 1, len(closes)):
        previous_fast = sum(closes[index - fast_window - 1:index - 1]) / fast_window
        previous_slow = sum(closes[index - slow_window - 1:index - 1]) / slow_window
        current_fast = sum(closes[index - fast_window:index]) / fast_window
        current_slow = sum(closes[index - slow_window:index]) / slow_window
        if previous_fast <= previous_slow and current_fast > current_slow:
            signals[index] = Signal.BUY
        elif previous_fast >= previous_slow and current_fast < current_slow:
            signals[index] = Signal.SELL
    return signals
