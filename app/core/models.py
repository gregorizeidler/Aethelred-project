from __future__ import annotations

import enum
from datetime import date, datetime, timezone
from typing import Any

from sqlalchemy import (
    JSON,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Security(Base):
    __tablename__ = "securities"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ticker: Mapped[str] = mapped_column(String(12), unique=True, index=True)
    name: Mapped[str | None] = mapped_column(String(128))
    sector: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


class PriceData(Base):
    __tablename__ = "price_data"
    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(12), index=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    open: Mapped[float] = mapped_column(Float)
    high: Mapped[float] = mapped_column(Float)
    low: Mapped[float] = mapped_column(Float)
    close: Mapped[float] = mapped_column(Float)
    volume: Mapped[float | None] = mapped_column(Float)
    __table_args__ = (UniqueConstraint("ticker", "date", name="uq_price_ticker_date"),)


class FundamentalData(Base):
    __tablename__ = "fundamental_data"
    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(12), index=True)
    period_end: Mapped[date] = mapped_column(Date, index=True)
    pe: Mapped[float | None] = mapped_column(Float)
    pb: Mapped[float | None] = mapped_column(Float)
    debt_to_equity: Mapped[float | None] = mapped_column(Float)
    revenue: Mapped[float | None] = mapped_column(Float)
    net_income: Mapped[float | None] = mapped_column(Float)


class MacroSeries(Base):
    __tablename__ = "macro_series"
    id: Mapped[int] = mapped_column(primary_key=True)
    series: Mapped[str] = mapped_column(String(32), index=True)  # e.g., DGS10, DGS2, CPIAUCSL
    date: Mapped[date] = mapped_column(Date, index=True)
    value: Mapped[float] = mapped_column(Float)
    __table_args__ = (UniqueConstraint("series", "date", name="uq_macro_series_date"),)

    def to_dict(self) -> dict[str, Any]:
        return {"series": self.series, "date": self.date.isoformat(), "value": self.value}


class NewsSentiment(Base):
    __tablename__ = "news_sentiment"
    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str | None] = mapped_column(String(12), index=True)  # None -> market-wide
    date: Mapped[date] = mapped_column(Date, index=True)
    sentiment_score: Mapped[float] = mapped_column(Float)  # [-1, 1]
    summary: Mapped[str | None] = mapped_column(String(512))

    def to_dict(self) -> dict[str, Any]:
        return {
            "ticker": self.ticker,
            "date": self.date.isoformat(),
            "sentiment_score": self.sentiment_score,
            "summary": self.summary,
        }


class Position(Base):
    __tablename__ = "positions"
    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(12), index=True)
    shares: Mapped[float] = mapped_column(Float)
    avg_cost: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    __table_args__ = (UniqueConstraint("ticker", name="uq_positions_ticker"),)


class OrderAction(enum.Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    VETOED = "VETOED"
    EXECUTED = "EXECUTED"
    REJECTED = "REJECTED"


class OrderBatchStatus(enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    VETOED = "VETOED"
    EMPTY = "EMPTY"


class OrderBatch(Base):
    __tablename__ = "order_batches"
    id: Mapped[int] = mapped_column(primary_key=True)
    status: Mapped[OrderBatchStatus] = mapped_column(Enum(OrderBatchStatus), default=OrderBatchStatus.PENDING)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    orders: Mapped[list["Order"]] = relationship("Order", back_populates="batch", cascade="all, delete-orphan")


class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(12), index=True)
    action: Mapped[OrderAction] = mapped_column(Enum(OrderAction))
    quantity: Mapped[int] = mapped_column(Integer)
    status: Mapped[OrderStatus] = mapped_column(Enum(OrderStatus), default=OrderStatus.PENDING)
    justification: Mapped[str | None] = mapped_column(String(1024))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    executed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    batch_id: Mapped[int | None] = mapped_column(ForeignKey("order_batches.id"))
    batch: Mapped[OrderBatch | None] = relationship("OrderBatch", back_populates="orders")


class Transaction(Base):
    __tablename__ = "transactions"
    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(12), index=True)
    action: Mapped[OrderAction] = mapped_column(Enum(OrderAction))
    quantity: Mapped[int] = mapped_column(Integer)
    price: Mapped[float] = mapped_column(Float)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    order_id: Mapped[int | None] = mapped_column(ForeignKey("orders.id"))


