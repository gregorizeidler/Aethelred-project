from __future__ import annotations

import logging
from datetime import date, timedelta

import pandas as pd
import requests
import yfinance as yf
from sqlalchemy.orm import Session

from config import settings
from ..core.models import FundamentalData, MacroSeries, NewsSentiment, PriceData, Security

logger = logging.getLogger(__name__)


SP500_DEFAULT = [
    "AAPL", "MSFT", "AMZN", "GOOGL", "GOOG", "META", "NVDA", "BRK-B", "UNH", "XOM",
    "JNJ", "V", "JPM", "WMT", "PG", "MA", "HD", "CVX", "ABBV", "LLY",
]


class DataIngestionService:
    """
    Fetches and persists:
      - OHLCV from Yahoo (yfinance)
      - Macro series from FRED
      - News sentiments (NewsAPI + heuristic fallback)
      - Fundamental snapshots from SEC EDGAR (placeholder)
    """

    def update_sp500_universe(self, session: Session) -> None:
        existing = {s.ticker for s in session.query(Security).all()}
        for t in SP500_DEFAULT:
            if t not in existing:
                session.add(Security(ticker=t, name=None, sector=None))
        session.flush()

    def ingest_daily_prices(self, session: Session, tickers: list[str] | None = None) -> None:
        tickers = tickers or [s.ticker for s in session.query(Security).all()]
        if not tickers:
            return
        end = date.today()
        start = end - timedelta(days=730)  # 2 years of historical data
        logger.info("Downloading prices for %d tickers via yfinance...", len(tickers))
        try:
            data = yf.download(
                tickers=" ".join(tickers),
                start=start.isoformat(),
                end=end.isoformat(),
                interval="1d",
                auto_adjust=False,
                group_by="ticker",
                progress=False,
                threads=True,
            )
        except Exception as ex:
            logger.exception("yfinance download failed: %s", ex)
            return

        if isinstance(data.columns, pd.MultiIndex):
            for t in tickers:
                if t not in data.columns.levels[0]:
                    continue
                df = data[t].reset_index()
                self._upsert_prices(session, t, df)
        else:
            df = data.reset_index()
            if {"Open", "High", "Low", "Close", "Volume"}.issubset(df.columns):
                for t in tickers:
                    self._upsert_prices(session, t, df)

    def _upsert_prices(self, session: Session, ticker: str, df: pd.DataFrame) -> None:
        df = df.rename(
            columns={"Date": "date", "Open": "open", "High": "high", "Low": "low", "Close": "close", "Volume": "volume"}
        )
        for _, r in df.iterrows():
            if pd.isna(r["close"]):
                continue
            session.merge(
                PriceData(
                    ticker=ticker,
                    date=pd.Timestamp(r["date"]).date(),
                    open=float(r["open"]),
                    high=float(r["high"]),
                    low=float(r["low"]),
                    close=float(r["close"]),
                    volume=float(r.get("volume", 0.0) or 0.0),
                )
            )
        session.flush()

    def ingest_macro_and_news(self, session: Session) -> None:
        self._ingest_fred(session, ["DGS10", "DGS2", "CPIAUCSL", "UNRATE"])
        self._ingest_market_news(session)

    def _ingest_fred(self, session: Session, series_list: list[str]) -> None:
        if not settings.FRED_API_KEY:
            logger.warning("FRED_API_KEY not set; skipping macro ingestion.")
            return
        base = "https://api.stlouisfed.org/fred/series/observations"
        end = date.today()
        start = end - timedelta(days=120)
        for series in series_list:
            params = {
                "series_id": series,
                "api_key": settings.FRED_API_KEY,
                "file_type": "json",
                "observation_start": start.isoformat(),
                "observation_end": end.isoformat(),
            }
            try:
                resp = requests.get(base, params=params, timeout=20)
                resp.raise_for_status()
                data = resp.json().get("observations", [])
                for obs in data:
                    val = obs.get("value")
                    if val in {".", None}:
                        continue
                    session.merge(
                        MacroSeries(series=series, date=pd.to_datetime(obs["date"]).date(), value=float(val))
                    )
                session.flush()
            except Exception as ex:
                logger.exception("FRED fetch failed for %s: %s", series, ex)

    def _ingest_market_news(self, session: Session) -> None:
        today = date.today()
        exists = (
            session.query(NewsSentiment).filter(NewsSentiment.date == today, NewsSentiment.ticker == None).first()  # noqa: E711
        )
        if exists:
            return

        if settings.NEWS_API_KEY:
            try:
                r = requests.get(
                    "https://newsapi.org/v2/top-headlines",
                    params={"category": "business", "language": "en", "pageSize": 50},
                    headers={"Authorization": f"Bearer {settings.NEWS_API_KEY}"},
                    timeout=15,
                )
                r.raise_for_status()
                articles = r.json().get("articles", [])
                text = " ".join(a.get("title", "") + " " + (a.get("description") or "") for a in articles)
                pos = sum(w in text.lower() for w in ["beat", "surge", "rally", "strong", "growth"]
                )
                neg = sum(w in text.lower() for w in ["miss", "fall", "drop", "weak", "cut"]
                )
                score = (pos - neg) / max(len(articles), 1)
                session.add(NewsSentiment(ticker=None, date=today, sentiment_score=float(score), summary="Top headlines"))
            except Exception as ex:
                logger.exception("NewsAPI fetch failed: %s", ex)
                session.add(NewsSentiment(ticker=None, date=today, sentiment_score=0.0, summary="Neutral (fallback)"))
        else:
            session.add(NewsSentiment(ticker=None, date=today, sentiment_score=0.0, summary="Neutral (no API key)"))
        session.flush()

    def ingest_fundamentals(self, session: Session) -> None:
        if not settings.SEC_USER_AGENT:
            logger.warning("SEC_USER_AGENT not set; skipping fundamentals ingestion.")
            return

        tickers = [s.ticker for s in session.query(Security).all()][:50]
        for t in tickers:
            try:
                today = date.today()
                session.merge(
                    FundamentalData(
                        ticker=t,
                        period_end=today,
                        pe=None,
                        pb=None,
                        debt_to_equity=None,
                        revenue=None,
                        net_income=None,
                    )
                )
            except Exception as ex:
                logger.exception("Fundamentals ingest failed for %s: %s", t, ex)
        session.flush()
