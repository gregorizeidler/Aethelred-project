from __future__ import annotations

import json
import logging
import os
from typing import Any

import numpy as np
import pandas as pd
from pydantic import ValidationError
from sqlalchemy.orm import Session

from config import settings
from ..core.models import (
    Order,
    OrderAction,
    OrderBatch,
    OrderBatchStatus,
    Position,
    PortfolioSnapshot,
    PriceData,
    SignalRecord,
    Thesis,
)
from ..core.pydantic_models import OrderModel, OrdersResponseModel, PortfolioStateModel
from ..prompts.prompts import portfolio_manager_prompt
from ..services.portfolio_math import (
    compute_covariance_from_prices,
    compute_portfolio_state,
    size_positions_vol_parity,
)

logger = logging.getLogger(__name__)


class PortfolioManager:
    """
    Portfolio Manager:
    - Reads thesis, signals, and current portfolio state
    - Computes target allocations honoring constraints and correlation
    - Calls LLM to finalize explicit orders with justifications
    """

    def __init__(self, bus: Any) -> None:
        self.bus = bus

    def _pull_market_cov(self, session: Session, tickers: list[str]) -> pd.DataFrame:
        """Estimate covariance matrix for tickers from recent returns."""
        if not tickers:
            return pd.DataFrame()
        cov = compute_covariance_from_prices(session, tickers, lookback_days=90)
        return cov

    def _call_llm(self, prompt: str, input_json: dict = None) -> dict:
        """Call OpenAI or deterministic fallback to convert targets to discrete orders."""
        if os.getenv("LLM_DISABLED", "").lower() in {"1", "true", "yes"} or not os.getenv("OPENAI_API_KEY"):
            logger.info("PM using rule-based fallback (LLM disabled)")
            
            # Use input_json directly instead of parsing prompt
            payload = input_json or {}
            
            orders = []
            current = {p["ticker"]: p["quantity"] for p in payload.get("portfolio_state", {}).get("positions", [])}
            targets = {t["ticker"]: t["target_shares"] for t in payload.get("targets", [])}
            
            logger.info(f"PM fallback: {len(current)} current positions, {len(targets)} target allocations")
            
            for tkr, tgt in targets.items():
                cur = float(current.get(tkr, 0))
                diff = float(tgt) - cur
                if abs(diff) < 1.0:  # Changed from 1e-6 to 1.0 for more practical threshold
                    logger.debug(f"PM: Skipping {tkr}, diff too small: {diff:.2f} shares")
                    continue
                action = "BUY" if diff > 0 else "SELL"
                quantity = int(abs(diff))
                if quantity > 0:
                    orders.append(
                        {
                            "ticker": tkr,
                            "action": action,
                            "quantity": quantity,
                            "justification": f"Rule-based vol-parity rebalance: {tgt:.0f} target vs {cur:.0f} current",
                        }
                    )
                    logger.info(f"PM order: {action} {quantity} {tkr} (target: {tgt:.0f}, current: {cur:.0f})")
            
            logger.info(f"PM fallback generated {len(orders)} orders")
            return {"orders": orders}

        try:
            from openai import OpenAI  # type: ignore
        except Exception as ex:  # pragma: no cover
            logger.exception("OpenAI SDK import failed; using fallback: %s", ex)
            return {"orders": []}

        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        try:
            response = client.responses.create(  # type: ignore[attr-defined]
                model="gpt-5-pro-decision-engine",
                input=prompt,
                temperature=0.1,
                extra_headers={"x-use-json-schema": "true"},
            )
            text = response.output_text  # type: ignore[attr-defined]
        except Exception:
            chat = client.chat.completions.create(  # type: ignore
                model="gpt-5-pro-decision-engine",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
            )
            text = chat.choices[0].message.content  # type: ignore
        try:
            return json.loads(text)
        except Exception:
            logger.error("PM LLM returned non-JSON; empty order list.")
            return {"orders": []}

    def run(self, session: Session) -> tuple[list[Order], OrderBatch]:
        """Create and persist orders + batch."""
        thesis: Thesis | None = session.query(Thesis).order_by(Thesis.created_at.desc()).first()
        if thesis is None:
            logger.warning("No thesis present; using default conservative constraints.")

        state = compute_portfolio_state(session)
        signals = (
            session.query(SignalRecord)
            .order_by(SignalRecord.created_at.desc())
            .limit(200)
            .all()
        )

        tickers = sorted(
            set(state.position_map.keys()) | {s.ticker for s in signals if s.confidence_score >= 0.55}
        )[:25]

        if not tickers:
            batch = OrderBatch(status=OrderBatchStatus.EMPTY)
            return [], batch

        cov = self._pull_market_cov(session, tickers)
        constraints = (thesis.constraints_dict() if thesis else {
            "max_single_asset_allocation_pct": 15.0,
            "min_cash_reserve_pct": 5.0,
            "target_annual_volatility_pct": 18.0,
        })
        prices = {t: state.last_prices.get(t, 0.0) for t in tickers}
        targets = size_positions_vol_parity(
            tickers=tickers,
            covariance=cov,
            cash=state.cash,
            prices=prices,
            total_equity=state.equity,
            max_single_pct=float(constraints["max_single_asset_allocation_pct"]),
            min_cash_pct=float(constraints["min_cash_reserve_pct"]),
        )

        input_json = {
            "thesis": thesis.to_dict() if thesis else {},
            "portfolio_state": PortfolioStateModel.from_state(state).model_dump(),
            "signals": [s.to_dict() for s in signals],
            "targets": targets,
        }
        prompt = portfolio_manager_prompt(input_json)
        llm_json = self._call_llm(prompt, input_json=input_json)

        try:
            orders_resp = OrdersResponseModel.model_validate(llm_json)
        except ValidationError as ve:
            logger.exception("PM order validation failed: %s", ve)
            orders_resp = OrdersResponseModel(orders=[])

        batch = OrderBatch(status=OrderBatchStatus.PENDING)
        out: list[Order] = []
        for om in orders_resp.orders:
            order = Order(
                ticker=om.ticker,
                action=OrderAction[om.action],
                quantity=int(om.quantity),
                justification=om.justification,
                status="PENDING",
                batch=batch,
            )
            out.append(order)
        return out, batch
