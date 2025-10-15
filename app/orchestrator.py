from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta, timezone

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from redis import Redis

from config import settings
from .agents.alpha_hunter import AlphaHunter
from .agents.portfolio_manager import PortfolioManager
from .agents.risk_guardian import RiskGuardian
from .agents.strategist import Strategist
from .core.database import Base, engine, get_session
from .core.models import Order, OrderBatchStatus, Thesis
from .services.data_ingestion import DataIngestionService

logger = logging.getLogger(__name__)


class MessageBus:
    """
    Thin wrapper around Redis Pub/Sub for JSON messages.
    Provides channels:
      - data.ready
      - thesis.weekly
      - alpha.signals
      - pm.orders
      - risk.review
    """

    def __init__(self, url: str) -> None:
        self.redis = Redis.from_url(url, decode_responses=True)

    def publish(self, channel: str, payload: dict) -> None:
        self.redis.publish(channel, json.dumps(payload))

    def push_event(self, kind: str, payload: dict) -> None:
        self.publish(kind, {"ts": datetime.now(timezone.utc).isoformat(), **payload})


class Orchestrator:
    """
    Schedules and runs agents using APScheduler.
    Orchestrates data ingestion and message passing.
    """

    def __init__(self) -> None:
        self.scheduler = BackgroundScheduler(timezone=settings.TIMEZONE)
        self.bus = MessageBus(settings.REDIS_URL)
        self.data = DataIngestionService()
        self.strategist = Strategist(self.bus)
        self.alpha = AlphaHunter(self.bus)
        self.pm = PortfolioManager(self.bus)
        self.risk = RiskGuardian()

    # ----- Schema management -----
    def ensure_schema(self) -> None:
        """Create all tables if they do not exist."""
        logger.info("Ensuring database schema exists...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database schema ensured.")

    # ----- Scheduling -----
    def start(self) -> None:
        """Start the recurring schedules."""
        logger.info("Starting orchestrator schedules...")

        # Data ingestion: EOD prices and fresh macro/news (weekdays 18:00)
        self.scheduler.add_job(
            self.job_ingest_daily_data,
            trigger=CronTrigger(day_of_week="mon-fri", hour=18, minute=0),
            name="ingest_daily_data",
            replace_existing=True,
        )

        # Strategist: Weekly on Sunday 16:00
        self.scheduler.add_job(
            self.job_strategist_weekly,
            trigger=CronTrigger(day_of_week="sun", hour=16, minute=0),
            name="strategist_weekly",
            replace_existing=True,
        )

        # Alpha Hunter: Daily pre-market 08:00
        self.scheduler.add_job(
            self.job_alpha_daily,
            trigger=CronTrigger(day_of_week="mon-fri", hour=8, minute=0),
            name="alpha_daily",
            replace_existing=True,
        )

        # PM: Daily post-market 16:30
        self.scheduler.add_job(
            self.job_pm_daily,
            trigger=CronTrigger(day_of_week="mon-fri", hour=16, minute=30),
            name="pm_daily",
            replace_existing=True,
        )

        # Risk Guardian: Daily pre-execution 09:20
        self.scheduler.add_job(
            self.job_risk_guardian,
            trigger=CronTrigger(day_of_week="mon-fri", hour=9, minute=20),
            name="risk_pre_execution",
            replace_existing=True,
        )

        self.scheduler.start()
        logger.info("Orchestrator started.")

    def shutdown(self) -> None:
        """Shutdown the scheduler."""
        logger.info("Shutting down orchestrator...")
        self.scheduler.shutdown(wait=False)
        logger.info("Orchestrator stopped.")

    # ----- Composite run (for demos/tests) -----
    def run_once(self) -> None:
        """
        Run a full cycle immediately:
        ingest -> strategist (if Sunday-like) -> alpha -> pm -> risk.
        """
        logger.info("Running a one-shot simulation cycle...")
        self.ensure_schema()
        self.job_ingest_daily_data()
        # Run strategist if no thesis exists for current ISO week
        self.job_strategist_weekly(force_if_missing=True)
        self.job_alpha_daily()
        self.job_pm_daily()
        self.job_risk_guardian()
        logger.info("One-shot cycle complete.")

    # ----- Jobs -----
    def job_ingest_daily_data(self) -> None:
        logger.info("Starting data ingestion...")
        with get_session() as s:
            self.data.update_sp500_universe(s)
            self.data.ingest_daily_prices(s)
            self.data.ingest_macro_and_news(s)
            self.data.ingest_fundamentals(s)
            s.commit()
        self.bus.push_event("data.ready", {"message": "Daily data ingested."})
        logger.info("Data ingestion completed.")

    def job_strategist_weekly(self, force_if_missing: bool = False) -> None:
        logger.info("Running Strategist agent (weekly)...")
        with get_session() as s:
            if not force_if_missing:
                # If this week's thesis exists, skip
                week_start = datetime.now(tz=settings.TIMEZONE).date() - timedelta(
                    days=datetime.now(tz=settings.TIMEZONE).weekday() + 1
                )
                exists = (
                    s.query(Thesis)
                    .filter(Thesis.week_start_date == week_start)
                    .first()
                )
                if exists:
                    logger.info("Weekly thesis already exists; skipping.")
                    return
            thesis = self.strategist.run(s)
            s.add(thesis)
            s.commit()
        self.bus.push_event("thesis.weekly", {"id": thesis.id})
        logger.info("Strategist completed, thesis id=%s", thesis.id)

    def job_alpha_daily(self) -> None:
        logger.info("Running Alpha Hunter agent (daily)...")
        with get_session() as s:
            signals = self.alpha.run(s)
            s.add_all(signals)
            s.commit()
            logger.info("Alpha Hunter produced %d signals", len(signals))
        self.bus.push_event("alpha.signals", {"count": len(signals)})

    def job_pm_daily(self) -> None:
        logger.info("Running Portfolio Manager agent (daily)...")
        with get_session() as s:
            orders, batch = self.pm.run(s)
            s.add_all(orders)
            s.add(batch)
            s.commit()
            logger.info("PM emitted %d orders in batch %s", len(orders), batch.id)
        self.bus.push_event("pm.orders", {"batch_id": batch.id, "count": len(orders)})

    def job_risk_guardian(self) -> None:
        logger.info("Running Risk Guardian (pre-execution)...")
        with get_session() as s:
            reviewed_batch = self.risk.review_latest_batch(s)
            status = reviewed_batch.status.name if reviewed_batch else "NO_BATCH"
            logger.info("Risk Guardian result: %s", status)
        self.bus.push_event("risk.review", {"status": status})
