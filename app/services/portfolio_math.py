from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
import pandas as pd
from sqlalchemy.orm import Session

from ..core.models import MacroSeries, Position, PriceData


def yield_curve_slope_bp(macro_rows: list[MacroSeries]) -> float:
    """Compute simple 10y-2y yield curve slope in basis points from recent macro rows."""
    d: dict[str, list[tuple[date, float]]] = {}
    for r in macro_rows:
        d.setdefault(r.series, []).append((r.date, r.value))
    try:
        dgs10 = sorted(d.get("DGS10", []))[-1][1]
        dgs2 = sorted(d.get("DGS2", []))[-1][1]
        return float((dgs10 - dgs2) * 100.0)
    except Exception:
        return 0.0


@dataclass
class Indicators:
    rsi: float
    macd_signal: str
    sma_50: float
    sma_200: float
    momentum_21d: float
    volume_surge: float


def compute_indicators(close: np.ndarray, volume: np.ndarray | None = None) -> Indicators:
    """Compute a compact set of indicators on the last point."""
    if len(close) < 200:
        pad = 200 - len(close)
        close = np.concatenate([close, np.repeat(close[-1], pad)])
        if volume is not None:
            volume = np.concatenate([volume, np.repeat(volume[-1], pad)])

    delta = np.diff(close)
    up = np.maximum(delta, 0)
    down = np.abs(np.minimum(delta, 0))
    roll = 14
    avg_gain = pd.Series(up).rolling(roll).mean().iloc[-1] + 1e-9
    avg_loss = pd.Series(down).rolling(roll).mean().iloc[-1] + 1e-9
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))

    ema12 = pd.Series(close).ewm(span=12, adjust=False).mean()
    ema26 = pd.Series(close).ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    signal = macd.ewm(span=9, adjust=False).mean()
    macd_signal = "BULLISH" if macd.iloc[-1] > signal.iloc[-1] else "BEARISH"

    sma_50 = float(pd.Series(close).rolling(50).mean().iloc[-1])
    sma_200 = float(pd.Series(close).rolling(200).mean().iloc[-1])

    momentum_21d = float((close[-1] / (close[-22] + 1e-9)) - 1.0)

    if volume is None or len(volume) < 20:
        volume_surge = 1.0
    else:
        volume_surge = float(volume[-1] / (pd.Series(volume).rolling(20).mean().iloc[-1] + 1e-9))

    return Indicators(rsi=float(rsi), macd_signal=macd_signal, sma_50=sma_50, sma_200=sma_200,
                      momentum_21d=momentum_21d * 100, volume_surge=volume_surge)


@dataclass
class PortfolioState:
    cash: float
    equity: float
    position_map: dict[str, float]
    avg_costs: dict[str, float]
    last_prices: dict[str, float]


def compute_portfolio_state(session: Session) -> PortfolioState:
    positions = session.query(Position).all()
    tickers = [p.ticker for p in positions]
    last_date = session.query(PriceData.date).order_by(PriceData.date.desc()).limit(1).scalar()
    last_prices: dict[str, float] = {}
    if tickers and last_date:
        rows = (
            session.query(PriceData)
            .filter(PriceData.ticker.in_(tickers), PriceData.date == last_date)
            .all()
        )
        last_prices = {r.ticker: float(r.close) for r in rows}
    equity = sum(last_prices.get(p.ticker, 0.0) * p.shares for p in positions)
    cash = 1_000_000.0  # seed cash for simulation
    return PortfolioState(
        cash=float(cash),
        equity=float(equity),
        position_map={p.ticker: p.shares for p in positions},
        avg_costs={p.ticker: p.avg_cost for p in positions},
        last_prices=last_prices,
    )


def compute_covariance_from_prices(session: Session, tickers: list[str], lookback_days: int = 90) -> pd.DataFrame:
    if not tickers:
        return pd.DataFrame()
    cutoff = date.today() - timedelta(days=lookback_days + 20)
    rows = (
        session.query(PriceData)
        .filter(PriceData.ticker.in_(tickers), PriceData.date >= cutoff)
        .order_by(PriceData.ticker, PriceData.date)
        .all()
    )
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame([{"ticker": r.ticker, "date": r.date, "close": float(r.close)} for r in rows])
    pivot = df.pivot(index="date", columns="ticker", values="close").dropna(axis=0, how="any")
    rets = pivot.pct_change().dropna()
    cov = rets.cov().fillna(0.0)
    return cov


def project_portfolio_volatility(cov: pd.DataFrame, weights: np.ndarray) -> float:
    if cov.empty or weights.size == 0:
        return 0.0
    w = weights.reshape(-1, 1)
    daily_var = float(w.T @ cov.to_numpy() @ w)
    daily_vol = float(max(daily_var, 0.0)) ** 0.5
    return float(daily_vol * (252.0 ** 0.5))


def size_positions_vol_parity(
    tickers: list[str],
    covariance: pd.DataFrame,
    cash: float,
    prices: dict[str, float],
    total_equity: float,
    max_single_pct: float = 0.15,
    min_cash_pct: float = 0.05,
) -> list[dict]:
    if not tickers:
        return []
    if covariance.empty:
        vols = np.array([0.2] * len(tickers))
    else:
        vols = np.sqrt(np.clip(np.diag(covariance), 1e-6, None))

    inv_vol = 1.0 / vols
    raw_w = inv_vol / inv_vol.sum()
    cap = max_single_pct / 100.0
    w = np.minimum(raw_w, cap)
    w = w / w.sum()

    investable = (total_equity + cash) * (1.0 - min_cash_pct / 100.0)
    alloc_notional = w * investable

    targets = []
    for i, t in enumerate(tickers):
        px = prices.get(t, 0.0) or 0.0
        shares = 0 if px <= 0 else alloc_notional[i] / px
        targets.append({"ticker": t, "target_shares": float(np.floor(shares))})
    return targets
