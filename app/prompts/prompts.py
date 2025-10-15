from __future__ import annotations

import json
from textwrap import dedent


def strategist_prompt(*, performance: dict, macro: list[dict], sentiment: list[dict], yield_curve_slope_bp: float) -> str:
    return dedent(f"""
    You are The Strategist, a disciplined macro/quant PM. You must output STRICT JSON (no prose).

    INPUTS:
    - Last week's portfolio performance (percent): {json.dumps(performance)}
    - Key macro data (last ~month): {json.dumps(macro)}
    - Market/News sentiment summaries: {json.dumps(sentiment)}
    - Yield curve slope (10y-2y) in basis points: {yield_curve_slope_bp}

    TASK:
    Produce a "Weekly Investment Thesis & Risk Mandate" with fields:
    {{
      "market_regime": <one of ["Risk-On Bull","Risk-Off Bear","Volatile Sideways"]>,
      "sector_allocation_bias": {{
        "overweight": [<sectors>],
        "underweight": [<sectors>],
        "neutral": [<sectors>]
      }},
      "factor_tilts": [<e.g., "Favor Low-Volatility","Target High-Growth","Value Orientation">],
      "constraints": {{
        "max_single_asset_allocation_pct": <float>,
        "min_cash_reserve_pct": <float>,
        "target_annual_volatility_pct": <float>
      }},
      "rationale": <~250 words of coherent, evidence-based justification>
    }}
    Return ONLY JSON.
    """)


def alpha_hunter_prompt(payload: dict) -> str:
    return dedent(f"""
    You are The Alpha Hunter, a pure quantitative analyst for a systematic equity fund.
    You must output STRICT JSON with candidate signals; NO commentary.

    CONTEXT: weekly thesis and risk mandate:
    {json.dumps(payload.get("thesis", {}))}

    FEATURES JSON:
    {json.dumps(payload.get("features", []))}

    OBJECTIVE:
    - Select up to 30 of the most compelling BUY/SELL trade ideas across the S&P 500.
    - Each idea must include a concise rationale referencing specific indicators or fundamentals.
    - Be consistent with the weekly mandate (sector biases, factor tilts, constraints).

    JSON TEMPLATE:
    {{
      "signals": [
        {{
          "ticker": "AAPL",
          "signal_type": "BUY",
          "confidence_score": 0.78,
          "quantitative_rationale": "Crossed 50d MA with expanding volume; momentum aligns with low-vol factor tilt.",
          "relevant_metrics": {{"RSI": 63.2, "Momentum21D": 4.1, "D/E": 1.3}}
        }},
        ...
      ]
    }}
    Return ONLY JSON.
    """)


def portfolio_manager_prompt(input_json: dict) -> str:
    return dedent(f"""
    You are the Portfolio Manager. Think and act like a real PM.

    INPUT JSON:
    {json.dumps(input_json)}

    REQUIREMENTS:
    1) Review existing positions; trim/add based on signals and mandate.
    2) Respect constraints: max single-asset allocation, min cash reserve, volatility target.
    3) Perform risk-aware sizing (volatility parity was pre-computed for targets).
    4) Produce explicit orders (BUY/SELL in shares) to reach the target portfolio for the next open.
    5) Justify each order in one sentence linking to the weekly thesis and the daily signal.

    OUTPUT JSON SCHEMA:
    {{
      "orders": [
        {{"ticker": "AAPL", "action": "BUY", "quantity": 120, "justification": "..." }},
        ...
      ]
    }}
    Return ONLY JSON.
    """)
