from __future__ import annotations

from types import SimpleNamespace

from app.agents.risk_guardian import RiskGuardian
from app.core.models import OrderAction


class DummyOrder:
    def __init__(self, ticker: str, action: str, quantity: int):
        self.ticker = ticker
        self.action = OrderAction[action]
        self.quantity = quantity


class DummyState:
    def __init__(self):
        self.cash = 1000.0
        self.position_map = {"AAA": 10}
        self.last_prices = {"AAA": 10.0, "BBB": 10.0}
        self.equity = 100.0


def test_cash_veto():
    rg = RiskGuardian()
    session = SimpleNamespace()
    orders = [DummyOrder("BBB", "BUY", 200)]
    state = DummyState()
    constraints = {"max_single_asset_allocation_pct": 50.0, "min_cash_reserve_pct": 5.0, "target_annual_volatility_pct": 50.0}
    res = rg._evaluate(session, orders, state, constraints)
    assert res.ok is False and "Insufficient cash" in res.reason


def test_sell_veto():
    rg = RiskGuardian()
    session = SimpleNamespace()
    orders = [DummyOrder("AAA", "SELL", 1000)]
    state = DummyState()
    constraints = {"max_single_asset_allocation_pct": 50.0, "min_cash_reserve_pct": 5.0, "target_annual_volatility_pct": 50.0}
    res = rg._evaluate(session, orders, state, constraints)
    assert res.ok is False and "Attempt to sell" in res.reason


def test_concentration_veto():
    rg = RiskGuardian()
    session = SimpleNamespace()
    orders = [DummyOrder("BBB", "BUY", 200)]
    state = DummyState()
    constraints = {"max_single_asset_allocation_pct": 30.0, "min_cash_reserve_pct": 0.0, "target_annual_volatility_pct": 100.0}
    res = rg._evaluate(session, orders, state, constraints)
    assert res.ok is False and "Concentration breach" in res.reason
