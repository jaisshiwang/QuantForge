"""A transparent long-only backtest engine for baseline research."""

from .models import BacktestResult, Candle, Signal, Trade


def run_backtest(
    candles: list[Candle],
    signals: list[Signal],
    initial_cash: float = 10_000.0,
    fee_rate: float = 0.001,
    max_position_fraction: float = 0.95,
) -> BacktestResult:
    if len(candles) != len(signals):
        raise ValueError("candles and signals must have the same length")
    if not candles:
        raise ValueError("at least one candle is required")
    if initial_cash <= 0 or fee_rate < 0 or not 0 < max_position_fraction <= 1:
        raise ValueError("invalid cash, fee, or position sizing configuration")

    cash = initial_cash
    quantity = 0.0
    trades: list[Trade] = []
    equity_curve: list[float] = []

    for candle, signal in zip(candles, signals):
        if signal is Signal.BUY and quantity == 0:
            allocation = cash * max_position_fraction
            quantity = allocation / (candle.close * (1 + fee_rate))
            cost = quantity * candle.close
            fee = cost * fee_rate
            cash -= cost + fee
            trades.append(Trade(candle.timestamp, Signal.BUY, candle.close, quantity, fee))
        elif signal is Signal.SELL and quantity > 0:
            proceeds = quantity * candle.close
            fee = proceeds * fee_rate
            cash += proceeds - fee
            trades.append(Trade(candle.timestamp, Signal.SELL, candle.close, quantity, fee))
            quantity = 0.0
        equity_curve.append(cash + quantity * candle.close)

    final_equity = equity_curve[-1]
    peak = equity_curve[0]
    max_drawdown = 0.0
    for equity in equity_curve:
        peak = max(peak, equity)
        max_drawdown = max(max_drawdown, (peak - equity) / peak)
    return BacktestResult(
        initial_cash=initial_cash,
        final_equity=final_equity,
        total_return=(final_equity / initial_cash) - 1,
        max_drawdown=max_drawdown,
        trades=tuple(trades),
        equity_curve=tuple(equity_curve),
    )
