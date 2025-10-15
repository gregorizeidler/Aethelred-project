from __future__ import annotations

import logging
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sqlalchemy.orm import Session

from ..core.models import (
    Order,
    OrderAction,
    OrderBatch,
    OrderBatchStatus,
    OrderStatus,
    Position,
    PriceData,
    Thesis,
)
from ..services.portfolio_math import (
    compute_covariance_from_prices,
    compute_portfolio_state,
    project_portfolio_volatility,
)

logger = logging.getLogger(__name__)


@dataclass
class VetoResult:
    ok: bool
    reason: str | None = None


class RiskGuardian:
    """
    Deterministic veto layer executed before any orders are considered 'approved'.
    Rules:
      - Total BUY notional <= available cash
      - No SELL more than position shares
      - No position exceeds single-name concentration cap
      - Projected annualized volatility <= target
    """

    def review_latest_batch(self, session: Session) -> OrderBatch | None:
        batch = (
            session.query(OrderBatch)
            .order_by(OrderBatch.created_at.desc())
            .first()
        )
        if not batch or batch.status != OrderBatchStatus.PENDING:
            logger.info("No pending order batch found.")
            return batch

        thesis: Thesis | None = session.query(Thesis).order_by(Thesis.created_at.desc()).first()
        constraints = (thesis.constraints_dict() if thesis else {
            "max_single_asset_allocation_pct": 15.0,
            "min_cash_reserve_pct": 5.0,
            "target_annual_volatility_pct": 18.0,
        })

        state = compute_portfolio_state(session)
        orders = list(batch.orders)

        check = self._evaluate(session, orders, state, constraints)
        if check.ok:
            batch.status = OrderBatchStatus.APPROVED
            for o in orders:
                o.status = OrderStatus.APPROVED
            logger.info("Risk checks passed. Batch approved.")
        else:
            batch.status = OrderBatchStatus.VETOED
            for o in orders:
                o.status = OrderStatus.VETOED
            logger.critical("Risk veto: %s", check.reason)
        session.add(batch)
        session.flush()
        return batch

    def _evaluate(self, session: Session, orders: list[Order], state, constraints: dict) -> VetoResult:
        prices = state.last_prices
        buy_notional = sum(prices.get(o.ticker, 0.0) * o.quantity for o in orders if o.action == OrderAction.BUY)
        if buy_notional > state.cash + 1e-6:
            return VetoResult(False, f"Insufficient cash: buy notional {buy_notional:.2f} > cash {state.cash:.2f}")

        for o in orders:
            if o.action == OrderAction.SELL:
                held = state.position_map.get(o.ticker, 0.0)
                if o.quantity > held + 1e-6:
                    return VetoResult(False, f"Attempt to sell {o.quantity} {o.ticker} > held {held}")

        simulated = dict(state.position_map)
        for o in orders:
            q = o.quantity if o.action == OrderAction.BUY else -o.quantity
            simulated[o.ticker] = simulated.get(o.ticker, 0.0) + q
            if simulated[o.ticker] <= 0:
                simulated.pop(o.ticker, None)

        equity_after = sum(prices.get(t, 0.0) * q for t, q in simulated.items())
        max_single_pct = float(constraints["max_single_asset_allocation_pct"]) / 100.0
        for t, q in simulated.items():
            w = (prices.get(t, 0.0) * q) / max(equity_after, 1e-9)
            if w > max_single_pct + 1e-6:
                return VetoResult(False, f"Concentration breach: {t} weight {w:.2%} > cap {max_single_pct:.2%}")

        tickers = list(simulated.keys())
        if tickers:
            cov = compute_covariance_from_prices(session, tickers, lookback_days=90)
            weights = np.array([(prices.get(t, 0.0) * simulated[t]) / max(equity_after, 1e-9) for t in tickers])
            target_ann_vol = float(constraints["target_annual_volatility_pct"]) / 100.0
            proj_ann_vol = project_portfolio_volatility(cov, weights)
            if proj_ann_vol > target_ann_vol + 1e-6:
                return VetoResult(False, f"Volatility breach: projected {proj_ann_vol:.2%} > target {target_ann_vol:.2%}")

        return VetoResult(True)
