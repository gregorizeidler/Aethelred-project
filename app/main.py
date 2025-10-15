from __future__ import annotations

import argparse
import logging
import os
import sys

from .orchestrator import Orchestrator
from config import settings


def configure_logging() -> None:
    """Configure root logger."""
    level = logging.DEBUG if settings.DEBUG else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Project Aethelred - Autonomous Portfolio Management System"
    )
    parser.add_argument(
        "--run-once",
        action="store_true",
        help="Run a single full simulation cycle immediately (ingest -> strategist -> alpha -> pm -> risk).",        )
    parser.add_argument(
        "--migrate",
        action="store_true",
        help="Create all database tables if they do not exist.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    configure_logging()

    orchestrator = Orchestrator()

    if args.migrate:
        orchestrator.ensure_schema()

    if args.run_once:
        orchestrator.run_once()
        return

    # Start the scheduler (default long-running service mode)
    orchestrator.start()
    try:
        while True:
            # Keep process alive; APScheduler runs in background
            signal = input("Type 'quit' to stop the orchestrator: ")
            if signal.strip().lower() in {"q", "quit", "exit"}:
                break
    except KeyboardInterrupt:
        pass
    finally:
        orchestrator.shutdown()


if __name__ == "__main__":
    # Allow running as `python -m app.main`
    os.environ.setdefault("PYTHONUNBUFFERED", "1")
    main()
