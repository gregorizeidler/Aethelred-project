from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timedelta

from pydantic import ValidationError
from sqlalchemy.orm import Session

from config import settings
from ..core.models import MacroSeries, NewsSentiment, Thesis
from ..core.pydantic_models import StrategistThesisModel
from ..prompts.prompts import strategist_prompt
from ..services.portfolio_math import yield_curve_slope_bp

logger = logging.getLogger(__name__)


class Strategist:
    """
    The Strategist agent:
    - Aggregates macro data, news sentiment, yield curve shape
    - Calls LLM to produce a weekly StrategistThesisModel (Pydantic-validated)
    - Persists Thesis in DB and publishes via message bus
    """

    def __init__(self, bus: object) -> None:
        self.bus = bus

    # ---- LLM helper ----
    def _call_llm(self, prompt: str) -> dict[str, object]:
        """Call OpenAI (if configured) to get JSON. If not, return a stub."""
        if os.getenv("LLM_DISABLED", "").lower() in {"1", "true", "yes"} or not os.getenv("OPENAI_API_KEY"):
            logger.warning("LLM disabled or OPENAI_API_KEY missing; using heuristic thesis.")
            return {
                "market_regime": "Volatile Sideways",
                "sector_allocation_bias": {
                    "overweight": ["Technology", "Industrials"],
                    "underweight": ["Consumer Staples"],
                    "neutral": ["Health Care", "Financials"],
                },
                "factor_tilts": ["Favor Low-Volatility", "Value Orientation"],
                "constraints": {
                    "max_single_asset_allocation_pct": 15.0,
                    "min_cash_reserve_pct": 5.0,
                    "target_annual_volatility_pct": 18.0,
                },
                "rationale": (
                    "With mixed economic signals and a mildly inverted yield curve, we expect choppy conditions. "
                    "Maintain a balanced stance with a tilt toward quality/low-vol and selective value exposure while keeping cash available for dislocations."
                ),
            }

        try:
            from openai import OpenAI  # type: ignore
        except Exception as ex:  # pragma: no cover
            logger.exception("OpenAI SDK import failed; using heuristic fallback: %s", ex)
            return {
                "market_regime": "Volatile Sideways",
                "sector_allocation_bias": {
                    "overweight": ["Technology", "Industrials"],
                    "underweight": ["Consumer Staples"],
                    "neutral": ["Health Care", "Financials"],
                },
                "factor_tilts": ["Favor Low-Volatility", "Value Orientation"],
                "constraints": {
                    "max_single_asset_allocation_pct": 15.0,
                    "min_cash_reserve_pct": 5.0,
                    "target_annual_volatility_pct": 18.0,
                },
                "rationale": "Heuristic fallback due to missing SDK.",
            }

        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        try:
            response = client.responses.create(  # type: ignore[attr-defined]
                model="gpt-5-pro-research-enabled",
                input=prompt,
                temperature=0.2,
                extra_headers={"x-use-json-schema": "true"},
            )
            text = response.output_text  # type: ignore[attr-defined]
        except Exception:  # pragma: no cover
            chat = client.chat.completions.create(  # type: ignore
                model="gpt-5-pro-research-enabled",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
            )
            text = chat.choices[0].message.content  # type: ignore

        try:
            return json.loads(text)
        except Exception:
            logger.error("LLM did not return valid JSON; using heuristic thesis.")
            return {
                "market_regime": "Volatile Sideways",
                "sector_allocation_bias": {
                    "overweight": ["Technology", "Industrials"],
                    "underweight": ["Consumer Staples"],
                    "neutral": ["Health Care", "Financials"],
                },
                "factor_tilts": ["Favor Low-Volatility", "Value Orientation"],
                "constraints": {
                    "max_single_asset_allocation_pct": 15.0,
                    "min_cash_reserve_pct": 5.0,
                    "target_annual_volatility_pct": 18.0,
                },
                "rationale": "Heuristic fallback due to invalid JSON.",
            }

    def run(self, session: Session) -> Thesis:
        """Build inputs, call the LLM, persist Thesis ORM object."""
        now = datetime.now(tz=settings.TIMEZONE)
        last_week = now.date() - timedelta(days=7)
        macro = (
            session.query(MacroSeries)
            .filter(MacroSeries.date >= last_week)
            .order_by(MacroSeries.date.asc())
            .all()
        )
        sentiments = (
            session.query(NewsSentiment)
            .filter(NewsSentiment.date >= last_week)
            .order_by(NewsSentiment.date.asc())
            .all()
        )

        yc_slope = yield_curve_slope_bp(macro)

        perf_summary = {
            "weekly_return_pct": 0.0,
            "volatility_annualized_pct": 0.0,
            "max_drawdown_pct": 0.0,
        }

        user_prompt = strategist_prompt(
            performance=perf_summary,
            macro=[m.to_dict() for m in macro],
            sentiment=[s.to_dict() for s in sentiments],
            yield_curve_slope_bp=yc_slope,
        )
        llm_json = self._call_llm(user_prompt)
        try:
            thesis_model = StrategistThesisModel.model_validate(llm_json)
        except ValidationError as ve:
            logger.exception("Strategist LLM output failed validation: %s", ve)
            thesis_model = StrategistThesisModel(
                market_regime="Volatile Sideways",
                sector_allocation_bias={
                    "overweight": ["Technology"],
                    "underweight": ["Consumer Staples"],
                    "neutral": [],
                },
                factor_tilts=["Favor Low-Volatility"],
                constraints={
                    "max_single_asset_allocation_pct": 15.0,
                    "min_cash_reserve_pct": 5.0,
                    "target_annual_volatility_pct": 18.0,
                },
                rationale="Validation fallback.",
            )

        monday = now.date() - timedelta(days=(now.weekday() + 1))  # Sunday week start
        orm_obj = Thesis.from_pydantic(monday, thesis_model)
        return orm_obj
