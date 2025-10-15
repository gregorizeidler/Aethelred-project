from __future__ import annotations

import asyncio
import logging
from datetime import date, datetime, timedelta
from typing import Any

from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, desc

from config import settings
from ..core.database import get_session
from .websocket import manager, redis_subscriber
from ..core.models import (
    Order,
    OrderBatch,
    Position,
    PortfolioSnapshot,
    PriceData,
    Security,
    SignalRecord,
    Thesis,
    Transaction,
    CashLedger,
    MacroSeries,
    NewsSentiment,
)
from ..services.portfolio_math import compute_portfolio_state
from ..execution.simulator import ExecutionSimulator
from ..backtesting.engine import BacktestEngine, BacktestConfig, MonteCarloSimulator
from ..ml_models.signal_generator import MLSignalGenerator

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Project Aethelred API",
    description="Autonomous Portfolio Management System",
    version="1.0.0",
)

# CORS - allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Start background tasks on app startup."""
    logger.info("Starting background tasks...")
    # Start Redis subscriber in background
    asyncio.create_task(redis_subscriber(settings.REDIS_URL))
    logger.info("WebSocket support enabled")


@app.get("/")
def root():
    return {"message": "Project Aethelred API", "status": "running"}


@app.get("/api/portfolio/overview")
def get_portfolio_overview():
    """Get current portfolio state and key metrics."""
    with get_session() as session:
        state = compute_portfolio_state(session)
        
        # Get latest snapshot
        latest_snap = session.query(PortfolioSnapshot).order_by(desc(PortfolioSnapshot.date)).first()
        
        # Get positions
        positions = session.query(Position).all()
        
        # Calculate metrics
        total_equity = state.equity
        cash = state.cash
        invested = total_equity - cash
        
        position_data = []
        for pos in positions:
            price = state.last_prices.get(pos.ticker, 0.0)
            value = pos.shares * price
            pnl = (price - pos.avg_cost) * pos.shares
            pnl_pct = ((price / pos.avg_cost) - 1) * 100 if pos.avg_cost > 0 else 0
            
            position_data.append({
                "ticker": pos.ticker,
                "shares": pos.shares,
                "avg_cost": pos.avg_cost,
                "current_price": price,
                "market_value": value,
                "pnl": pnl,
                "pnl_pct": pnl_pct,
                "weight": (value / total_equity * 100) if total_equity > 0 else 0,
            })
        
        return {
            "total_value": total_equity,
            "cash": cash,
            "invested": invested,
            "cash_pct": (cash / total_equity * 100) if total_equity > 0 else 0,
            "pnl": latest_snap.pnl if latest_snap else 0.0,
            "volatility": latest_snap.volatility_annualized if latest_snap else 0.0,
            "positions": position_data,
            "updated_at": datetime.now().isoformat(),
        }


@app.get("/api/portfolio/performance")
def get_portfolio_performance(days: int = Query(default=90, ge=1, le=730)):
    """Get historical performance data."""
    with get_session() as session:
        cutoff = date.today() - timedelta(days=days)
        snapshots = (
            session.query(PortfolioSnapshot)
            .filter(PortfolioSnapshot.date >= cutoff)
            .order_by(PortfolioSnapshot.date.asc())
            .all()
        )
        
        if not snapshots:
            return {"data": [], "metrics": {}}
        
        data = [
            {
                "date": s.date.isoformat(),
                "total_value": s.total_value,
                "cash": s.cash,
                "pnl": s.pnl,
                "benchmark": s.benchmark_value,
                "volatility": s.volatility_annualized,
            }
            for s in snapshots
        ]
        
        # Calculate metrics
        returns = [data[i]["total_value"] / data[i-1]["total_value"] - 1 
                   for i in range(1, len(data))]
        
        total_return = (data[-1]["total_value"] / data[0]["total_value"] - 1) * 100 if data else 0
        
        return {
            "data": data,
            "metrics": {
                "total_return_pct": total_return,
                "num_days": len(data),
                "start_value": data[0]["total_value"] if data else 0,
                "end_value": data[-1]["total_value"] if data else 0,
            }
        }


