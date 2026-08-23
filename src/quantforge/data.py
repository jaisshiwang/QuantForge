"""Data sources used by the first local research loop."""

from datetime import datetime, timedelta, timezone
import random
from typing import Optional

from .models import Candle


def synthetic_ohlcv(
    bars: int = 240,
    seed: int = 7,
    start_price: float = 100.0,
    start: Optional[datetime] = None,
) -> list[Candle]:
    """Create deterministic, vaguely market-like hourly candles.

    This is useful for smoke tests and examples. It must not be interpreted as
    a proxy for real market behaviour.
    """
    if bars < 1:
        raise ValueError("bars must be at least 1")
    if start_price <= 0:
        raise ValueError("start_price must be positive")

    rng = random.Random(seed)
    timestamp = start or datetime(2024, 1, 1, tzinfo=timezone.utc)
    price = start_price
    candles: list[Candle] = []
    for index in range(bars):
        open_price = price
        drift = 0.00025 * (1 if (index // 36) % 2 == 0 else -1)
        move = drift + rng.gauss(0, 0.012)
        close = max(0.01, open_price * (1 + move))
        high = max(open_price, close) * (1 + rng.random() * 0.004)
        low = min(open_price, close) * (1 - rng.random() * 0.004)
        volume = 1000 + rng.random() * 4000
        candles.append(Candle(timestamp, open_price, high, low, close, volume))
        price = close
        timestamp += timedelta(hours=1)
    return candles
