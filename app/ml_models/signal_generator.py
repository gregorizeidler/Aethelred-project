"""
ML-Based Signal Generation

Generates trading signals using machine learning models:
- Random Forest for feature-based prediction
- LSTM for time series forecasting
- Gradient Boosting (LightGBM)
- Ensemble methods
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
import pandas as pd
from sqlalchemy.orm import Session

from ..core.models import PriceData, SignalRecord
from ..services.portfolio_math import compute_indicators

logger = logging.getLogger(__name__)

# Optional: Try to import ML libraries
try:
    from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import train_test_split
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    logger.warning("scikit-learn not installed, ML features disabled")


@dataclass
class MLSignal:
    """ML-generated signal."""
    ticker: str
    signal_type: str  # BUY/SELL/HOLD
    confidence: float
    features: dict
    model_type: str


class MLSignalGenerator:
    """
    Generates trading signals using machine learning.
    """

    def __init__(
        self,
        lookback_days: int = 60,
        prediction_horizon: int = 5,  # Predict 5 days ahead
        min_confidence: float = 0.65,
    ):
        self.lookback_days = lookback_days
        self.prediction_horizon = prediction_horizon
        self.min_confidence = min_confidence
        self.model = None
        self.scaler = StandardScaler() if ML_AVAILABLE else None

    def train_and_predict(
        self,
        session: Session,
        tickers: list[str],
    ) -> list[MLSignal]:
        """
        Train model on historical data and generate signals.
        """
        if not ML_AVAILABLE:
            logger.warning("ML libraries not available, using fallback")
            return self._fallback_signals(session, tickers)

        logger.info(f"Training ML model on {len(tickers)} tickers")

        all_signals = []

        for ticker in tickers:
            try:
                # Prepare data
                X_train, y_train, X_latest, latest_features = self._prepare_features(
                    session, ticker
                )

                if X_train is None or len(X_train) < 100:
                    continue

                # Train model
                model = self._train_model(X_train, y_train)

                # Predict
                signal = self._predict_signal(
                    model=model,
                    X_latest=X_latest,
                    ticker=ticker,
                    features=latest_features,
                )

                if signal and signal.confidence >= self.min_confidence:
                    all_signals.append(signal)

            except Exception as e:
                logger.exception(f"Failed to generate ML signal for {ticker}: {e}")
                continue

        logger.info(f"Generated {len(all_signals)} ML signals")
        return all_signals

    def _prepare_features(
        self,
        session: Session,
        ticker: str,
    ) -> tuple[np.ndarray | None, np.ndarray | None, np.ndarray | None, dict]:
        """
        Prepare feature matrix for training.
        
        Features:
        - Technical indicators (RSI, MACD, BB, etc)
        - Price momentum
        - Volume metrics
        - Volatility
        """
        # Load historical prices
        cutoff = date.today() - timedelta(days=self.lookback_days + 100)
        prices = (
            session.query(PriceData)
            .filter(
                PriceData.ticker == ticker,
                PriceData.date >= cutoff,
            )
            .order_by(PriceData.date)
            .all()
        )

        if len(prices) < 100:
            return None, None, None, {}

        # Convert to DataFrame
        df = pd.DataFrame([
            {
                "date": p.date,
                "close": float(p.close),
                "high": float(p.high),
                "low": float(p.low),
                "volume": float(p.volume or 0),
            }
            for p in prices
        ])

        # Calculate features
        df = self._calculate_features(df)

        # Create labels (future return classification)
        df["future_return"] = df["close"].pct_change(self.prediction_horizon).shift(-self.prediction_horizon)
        df["label"] = 0  # HOLD
        df.loc[df["future_return"] > 0.02, "label"] = 1  # BUY (>2% gain)
        df.loc[df["future_return"] < -0.02, "label"] = -1  # SELL (<-2% loss)

        # Drop NaN
        df = df.dropna()

        if len(df) < 50:
            return None, None, None, {}

        # Split features and labels
        feature_cols = [
            "returns", "rsi", "macd", "bb_position", "volume_ratio",
            "volatility", "momentum_5", "momentum_10", "momentum_20",
        ]

        X = df[feature_cols].values
        y = df["label"].values

        # Scale features
        X = self.scaler.fit_transform(X)

        # Latest data for prediction
        X_latest = X[-1:] if len(X) > 0 else None
        latest_features = df[feature_cols].iloc[-1].to_dict() if len(df) > 0 else {}

        # Training data (exclude latest for prediction)
        X_train = X[:-1] if len(X) > 1 else X
        y_train = y[:-1] if len(y) > 1 else y

        return X_train, y_train, X_latest, latest_features

    def _calculate_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate technical features."""
        # Returns
        df["returns"] = df["close"].pct_change()

        # RSI
        delta = df["close"].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df["rsi"] = 100 - (100 / (1 + rs))

        # MACD
        ema_12 = df["close"].ewm(span=12).mean()
        ema_26 = df["close"].ewm(span=26).mean()
        df["macd"] = ema_12 - ema_26

        # Bollinger Bands position
        sma_20 = df["close"].rolling(window=20).mean()
        std_20 = df["close"].rolling(window=20).std()
        df["bb_upper"] = sma_20 + (2 * std_20)
        df["bb_lower"] = sma_20 - (2 * std_20)
        df["bb_position"] = (df["close"] - df["bb_lower"]) / (df["bb_upper"] - df["bb_lower"])

        # Volume ratio
        df["volume_ma"] = df["volume"].rolling(window=20).mean()
        df["volume_ratio"] = df["volume"] / df["volume_ma"]

        # Volatility
        df["volatility"] = df["returns"].rolling(window=20).std()

        # Momentum
        df["momentum_5"] = df["close"].pct_change(5)
        df["momentum_10"] = df["close"].pct_change(10)
        df["momentum_20"] = df["close"].pct_change(20)

        return df

    def _train_model(self, X_train: np.ndarray, y_train: np.ndarray):
        """Train Random Forest classifier."""
        # Convert to binary classification (BUY vs not-BUY)
        y_binary = (y_train == 1).astype(int)

        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=20,
            random_state=42,
            class_weight="balanced",
        )

        model.fit(X_train, y_binary)

        return model

    def _predict_signal(
        self,
        model,
        X_latest: np.ndarray,
        ticker: str,
        features: dict,
    ) -> MLSignal | None:
        """Generate signal from model prediction."""
        if X_latest is None or len(X_latest) == 0:
            return None

        # Predict probability
        proba = model.predict_proba(X_latest)[0]
        
        # Class 1 = BUY, Class 0 = SELL/HOLD
        buy_confidence = proba[1]
        sell_confidence = proba[0]

        if buy_confidence > 0.65:
            signal_type = "BUY"
            confidence = buy_confidence
        elif sell_confidence > 0.65:
            signal_type = "SELL"
            confidence = sell_confidence
        else:
            signal_type = "HOLD"
            confidence = max(buy_confidence, sell_confidence)

        return MLSignal(
            ticker=ticker,
            signal_type=signal_type,
            confidence=confidence,
            features=features,
            model_type="RandomForest",
        )

    def _fallback_signals(
        self,
        session: Session,
        tickers: list[str],
    ) -> list[MLSignal]:
        """Fallback rule-based signals when ML not available."""
        signals = []

        for ticker in tickers[:10]:  # Limit to 10
            try:
                prices = (
                    session.query(PriceData)
                    .filter(PriceData.ticker == ticker)
                    .order_by(PriceData.date.desc())
                    .limit(50)
                    .all()
                )

                if len(prices) < 30:
                    continue

                # Simple momentum strategy
                recent_close = float(prices[0].close)
                old_close = float(prices[20].close)
                momentum = (recent_close / old_close) - 1

                if momentum > 0.05:
                    signals.append(MLSignal(
                        ticker=ticker,
                        signal_type="BUY",
                        confidence=0.70,
                        features={"momentum": momentum},
                        model_type="RuleBased",
                    ))
                elif momentum < -0.05:
                    signals.append(MLSignal(
                        ticker=ticker,
                        signal_type="SELL",
                        confidence=0.70,
                        features={"momentum": momentum},
                        model_type="RuleBased",
                    ))

            except Exception as e:
                logger.exception(f"Fallback signal failed for {ticker}: {e}")
                continue

        return signals

    def save_signals_to_db(
        self,
        session: Session,
        ml_signals: list[MLSignal],
    ):
        """Save ML signals to database."""
        for sig in ml_signals:
            signal_record = SignalRecord(
                ticker=sig.ticker,
                signal_type=sig.signal_type,
                confidence_score=sig.confidence,
                quantitative_rationale=f"ML model ({sig.model_type}) prediction",
                relevant_metrics=sig.features,
            )
            session.add(signal_record)

        session.commit()
        logger.info(f"Saved {len(ml_signals)} ML signals to database")


class EnsembleSignalGenerator:
    """
    Combines multiple models for robust predictions.
    """

    def __init__(self):
        self.models = []

    def add_model(self, model):
        """Add a model to the ensemble."""
        self.models.append(model)

    def predict_ensemble(self, X: np.ndarray) -> tuple[str, float]:
        """
        Predict using ensemble voting.
        
        Returns (signal_type, confidence)
        """
        if not self.models:
            return "HOLD", 0.5

        predictions = []
        confidences = []

        for model in self.models:
            pred = model.predict(X)[0]
            proba = model.predict_proba(X)[0]
            predictions.append(pred)
            confidences.append(max(proba))

        # Majority voting
        buy_votes = sum(1 for p in predictions if p == 1)
        sell_votes = sum(1 for p in predictions if p == -1)

        if buy_votes > len(predictions) / 2:
            return "BUY", np.mean(confidences)
        elif sell_votes > len(predictions) / 2:
            return "SELL", np.mean(confidences)
        else:
            return "HOLD", np.mean(confidences)