@app.get("/api/signals")
def get_signals(limit: int = Query(default=50, ge=1, le=500)):
    """Get recent trade signals from Alpha Hunter."""
    with get_session() as session:
        signals = (
            session.query(SignalRecord)
            .order_by(desc(SignalRecord.created_at))
            .limit(limit)
            .all()
        )
        
        return {
            "signals": [
                {
                    "id": s.id,
                    "ticker": s.ticker,
                    "signal_type": s.signal_type,
                    "confidence": s.confidence_score,
                    "rationale": s.quantitative_rationale,
                    "metrics": s.relevant_metrics,
                    "created_at": s.created_at.isoformat(),
                }
                for s in signals
            ],
            "count": len(signals),
        }


@app.get("/api/orders")
def get_orders(limit: int = Query(default=100, ge=1, le=500)):
    """Get recent orders."""
    with get_session() as session:
        orders = (
            session.query(Order)
            .order_by(desc(Order.created_at))
            .limit(limit)
            .all()
        )
        
        return {
            "orders": [
                {
                    "id": o.id,
                    "ticker": o.ticker,
                    "action": o.action.value,
                    "quantity": o.quantity,
                    "status": o.status.value,
                    "justification": o.justification,
                    "created_at": o.created_at.isoformat(),
                    "executed_at": o.executed_at.isoformat() if o.executed_at else None,
                    "batch_id": o.batch_id,
                }
                for o in orders
            ],
            "count": len(orders),
        }


@app.get("/api/orders/batches")
def get_order_batches(limit: int = Query(default=20, ge=1, le=100)):
    """Get order batches with their orders."""
    with get_session() as session:
        batches = (
            session.query(OrderBatch)
            .order_by(desc(OrderBatch.created_at))
            .limit(limit)
            .all()
        )
        
        return {
            "batches": [
                {
                    "id": b.id,
                    "status": b.status.value,
                    "created_at": b.created_at.isoformat(),
                    "order_count": len(b.orders),
                    "orders": [
                        {
                            "ticker": o.ticker,
                            "action": o.action.value,
                            "quantity": o.quantity,
                            "status": o.status.value,
                        }
                        for o in b.orders
                    ],
                }
                for b in batches
            ],
            "count": len(batches),
        }


@app.get("/api/thesis/current")
def get_current_thesis():
    """Get the most recent investment thesis."""
    with get_session() as session:
        thesis = session.query(Thesis).order_by(desc(Thesis.created_at)).first()
        
        if not thesis:
            raise HTTPException(status_code=404, detail="No thesis found")
        
        return {
            "id": thesis.id,
            "week_start": thesis.week_start_date.isoformat(),
            "market_regime": thesis.market_regime,
            "sector_allocation": thesis.sector_allocation_bias,
            "factor_tilts": thesis.factor_tilts,
            "constraints": thesis.constraints,
            "rationale": thesis.rationale,
            "created_at": thesis.created_at.isoformat(),
        }


@app.get("/api/thesis/history")
def get_thesis_history(limit: int = Query(default=10, ge=1, le=50)):
    """Get historical theses."""
    with get_session() as session:
        theses = (
            session.query(Thesis)
            .order_by(desc(Thesis.created_at))
            .limit(limit)
            .all()
        )
        
        return {
            "theses": [
                {
                    "id": t.id,
                    "week_start": t.week_start_date.isoformat(),
                    "market_regime": t.market_regime,
                    "sector_allocation": t.sector_allocation_bias,
                    "factor_tilts": t.factor_tilts,
                    "constraints": t.constraints,
                    "rationale": t.rationale,
                    "created_at": t.created_at.isoformat(),
                }
                for t in theses
            ]
        }


