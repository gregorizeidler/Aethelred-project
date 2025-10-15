from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

import numpy as np
import pandas as pd
from pydantic import ValidationError
from sqlalchemy import func
from sqlalchemy.orm import Session

from config import settings
from ..core.models import FundamentalData, PriceData, Security, SignalRecord, Thesis
from ..core.pydantic_models import AlphaSignalsResponseModel
from ..prompts.prompts import alpha_hunter_prompt
from ..services.portfolio_math import compute_indicators

logger = logging.getLogger(__name__)


@dataclass
class IndicatorRow:
    ticker: str
    rsi: float
    macd_signal: str
    sma_50_above_200: bool
    momentum_21d: float
    volume_surge: float


class AlphaHunter:
    """
    Alpha Hunter:
    - Builds a feature table for S&P 500 constituents (technical + fundamental)
    - Uses LLM to choose/justify BUY/SELL signals consistent with Strategist mandate
    - Pydantic-validates and stores SignalRecord rows
    """

    def __init__(self, bus: Any) -> None:
        self.bus = bus

    def _collect_features(self, session: Session) -> pd.DataFrame:
        """Create a technical indicator panel for last ~1y per ticker."""
        cutoff = datetime.now(tz=settings.TIMEZONE).date() - timedelta(days=365)
        q = (
            session.query(PriceData)
            .filter(PriceData.date >= cutoff)
            .order_by(PriceData.ticker, PriceData.date)
        )
        rows = q.all()
        if not rows:
            logger.warning("No PriceData rows found; Alpha Hunter will be no-op.")
            return pd.DataFrame()

        df = pd.DataFrame(
            [
                {
                    "ticker": r.ticker,
                    "date": r.date,
                    "close": float(r.close),
                    "volume": float(r.volume or 0.0),
                }
                for r in rows
            ]
        )
        feats = []
        for t, g in df.groupby("ticker"):
            g = g.sort_values("date").reset_index(drop=True)
            ind = compute_indicators(g["close"].to_numpy(), g["volume"].to_numpy())
            feats.append(
                {
                    "ticker": t,
                    "rsi": ind.rsi,
                    "macd_signal": ind.macd_signal,
                    "sma_50_above_200": ind.sma_50 > ind.sma_200,
                    "momentum_21d": ind.momentum_21d,
                    "volume_surge": ind.volume_surge,
                }
            )
        return pd.DataFrame(feats)

    def _merge_fundamentals(self, session: Session, features: pd.DataFrame) -> pd.DataFrame:
        """Attach simplified fundamental metrics (P/E, P/B, D/E)."""
        if features.empty:
            return features
        tickers = features["ticker"].tolist()
        latest = (
            session.query(
                FundamentalData.ticker,
                func.max(FundamentalData.period_end).label("max_date"),
            )
            .filter(FundamentalData.ticker.in_(tickers))
            .group_by(FundamentalData.ticker)
            .subquery()
        )
        q = (
            session.query(FundamentalData)
            .join(
                latest,
                (FundamentalData.ticker == latest.c.ticker)
                & (FundamentalData.period_end == latest.c.max_date),
            )
            .filter(FundamentalData.ticker.in_(tickers))
        )
        rows = q.all()
        fdf = pd.DataFrame(
            [
                {
                    "ticker": r.ticker,
                    "pe": r.pe,
                    "pb": r.pb,
                    "de": r.debt_to_equity,
                }
                for r in rows
            ]
        )
        
        # Only merge if we have fundamental data
        if not fdf.empty and "ticker" in fdf.columns:
            return features.merge(fdf, on="ticker", how="left")
        return features

    def _call_llm(self, prompt: str, features_data: list[dict] | None = None) -> dict:
        """Call LLM or deterministic fallback producing a compact set of signals."""
        if os.getenv("LLM_DISABLED", "").lower() in {"1", "true", "yes"} or not os.getenv("OPENAI_API_KEY"):
            logger.warning("LLM disabled for Alpha Hunter; using rule-based shortlist.")
            # Use features passed directly instead of parsing from prompt
            if features_data is None:
                logger.warning("No features data provided to fallback logic")
                return {"signals": []}
            
            ideas: list[dict] = []
            logger.info(f"Alpha Hunter processing {len(features_data)} features")
            for row in features_data[:30]:
                rsi = float(row.get("rsi", 50))
                mom = float(row.get("momentum_21d", 0))
                de = float(row.get("de", 0) or 0)
                ticker = row["ticker"]
                # More aggressive BUY signals: RSI 35-75, momentum > -0.02
                if 35 <= rsi <= 75 and mom > -0.02:
                    confidence = min(0.9, 0.55 + abs(mom) / 50)
                    ideas.append(
                        {
                            "ticker": ticker,
                            "signal_type": "BUY",
                            "confidence_score": confidence,
                            "quantitative_rationale": f"RSI at {rsi:.1f} with momentum {mom:.2%}; good entry opportunity.",
                            "relevant_metrics": {"RSI": rsi, "Momentum21D": mom, "D/E": de},
                        }
                    )
                # More aggressive SELL signals: RSI >= 70 or negative momentum
                elif rsi >= 70 or (mom < -0.05):
                    confidence = min(0.9, 0.50 + abs(mom) / 50)
                    ideas.append(
                        {
                            "ticker": ticker,
                            "signal_type": "SELL",
                            "confidence_score": confidence,
                            "quantitative_rationale": f"RSI at {rsi:.1f} or negative momentum {mom:.2%}; profit-taking opportunity.",
                            "relevant_metrics": {"RSI": rsi, "Momentum21D": mom, "D/E": de},
                        }
                    )
            return {"signals": ideas[:20]}

        try:
            from openai import OpenAI  # type: ignore
        except Exception as ex:  # pragma: no cover
            logger.exception("OpenAI SDK import failed; using fallback: %s", ex)
            return {"signals": []}

        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        try:
            response = client.responses.create(  # type: ignore[attr-defined]
                model="gpt-5-pro-analytical",
                input=prompt,
                temperature=0.1,
                extra_headers={"x-use-json-schema": "true"},
            )
            text = response.output_text  # type: ignore[attr-defined]
        except Exception:
            chat = client.chat.completions.create(  # type: ignore
                model="gpt-5-pro-analytical",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
            )
            text = chat.choices[0].message.content  # type: ignore

        try:
            return json.loads(text)
        except Exception:
            logger.error("Alpha Hunter LLM returned non-JSON; returning empty.")
            return {"signals": []}

    def run(self, session: Session) -> list[SignalRecord]:
        """Produce and store ranked TradeSignal objects."""
        thesis: Thesis | None = session.query(Thesis).order_by(Thesis.created_at.desc()).first()
        if thesis is None:
            logger.warning("No thesis found; Alpha Hunter will proceed with neutral constraints.")

        features = self._collect_features(session)
        features = self._merge_fundamentals(session, features)
        if features.empty:
            return []

        payload = {"thesis": thesis.to_dict() if thesis else {}, "features": features.to_dict(orient="records")}
        prompt = alpha_hunter_prompt(payload)
        # Pass features data directly for fallback logic
        llm_json = self._call_llm(prompt, features_data=payload["features"])

        try:
            response_model = AlphaSignalsResponseModel.model_validate(llm_json)
        except ValidationError as ve:
            logger.exception("Alpha signal validation failed: %s", ve)
            return []

        out: list[SignalRecord] = []
        for sig in response_model.signals:
            rec = SignalRecord.from_pydantic(sig)
            out.append(rec)
        return out
