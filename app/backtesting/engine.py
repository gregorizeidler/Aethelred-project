"""
Backtesting Engine

Validates trading strategies on historical data with:
- Walk-forward analysis
- Risk metrics (Sharpe, Sortino, Max DD)
- Monte Carlo simulation
- Benchmark comparison
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

import numpy as np
import pandas as pd
from sqlalchemy.orm import Session

from ..core.models import PriceData

logger = logging.getLogger(__name__)


@dataclass
class BacktestConfig:
    """Backtesting configuration."""
    start_date: date
    end_date: date
    initial_capital: float = 100_000.0
    commission_per_trade: float = 5.0
    slippage_bps: float = 5.0
    benchmark_ticker: str = "SPY"
    risk_free_rate: float = 0.04  # 4% annual


@dataclass
class BacktestMetrics:
    """Backtesting performance metrics."""
    total_return: float
    annualized_return: float
    volatility: float
    sharpe_ratio: float
    sortino_ratio: float
    max_drawdown: float
    calmar_ratio: float
    win_rate: float
    profit_factor: float
    num_trades: int
    avg_trade_return: float
    best_trade: float
    worst_trade: float
    benchmark_return: float
    alpha: float
    beta: float
    
    def to_dict(self) -> dict[str, Any]:
        return {
            "total_return": self.total_return,
            "annualized_return": self.annualized_return,
            "volatility": self.volatility,
            "sharpe_ratio": self.sharpe_ratio,
            "sortino_ratio": self.sortino_ratio,
            "max_drawdown": self.max_drawdown,
            "calmar_ratio": self.calmar_ratio,
            "win_rate": self.win_rate,
            "profit_factor": self.profit_factor,
            "num_trades": self.num_trades,
            "avg_trade_return": self.avg_trade_return,
            "best_trade": self.best_trade,
            "worst_trade": self.worst_trade,
            "benchmark_return": self.benchmark_return,
            "alpha": self.alpha,
            "beta": self.beta,
        }


class BacktestEngine:
    """
    Backtests trading strategies on historical data.
    """

    def __init__(self, config: BacktestConfig):
        self.config = config

    def run_backtest(
        self,
        session: Session,
        signals_df: pd.DataFrame,
    ) -> tuple[pd.DataFrame, BacktestMetrics]:
        """
        Run backtest on signal DataFrame.
        
        Args:
            session: Database session
            signals_df: DataFrame with columns [date, ticker, signal, confidence]
                        signal: 1 (buy), -1 (sell), 0 (hold)
        
        Returns:
            (equity_curve, metrics)
        """
        logger.info(
            f"Starting backtest from {self.config.start_date} to {self.config.end_date}"
        )

        # Load price data
        prices = self._load_prices(session, signals_df["ticker"].unique())
        
        # Initialize portfolio
        portfolio = {
            "cash": self.config.initial_capital,
            "positions": {},  # ticker -> shares
            "trades": [],
            "equity_curve": [],
        }

        # Simulate day by day
        current_date = self.config.start_date
        while current_date <= self.config.end_date:
            # Get signals for today
            today_signals = signals_df[signals_df["date"] == current_date]
            
            # Execute signals
            for _, signal in today_signals.iterrows():
                self._execute_signal(
                    portfolio=portfolio,
                    signal=signal,
                    prices=prices,
                    date=current_date,
                )
            
            # Calculate portfolio value
            portfolio_value = self._calculate_portfolio_value(
                portfolio, prices, current_date
            )
            portfolio["equity_curve"].append({
                "date": current_date,
                "value": portfolio_value,
            })
            
            current_date += timedelta(days=1)

        # Convert to DataFrame
        equity_df = pd.DataFrame(portfolio["equity_curve"])
        
        # Calculate metrics
        metrics = self._calculate_metrics(
            session=session,
            equity_curve=equity_df,
            trades=portfolio["trades"],
        )

        logger.info(f"Backtest complete: Return={metrics.total_return:.2%}, Sharpe={metrics.sharpe_ratio:.2f}")

        return equity_df, metrics

    def _load_prices(self, session: Session, tickers: list[str]) -> pd.DataFrame:
        """Load historical prices for tickers."""
        prices = (
            session.query(PriceData)
            .filter(
                PriceData.ticker.in_(tickers),
                PriceData.date >= self.config.start_date,
                PriceData.date <= self.config.end_date,
            )
            .order_by(PriceData.date)
            .all()
        )

        df = pd.DataFrame([
            {
                "date": p.date,
                "ticker": p.ticker,
                "close": float(p.close),
                "volume": float(p.volume or 0),
            }
            for p in prices
        ])

        return df

    def _execute_signal(
        self,
        portfolio: dict,
        signal: pd.Series,
        prices: pd.DataFrame,
        date: date,
    ):
        """Execute a trading signal."""
        ticker = signal["ticker"]
        action = signal["signal"]  # 1=buy, -1=sell
        
        # Get price
        price_row = prices[
            (prices["ticker"] == ticker) & (prices["date"] == date)
        ]
        
        if price_row.empty:
            return
        
        price = float(price_row.iloc[0]["close"])
        
        # Apply slippage
        slippage = self.config.slippage_bps / 10000.0
        if action > 0:  # Buy
            price *= (1 + slippage)
        else:  # Sell
            price *= (1 - slippage)

        # Calculate position size (simple equal weight)
        if action > 0:  # Buy
            # Use 10% of cash
            cash_to_use = portfolio["cash"] * 0.10
            shares = int(cash_to_use / price)
            
            if shares > 0:
                cost = shares * price + self.config.commission_per_trade
                
                if cost <= portfolio["cash"]:
                    portfolio["cash"] -= cost
                    portfolio["positions"][ticker] = portfolio["positions"].get(ticker, 0) + shares
                    
                    portfolio["trades"].append({
                        "date": date,
                        "ticker": ticker,
                        "action": "BUY",
                        "shares": shares,
                        "price": price,
                        "cost": cost,
                    })

        elif action < 0:  # Sell
            if ticker in portfolio["positions"] and portfolio["positions"][ticker] > 0:
                shares = portfolio["positions"][ticker]
                proceeds = shares * price - self.config.commission_per_trade
                
                portfolio["cash"] += proceeds
                portfolio["positions"][ticker] = 0
                
                portfolio["trades"].append({
                    "date": date,
                    "ticker": ticker,
                    "action": "SELL",
                    "shares": shares,
                    "price": price,
                    "proceeds": proceeds,
                })

    def _calculate_portfolio_value(
        self,
        portfolio: dict,
        prices: pd.DataFrame,
        date: date,
    ) -> float:
        """Calculate total portfolio value."""
        cash = portfolio["cash"]
        
        positions_value = 0.0
        for ticker, shares in portfolio["positions"].items():
            if shares > 0:
                price_row = prices[
                    (prices["ticker"] == ticker) & (prices["date"] == date)
                ]
                if not price_row.empty:
                    price = float(price_row.iloc[0]["close"])
                    positions_value += shares * price

        return cash + positions_value

    def _calculate_metrics(
        self,
        session: Session,
        equity_curve: pd.DataFrame,
        trades: list[dict],
    ) -> BacktestMetrics:
        """Calculate performance metrics."""
        
        # Returns
        equity_curve["returns"] = equity_curve["value"].pct_change()
        total_return = (equity_curve["value"].iloc[-1] / self.config.initial_capital) - 1
        
        # Annualized return
        days = len(equity_curve)
        years = days / 252.0
        annualized_return = (1 + total_return) ** (1 / years) - 1 if years > 0 else 0
        
        # Volatility
        volatility = equity_curve["returns"].std() * np.sqrt(252)
        
        # Sharpe ratio
        excess_return = annualized_return - self.config.risk_free_rate
        sharpe_ratio = excess_return / volatility if volatility > 0 else 0
        
        # Sortino ratio (downside deviation)
        downside_returns = equity_curve["returns"][equity_curve["returns"] < 0]
        downside_std = downside_returns.std() * np.sqrt(252)
        sortino_ratio = excess_return / downside_std if downside_std > 0 else 0
        
        # Max drawdown
        cumulative = (1 + equity_curve["returns"]).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min()
        
        # Calmar ratio
        calmar_ratio = annualized_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        # Trade statistics
        num_trades = len(trades)
        if num_trades > 0:
            # Calculate P&L per trade (simplified)
            trade_returns = []
            for i in range(0, len(trades), 2):  # Pair buy/sell
                if i + 1 < len(trades):
                    buy = trades[i]
                    sell = trades[i + 1]
                    if buy["action"] == "BUY" and sell["action"] == "SELL":
                        pnl = (sell["proceeds"] - buy["cost"]) / buy["cost"]
                        trade_returns.append(pnl)
            
            if trade_returns:
                win_rate = sum(1 for r in trade_returns if r > 0) / len(trade_returns)
                avg_trade_return = np.mean(trade_returns)
                best_trade = max(trade_returns)
                worst_trade = min(trade_returns)
                
                wins = [r for r in trade_returns if r > 0]
                losses = [abs(r) for r in trade_returns if r < 0]
                profit_factor = sum(wins) / sum(losses) if losses else float('inf')
            else:
                win_rate = 0
                avg_trade_return = 0
                best_trade = 0
                worst_trade = 0
                profit_factor = 0
        else:
            win_rate = 0
            avg_trade_return = 0
            best_trade = 0
            worst_trade = 0
            profit_factor = 0

        # Benchmark comparison
        benchmark_return = self._get_benchmark_return(session)
        
        # Alpha & Beta (simplified)
        alpha = annualized_return - benchmark_return
        beta = 1.0  # Simplified, would need covariance calculation

        return BacktestMetrics(
            total_return=total_return,
            annualized_return=annualized_return,
            volatility=volatility,
            sharpe_ratio=sharpe_ratio,
            sortino_ratio=sortino_ratio,
            max_drawdown=max_drawdown,
            calmar_ratio=calmar_ratio,
            win_rate=win_rate,
            profit_factor=profit_factor,
            num_trades=num_trades,
            avg_trade_return=avg_trade_return,
            best_trade=best_trade,
            worst_trade=worst_trade,
            benchmark_return=benchmark_return,
            alpha=alpha,
            beta=beta,
        )

    def _get_benchmark_return(self, session: Session) -> float:
        """Get benchmark return for period."""
        prices = (
            session.query(PriceData.close)
            .filter(
                PriceData.ticker == self.config.benchmark_ticker,
                PriceData.date >= self.config.start_date,
                PriceData.date <= self.config.end_date,
            )
            .order_by(PriceData.date)
            .all()
        )

        if len(prices) < 2:
            return 0.0

        start_price = float(prices[0][0])
        end_price = float(prices[-1][0])
        
        return (end_price / start_price) - 1


class MonteCarloSimulator:
    """
    Monte Carlo simulation for strategy robustness testing.
    """

    def run_monte_carlo(
        self,
        equity_curve: pd.DataFrame,
        num_simulations: int = 1000,
    ) -> dict:
        """
        Run Monte Carlo simulations by randomizing trade order.
        
        Returns distribution of possible outcomes.
        """
        returns = equity_curve["returns"].dropna()
        
        simulated_returns = []
        for _ in range(num_simulations):
            # Shuffle returns (bootstrap)
            shuffled = np.random.choice(returns, size=len(returns), replace=True)
            total_return = (1 + shuffled).prod() - 1
            simulated_returns.append(total_return)

        return {
            "mean": np.mean(simulated_returns),
            "std": np.std(simulated_returns),
            "percentile_5": np.percentile(simulated_returns, 5),
            "percentile_95": np.percentile(simulated_returns, 95),
            "worst_case": np.min(simulated_returns),
            "best_case": np.max(simulated_returns),
        }