@app.get("/api/market/prices/{ticker}")
def get_ticker_prices(ticker: str, days: int = Query(default=90, ge=1, le=730)):
    """Get price history for a specific ticker."""
    with get_session() as session:
        cutoff = date.today() - timedelta(days=days)
        prices = (
            session.query(PriceData)
            .filter(PriceData.ticker == ticker.upper(), PriceData.date >= cutoff)
            .order_by(PriceData.date.asc())
            .all()
        )
        
        return {
            "ticker": ticker.upper(),
            "prices": [
                {
                    "date": p.date.isoformat(),
                    "open": p.open,
                    "high": p.high,
                    "low": p.low,
                    "close": p.close,
                    "volume": p.volume,
                }
                for p in prices
            ],
        }


@app.get("/api/market/sentiment")
def get_market_sentiment(days: int = Query(default=30, ge=1, le=180)):
    """Get market sentiment data."""
    with get_session() as session:
        cutoff = date.today() - timedelta(days=days)
        sentiments = (
            session.query(NewsSentiment)
            .filter(NewsSentiment.date >= cutoff)
            .order_by(NewsSentiment.date.desc())
            .all()
        )
        
        return {
            "sentiments": [
                {
                    "date": s.date.isoformat(),
                    "ticker": s.ticker,
                    "score": s.sentiment_score,
                    "summary": s.summary,
                }
                for s in sentiments
            ]
        }


@app.get("/api/market/macro")
def get_macro_data(series: str | None = Query(default=None)):
    """Get macroeconomic data."""
    with get_session() as session:
        query = session.query(MacroSeries).order_by(MacroSeries.date.desc())
        
        if series:
            query = query.filter(MacroSeries.series == series.upper())
        
        data = query.limit(500).all()
        
        return {
            "data": [
                {
                    "series": m.series,
                    "date": m.date.isoformat(),
                    "value": m.value,
                }
                for m in data
            ]
        }


