from __future__ import annotations

import numpy as np
import pandas as pd

from app.services.portfolio_math import project_portfolio_volatility


def test_project_portfolio_volatility_basic():
    cov = pd.DataFrame(np.eye(3) * 0.0001, columns=list("ABC"), index=list("ABC"))
    weights = np.array([0.5, 0.3, 0.2])
    vol = project_portfolio_volatility(cov, weights)
    daily_var = (0.25 + 0.09 + 0.04) * 0.0001
    expected = (daily_var ** 0.5) * (252 ** 0.5)
    assert abs(vol - expected) < 1e-9
