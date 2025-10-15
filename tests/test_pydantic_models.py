from __future__ import annotations

from pydantic import ValidationError

from app.core.pydantic_models import OrderModel, OrderAction, TradeSignalModel, SignalType


def test_order_model_validation():
    o = OrderModel(ticker="AAPL", action=OrderAction.BUY, quantity=10, justification="Align to target.")
    assert o.quantity == 10

    try:
        OrderModel(ticker="AAPL", action=OrderAction.BUY, quantity=0, justification="Nope")
    except ValidationError as ve:
        assert "greater than or equal to 1" in str(ve)


def test_trade_signal_model():
    ts = TradeSignalModel(
        ticker="MSFT",
        signal_type=SignalType.SELL,
        confidence_score=0.6,
        quantitative_rationale="Overbought",
        relevant_metrics={"RSI": 78.0},
    )
    assert ts.signal_type == SignalType.SELL