class CashLedger(Base):
    __tablename__ = "cash_ledger"
    id: Mapped[int] = mapped_column(primary_key=True)
    delta: Mapped[float] = mapped_column(Float)
    reason: Mapped[str] = mapped_column(String(128))
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())


class PortfolioSnapshot(Base):
    __tablename__ = "portfolio_snapshots"
    id: Mapped[int] = mapped_column(primary_key=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    total_value: Mapped[float] = mapped_column(Float)
    cash: Mapped[float] = mapped_column(Float)
    pnl: Mapped[float] = mapped_column(Float)
    benchmark_value: Mapped[float | None] = mapped_column(Float)
    volatility_annualized: Mapped[float | None] = mapped_column(Float)


class CorrelationMatrix(Base):
    __tablename__ = "correlation_matrices"
    id: Mapped[int] = mapped_column(primary_key=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    matrix_json: Mapped[dict[str, dict[str, float]]] = mapped_column(JSON)


class Thesis(Base):
    __tablename__ = "theses"
    id: Mapped[int] = mapped_column(primary_key=True)
    week_start_date: Mapped[date] = mapped_column(Date, index=True)
    market_regime: Mapped[str] = mapped_column(String(64))
    sector_allocation_bias: Mapped[dict[str, list[str]]] = mapped_column(JSON)
    factor_tilts: Mapped[list[str]] = mapped_column(JSON)
    constraints: Mapped[dict[str, float]] = mapped_column(JSON)
    rationale: Mapped[str] = mapped_column(String(2048))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())

    def constraints_dict(self) -> dict[str, float]:
        return dict(self.constraints)

    def to_dict(self) -> dict[str, Any]:
        return {
            "week_start_date": self.week_start_date.isoformat(),
            "market_regime": self.market_regime,
            "sector_allocation_bias": self.sector_allocation_bias,
            "factor_tilts": self.factor_tilts,
            "constraints": self.constraints,
            "rationale": self.rationale,
        }

    @classmethod
    def from_pydantic(cls, week_start: date, model) -> "Thesis":
        return cls(
            week_start_date=week_start,
            market_regime=model.market_regime,
            sector_allocation_bias=model.sector_allocation_bias,
            factor_tilts=model.factor_tilts,
            constraints={
                "max_single_asset_allocation_pct": model.constraints.max_single_asset_allocation_pct,
                "min_cash_reserve_pct": model.constraints.min_cash_reserve_pct,
                "target_annual_volatility_pct": model.constraints.target_annual_volatility_pct,
            },
            rationale=model.rationale,
        )


class SignalRecord(Base):
    __tablename__ = "signals"
    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(12), index=True)
    signal_type: Mapped[str] = mapped_column(String(8))  # BUY/SELL
    confidence_score: Mapped[float] = mapped_column(Float)
    quantitative_rationale: Mapped[str] = mapped_column(String(512))
    relevant_metrics: Mapped[dict[str, Any]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())

    @classmethod
    def from_pydantic(cls, model) -> "SignalRecord":
        return cls(
            ticker=model.ticker,
            signal_type=model.signal_type,
            confidence_score=model.confidence_score,
            quantitative_rationale=model.quantitative_rationale,
            relevant_metrics=model.relevant_metrics,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "ticker": self.ticker,
            "signal_type": self.signal_type,
            "confidence_score": self.confidence_score,
            "quantitative_rationale": self.quantitative_rationale,
            "relevant_metrics": self.relevant_metrics,
            "created_at": self.created_at.isoformat(),
        }
