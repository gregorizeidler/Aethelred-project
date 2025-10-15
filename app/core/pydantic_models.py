from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List

from pydantic import BaseModel, Field


# ---------- Enums ----------
class MarketRegime(str, Enum):
    RISK_ON_BULL = "Risk-On Bull"
    RISK_OFF_BEAR = "Risk-Off Bear"
    VOLATILE_SIDEWAYS = "Volatile Sideways"


class SignalType(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderAction(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


# ---------- Strategist ----------
class ConstraintsModel(BaseModel):
    max_single_asset_allocation_pct: float = Field(15.0, ge=1.0, le=100.0)
    min_cash_reserve_pct: float = Field(5.0, ge=0.0, le=100.0)
    target_annual_volatility_pct: float = Field(18.0, ge=1.0, le=100.0)


class StrategistThesisModel(BaseModel):
    market_regime: str
    sector_allocation_bias: Dict[str, List[str]]
    factor_tilts: List[str]
    constraints: ConstraintsModel
    rationale: str


# ---------- Alpha Hunter ----------
class TradeSignalModel(BaseModel):
    ticker: str
    signal_type: SignalType
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    quantitative_rationale: str
    relevant_metrics: Dict[str, Any]


class AlphaSignalsResponseModel(BaseModel):
    signals: List[TradeSignalModel] = Field(default_factory=list)


# ---------- Portfolio Manager ----------
class PositionModel(BaseModel):
    ticker: str
    quantity: float
    avg_cost: float


class PortfolioStateModel(BaseModel):
    cash: float
    equity: float
    positions: List[PositionModel] = Field(default_factory=list)
    last_prices: Dict[str, float] = Field(default_factory=dict)

    @classmethod
    def from_state(cls, state) -> "PortfolioStateModel":
        return cls(
            cash=state.cash,
            equity=state.equity,
            positions=[
                PositionModel(ticker=t, quantity=q, avg_cost=state.avg_costs.get(t, 0.0))
                for t, q in state.position_map.items()
            ],
            last_prices=state.last_prices,
        )


class TargetPositionModel(BaseModel):
    ticker: str
    target_shares: float


class OrderModel(BaseModel):
    ticker: str
    action: OrderAction
    quantity: int = Field(..., ge=1)
    justification: str


class OrdersResponseModel(BaseModel):
    orders: List[OrderModel] = Field(default_factory=list)
