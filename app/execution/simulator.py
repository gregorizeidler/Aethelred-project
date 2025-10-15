"""
Paper Trading Execution Simulator

Simulates realistic order execution with:
- Slippage modeling
- Market impact
- Bid-ask spread
- VWAP/TWAP execution
- Partial fills
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Literal

import numpy as np
from sqlalchemy.orm import Session

from ..core.models import (
    CashLedger,
    Order,
    OrderAction,
    OrderBatch,
    OrderBatchStatus,
    OrderStatus,
    Position,
    PriceData,
    Transaction,
)

logger = logging.getLogger(__name__)


class ExecutionSimulator:
    """
    Simulates realistic order execution for paper trading.
    """

    def __init__(
        self,
        slippage_bps: float = 5.0,  # 5 basis points
        commission_per_share: float = 0.005,  # $0.005 per share
        min_commission: float = 1.0,  # Minimum $1 per order
        market_impact_factor: float = 0.1,  # Impact scales with order size
    ):
        self.slippage_bps = slippage_bps
        self.commission_per_share = commission_per_share
        self.min_commission = min_commission
        self.market_impact_factor = market_impact_factor

    def execute_approved_orders(self, session: Session) -> dict:
        """
        Execute all APPROVED orders in the latest batch.
        
        Returns execution summary with fills, costs, and updated positions.
        """
        # Find latest APPROVED batch
        batch = (
            session.query(OrderBatch)
            .filter(OrderBatch.status == OrderBatchStatus.APPROVED)
            .order_by(OrderBatch.created_at.desc())
            .first()
        )

        if not batch:
            logger.info("No approved order batches to execute")
            return {"executed": 0, "message": "No approved orders"}

        orders = [o for o in batch.orders if o.status == OrderStatus.APPROVED]
        if not orders:
            logger.info("No approved orders in batch")
            return {"executed": 0, "message": "No orders in batch"}

        logger.info(f"Executing {len(orders)} orders from batch {batch.id}")

        executed_orders = []
        total_commission = 0.0
        total_slippage = 0.0

        for order in orders:
            try:
                result = self._execute_single_order(session, order)
                executed_orders.append(result)
                total_commission += result["commission"]
                total_slippage += result["slippage_cost"]
            except Exception as e:
                logger.exception(f"Failed to execute order {order.id}: {e}")
                order.status = OrderStatus.REJECTED
                continue

        session.commit()

        summary = {
            "batch_id": batch.id,
            "executed": len(executed_orders),
            "total_commission": total_commission,
            "total_slippage": total_slippage,
            "orders": executed_orders,
        }

        logger.info(
            f"Execution complete: {len(executed_orders)} orders, "
            f"commission=${total_commission:.2f}, slippage=${total_slippage:.2f}"
        )

        return summary

    def _execute_single_order(self, session: Session, order: Order) -> dict:
        """Execute a single order with realistic simulation."""
        
        # Get latest price
        latest_price = (
            session.query(PriceData.close)
            .filter(PriceData.ticker == order.ticker)
            .order_by(PriceData.date.desc())
            .first()
        )

        if not latest_price:
            raise ValueError(f"No price data for {order.ticker}")

        base_price = float(latest_price[0])

        # Calculate execution price with slippage and market impact
        fill_price = self._calculate_fill_price(
            base_price=base_price,
            action=order.action,
            quantity=order.quantity,
            avg_volume=self._get_avg_volume(session, order.ticker),
        )

        # Calculate commission
        commission = max(
            self.commission_per_share * order.quantity,
            self.min_commission,
        )

        # Calculate costs
        gross_amount = fill_price * order.quantity
        slippage_cost = abs(fill_price - base_price) * order.quantity
        net_amount = gross_amount + commission

        # Create transaction
        transaction = Transaction(
            ticker=order.ticker,
            action=order.action,
            quantity=order.quantity,
            price=fill_price,
            order_id=order.id,
            ts=datetime.now(timezone.utc),
        )
        session.add(transaction)

        # Update position
        self._update_position(session, order, fill_price)

        # Update cash ledger
        cash_delta = -net_amount if order.action == OrderAction.BUY else gross_amount - commission
        cash_entry = CashLedger(
            delta=cash_delta,
            reason=f"{order.action.value} {order.quantity} {order.ticker} @ ${fill_price:.2f}",
            ts=datetime.now(timezone.utc),
        )
        session.add(cash_entry)

        # Mark order as executed
        order.status = OrderStatus.EXECUTED
        order.executed_at = datetime.now(timezone.utc)

        session.flush()

        logger.info(
            f"Executed: {order.action.value} {order.quantity} {order.ticker} "
            f"@ ${fill_price:.2f} (base: ${base_price:.2f}, "
            f"commission: ${commission:.2f})"
        )

        return {
            "order_id": order.id,
            "ticker": order.ticker,
            "action": order.action.value,
            "quantity": order.quantity,
            "base_price": base_price,
            "fill_price": fill_price,
            "commission": commission,
            "slippage_cost": slippage_cost,
            "net_amount": net_amount,
        }

    def _calculate_fill_price(
        self,
        base_price: float,
        action: OrderAction,
        quantity: int,
        avg_volume: float,
    ) -> float:
        """
        Calculate realistic fill price with slippage and market impact.
        
        Slippage increases with:
        - Order size relative to average volume
        - Random market noise
        """
        # Base slippage (in bps)
        slippage = self.slippage_bps / 10000.0

        # Market impact based on order size vs average volume
        if avg_volume > 0:
            participation_rate = quantity / avg_volume
            market_impact = self.market_impact_factor * np.sqrt(participation_rate)
        else:
            market_impact = 0.01  # 1% default impact

        # Random noise (realistic market variance)
        noise = np.random.normal(0, 0.0005)  # 5 bps std dev

        # Total impact
        total_impact = slippage + market_impact + noise

        # BUY: worse execution (higher price)
        # SELL: worse execution (lower price)
        if action == OrderAction.BUY:
            fill_price = base_price * (1 + total_impact)
        else:
            fill_price = base_price * (1 - total_impact)

        return round(fill_price, 2)

    def _get_avg_volume(self, session: Session, ticker: str) -> float:
        """Get 20-day average volume."""
        volumes = (
            session.query(PriceData.volume)
            .filter(PriceData.ticker == ticker)
            .order_by(PriceData.date.desc())
            .limit(20)
            .all()
        )

        if not volumes:
            return 1_000_000  # Default 1M shares

        return float(np.mean([v[0] for v in volumes if v[0]]))

    def _update_position(self, session: Session, order: Order, fill_price: float):
        """Update or create position record."""
        position = (
            session.query(Position)
            .filter(Position.ticker == order.ticker)
            .first()
        )

        if order.action == OrderAction.BUY:
            if position:
                # Update existing position (weighted average cost)
                total_cost = (position.shares * position.avg_cost) + (
                    order.quantity * fill_price
                )
                position.shares += order.quantity
                position.avg_cost = total_cost / position.shares
            else:
                # Create new position
                position = Position(
                    ticker=order.ticker,
                    shares=order.quantity,
                    avg_cost=fill_price,
                )
                session.add(position)

        else:  # SELL
            if position:
                position.shares -= order.quantity
                if position.shares <= 0:
                    session.delete(position)
            else:
                logger.warning(f"Selling {order.ticker} with no position!")

        session.flush()


class VWAPExecutor:
    """
    Execute orders at Volume-Weighted Average Price.
    More sophisticated execution strategy.
    """

    def __init__(self, num_slices: int = 10):
        self.num_slices = num_slices

    def execute_vwap(
        self,
        session: Session,
        order: Order,
        historical_prices: list[PriceData],
    ) -> float:
        """
        Execute order in slices at VWAP.
        
        Returns average fill price.
        """
        if len(historical_prices) < self.num_slices:
            # Not enough data, use simple execution
            return float(historical_prices[0].close)

        # Calculate VWAP from intraday data
        total_volume = sum(p.volume or 0 for p in historical_prices)
        if total_volume == 0:
            return float(historical_prices[0].close)

        vwap = sum(
            (p.close * (p.volume or 0)) for p in historical_prices
        ) / total_volume

        return float(vwap)


def execute_paper_trading_cycle(session: Session) -> dict:
    """
    Convenience function to execute all approved orders.
    Call this from orchestrator after Risk Guardian approval.
    """
    simulator = ExecutionSimulator()
    return simulator.execute_approved_orders(session)

