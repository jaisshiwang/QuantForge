"""Small domain objects shared by data, strategy, and backtest modules."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum


@dataclass(frozen=True)
class Candle:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


class Signal(Enum):
    HOLD = "hold"
    BUY = "buy"
    SELL = "sell"


@dataclass(frozen=True)
class Trade:
    timestamp: datetime
    side: Signal
    price: float
    quantity: float
    fee: float


@dataclass(frozen=True)
class BacktestResult:
    initial_cash: float
    final_equity: float
    total_return: float
    max_drawdown: float
    trades: tuple[Trade, ...]
    equity_curve: tuple[float, ...]

    @property
    def trade_count(self) -> int:
        return len(self.trades)