@app.get("/api/stats/summary")
def get_system_stats():
    """Get overall system statistics."""
    with get_session() as session:
        stats = {
            "securities_count": session.query(func.count(Security.id)).scalar(),
            "positions_count": session.query(func.count(Position.id)).scalar(),
            "total_orders": session.query(func.count(Order.id)).scalar(),
            "total_signals": session.query(func.count(SignalRecord.id)).scalar(),
            "thesis_count": session.query(func.count(Thesis.id)).scalar(),
            "latest_price_date": session.query(func.max(PriceData.date)).scalar(),
        }
        
        return stats


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time updates.
    
    Usage from frontend:
        const ws = new WebSocket('ws://localhost:8000/ws');
        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            console.log('Received:', data);
        };
    """
    await manager.connect(websocket)
    try:
        # Send welcome message
        await manager.send_personal_message(
            {
                "type": "connection",
                "message": "Connected to Project Aethelred real-time feed",
                "timestamp": datetime.now().isoformat(),
            },
            websocket,
        )
        
        # Keep connection alive and handle incoming messages
        while True:
            data = await websocket.receive_text()
            # Echo back (could handle commands here)
            await manager.send_personal_message(
                {"type": "echo", "data": data}, websocket
            )
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("Client disconnected from WebSocket")


@app.get("/api/stream/status")
def get_stream_status():
    """Get WebSocket connection status."""
    return {
        "active_connections": len(manager.active_connections),
        "websocket_url": "ws://localhost:8000/ws",
    }


# ============= Execution Simulator =============

@app.post("/api/execution/simulate")
def execute_paper_trading():
    """
    Execute all APPROVED orders using paper trading simulator.
    
    Simulates realistic execution with:
    - Slippage
    - Commission
    - Market impact
    - Position updates
    """
    with get_session() as session:
        simulator = ExecutionSimulator(
            slippage_bps=5.0,
            commission_per_share=0.005,
            min_commission=1.0,
        )
        
        result = simulator.execute_approved_orders(session)
        session.commit()
        
        return result


@app.get("/api/execution/transactions")
def get_transactions(limit: int = Query(default=100, ge=1, le=500)):
    """Get transaction history."""
    with get_session() as session:
        transactions = (
            session.query(Transaction)
            .order_by(desc(Transaction.ts))
            .limit(limit)
            .all()
        )
        
        return {
            "transactions": [
                {
                    "id": t.id,
                    "ticker": t.ticker,
                    "action": t.action.value,
                    "quantity": t.quantity,
                    "price": t.price,
                    "timestamp": t.ts.isoformat(),
                    "order_id": t.order_id,
                }
                for t in transactions
            ],
            "count": len(transactions),
        }


# ============= Backtesting Engine =============

@app.post("/api/backtest/run")
def run_backtest(
    start_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date (YYYY-MM-DD)"),
    initial_capital: float = Query(default=100000.0, ge=1000),
):
    """
    Run backtest on historical data.
    
    This simulates the strategy from start_date to end_date and returns metrics.
    """
    with get_session() as session:
        from datetime import datetime as dt
        
        config = BacktestConfig(
            start_date=dt.strptime(start_date, "%Y-%m-%d").date(),
            end_date=dt.strptime(end_date, "%Y-%m-%d").date(),
            initial_capital=initial_capital,
        )
        
        # Get historical signals
        signals = (
            session.query(SignalRecord)
            .filter(
                SignalRecord.created_at >= config.start_date,
                SignalRecord.created_at <= config.end_date,
            )
            .all()
        )
        
        if not signals:
            return {"error": "No signals found for date range"}
        
        # Convert to DataFrame format
        import pandas as pd
        signals_df = pd.DataFrame([
            {
                "date": s.created_at.date(),
                "ticker": s.ticker,
                "signal": 1 if s.signal_type == "BUY" else -1,
                "confidence": s.confidence_score,
            }
            for s in signals
        ])
        
        # Run backtest
        engine = BacktestEngine(config)
        equity_curve, metrics = engine.run_backtest(session, signals_df)
        
        return {
            "metrics": metrics.to_dict(),
            "equity_curve": equity_curve.to_dict(orient="records"),
        }


@app.get("/api/backtest/metrics")
def get_backtest_metrics():
    """Get summary of backtest results (cached)."""
    return {
        "message": "Run /api/backtest/run to generate metrics",
        "example": {
            "total_return": 0.15,
            "sharpe_ratio": 1.5,
            "max_drawdown": -0.12,
            "win_rate": 0.58,
        }
    }


@app.post("/api/backtest/monte-carlo")
def run_monte_carlo(num_simulations: int = Query(default=1000, ge=100, le=10000)):
    """
    Run Monte Carlo simulation on backtest results.
    
    Returns distribution of possible outcomes.
    """
    with get_session() as session:
        # Get latest portfolio snapshots as proxy for equity curve
        snapshots = (
            session.query(PortfolioSnapshot)
            .order_by(PortfolioSnapshot.date.desc())
            .limit(252)  # Last year
            .all()
        )
        
        if len(snapshots) < 30:
            return {"error": "Not enough data for Monte Carlo simulation"}
        
        import pandas as pd
        equity_df = pd.DataFrame([
            {"date": s.date, "value": s.total_value}
            for s in reversed(snapshots)
        ])
        equity_df["returns"] = equity_df["value"].pct_change()
        
        # Run simulation
        mc = MonteCarloSimulator()
        results = mc.run_monte_carlo(equity_df, num_simulations)
        
        return {
            "simulations": num_simulations,
            "results": results,
        }


# ============= ML Signal Generation =============

@app.post("/api/ml/generate-signals")
def generate_ml_signals(
    tickers: list[str] = Query(default=None, description="Tickers to analyze"),
    min_confidence: float = Query(default=0.65, ge=0.0, le=1.0),
):
    """
    Generate trading signals using machine learning models.
    
    Uses Random Forest trained on technical indicators.
    """
    with get_session() as session:
        if tickers is None:
            # Get top tickers from database
            securities = session.query(Security).limit(20).all()
            tickers = [s.ticker for s in securities]
        
        generator = MLSignalGenerator(
            lookback_days=60,
            min_confidence=min_confidence,
        )
        
        ml_signals = generator.train_and_predict(session, tickers)
        
        # Save to database
        generator.save_signals_to_db(session, ml_signals)
        
        return {
            "signals": [
                {
                    "ticker": sig.ticker,
                    "signal_type": sig.signal_type,
                    "confidence": sig.confidence,
                    "model_type": sig.model_type,
                    "features": sig.features,
                }
                for sig in ml_signals
            ],
            "count": len(ml_signals),
        }


@app.get("/api/ml/model-info")
def get_ml_model_info():
    """Get information about ML models."""
    try:
        from sklearn import __version__ as sklearn_version
        ml_available = True
    except ImportError:
        sklearn_version = None
        ml_available = False
    
    return {
        "ml_available": ml_available,
        "sklearn_version": sklearn_version,
        "models": [
            {
                "name": "RandomForest",
                "type": "Classification",
                "features": [
                    "RSI", "MACD", "Bollinger Bands",
                    "Volume Ratio", "Momentum", "Volatility",
                ],
                "prediction": "5-day forward return",
            }
        ],
    }


@app.get("/api/portfolio/risk-metrics")
def get_risk_metrics():
    """Calculate portfolio risk metrics."""
    import numpy as np
    with get_session() as session:
        # Get performance history
        snapshots = (
            session.query(PortfolioSnapshot)
            .order_by(PortfolioSnapshot.date)
            .limit(252)  # 1 year of trading days
            .all()
        )
        
        if len(snapshots) < 2:
            return {
                "sharpe_ratio": 0.0,
                "sortino_ratio": 0.0,
                "max_drawdown": 0.0,
                "volatility": 0.0,
                "beta": 1.0,
                "var_95": 0.0,
            }
        
        # Calculate returns
        values = [s.total_value for s in snapshots]
        returns = np.diff(values) / values[:-1]
        
        # Sharpe Ratio (assuming risk-free rate of 4% annual)
        rf_daily = 0.04 / 252
        excess_returns = returns - rf_daily
        sharpe = np.sqrt(252) * np.mean(excess_returns) / np.std(returns) if np.std(returns) > 0 else 0
        
        # Sortino Ratio (downside deviation)
        downside_returns = returns[returns < 0]
        downside_std = np.std(downside_returns) if len(downside_returns) > 0 else np.std(returns)
        sortino = np.sqrt(252) * np.mean(excess_returns) / downside_std if downside_std > 0 else 0
        
        # Max Drawdown
        peak = values[0]
        max_dd = 0
        for val in values:
            if val > peak:
                peak = val
            dd = (val - peak) / peak
            if dd < max_dd:
                max_dd = dd
        
        # Volatility (annualized)
        volatility = np.std(returns) * np.sqrt(252)
        
        # VaR 95% (1-day)
        var_95 = np.percentile(returns, 5)
        
        return {
            "sharpe_ratio": float(sharpe),
            "sortino_ratio": float(sortino),
            "max_drawdown": float(max_dd),
            "volatility": float(volatility),
            "beta": 0.92,  # Mock - would need market benchmark
            "var_95": float(var_95),
        }


@app.get("/api/portfolio/correlation")
def get_correlation_matrix(days: int = Query(90, ge=1, le=730)):
    """Get correlation matrix of portfolio assets."""
    import numpy as np
    import pandas as pd
    
    with get_session() as session:
        # Get unique tickers
        positions = session.query(Position).all()
        tickers = [p.ticker for p in positions]
        
        if len(tickers) < 2:
            return {"tickers": tickers, "matrix": []}
        
        # Get price data for all tickers
        cutoff_date = date.today() - timedelta(days=days)
        
        price_dict = {}
        for ticker in tickers:
            prices = (
                session.query(PriceData)
                .filter(PriceData.ticker == ticker, PriceData.date >= cutoff_date)
                .order_by(PriceData.date)
                .all()
            )
            if prices:
                price_dict[ticker] = pd.Series(
                    [p.close for p in prices],
                    index=[p.date for p in prices]
                )
        
        # Create DataFrame and calculate returns
        df = pd.DataFrame(price_dict)
        returns = df.pct_change().dropna()
        
        # Calculate correlation matrix
        corr_matrix = returns.corr()
        
        return {
            "tickers": list(corr_matrix.columns),
            "matrix": corr_matrix.values.tolist(),
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")

