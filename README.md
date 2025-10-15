<div align="center">

# 🏛️ Project Aethelred

### Autonomous Multi-Agent Portfolio Management System

*AI-powered quantitative trading with real-time monitoring & advanced analytics*

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.5-blue.svg)](https://www.typescriptlang.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

[Features](#-features) • [Architecture](#-architecture) • [Quick Start](#-quick-start) • [🎬 Demo Video](#-demo-video) • [Dashboard](#-dashboard) • [API](#-api-endpoints) • [Documentation](#-documentation)

</div>

---

## 📑 Table of Contents

- [🎯 Overview](#-overview)
- [🚀 Features](#-features)
  - [🤖 Multi-Agent System](#-multi-agent-system)
  - [📊 Data Pipeline](#-data-pipeline)
  - [🎨 Advanced Dashboard](#-advanced-dashboard)
  - [🎯 Execution & Risk Management](#-execution--risk-management)
  - [🔬 Backtesting & Analysis](#-backtesting--analysis)
- [🏗️ Architecture](#️-architecture)
  - [System Overview](#system-overview)
  - [Agent Workflow](#agent-workflow)
  - [Data Flow](#data-flow)
- [⚡ Quick Start](#-quick-start)
  - [Option 1: Docker Compose](#option-1-docker-compose-recommended)
  - [Option 2: Local Python](#option-2-local-python)
  - [Option 3: Start Script](#option-3-start-script)
- [📊 Dashboard](#-dashboard)
- [🎬 Demo Video](#-demo-video)
- [📸 Screenshots](#-screenshots)
- [💡 Real-World Examples](#-real-world-examples)
- [🔌 API Endpoints](#-api-endpoints)
  - [Portfolio Endpoints](#portfolio-endpoints)
  - [Trading Endpoints](#trading-endpoints)
  - [Strategy Endpoints](#strategy-endpoints)
  - [Market Data Endpoints](#market-data-endpoints)
  - [Execution & Simulation](#execution--simulation)
  - [Backtesting Endpoints](#backtesting-endpoints)
  - [ML & Signals](#ml--signals)
  - [WebSocket](#websocket)
- [⚙️ Configuration](#️-configuration)
- [🧪 Testing](#-testing)
- [🚀 Deployment](#-deployment)
- [📚 Documentation](#-documentation)
- [🤝 Contributing](#-contributing)
- [🛠️ Development](#️-development)
- [📧 Contact](#-contact)

---

## 🎯 Overview

**Project Aethelred** is a sophisticated autonomous portfolio management system that simulates a **quantitative hedge fund** using multiple AI agents. The system analyzes market data, generates trading signals, constructs portfolios, manages risk, backtests strategies, and provides comprehensive analytics—all automatically.

**Goal:** Beat the S&P 500 on a risk-adjusted basis through disciplined, evidence-based, and self-correcting processes.

### 🌟 Key Highlights

- 🤖 **4 Specialized AI Agents** working in concert
- 📊 **Real-time WebSocket Dashboard** with live updates
- 📈 **Automated Trading Pipeline** from data → signals → orders → risk checks
- 🛡️ **Deterministic Risk Guardian** enforcing hard constraints
- 🎯 **Execution Simulator** with realistic slippage and commissions
- 🔬 **Backtesting Engine** with Monte Carlo simulation
- 🤖 **ML-Based Signal Generation** with sklearn models
- 📊 **Advanced Analytics** (Risk Metrics, Correlation, Drawdown)
- ⚡ **Sub-100ms latency** for real-time events
- 🎨 **Modern Web Dashboard** built with Next.js + TypeScript
- 🌓 **Dark/Light Mode** with persistent preferences

---

## 🚀 Features

### 🤖 Multi-Agent System

| Agent | Schedule | Function | Output |
|-------|----------|----------|--------|
| **🧠 Strategist** | Weekly (Sun 16:00) | Analyzes macro environment, creates investment thesis with constraints | Market regime + sector bias + risk limits |
| **🎯 Alpha Hunter** | Daily (M-F 08:00) | Scans technical/fundamental signals, ranks BUY/SELL opportunities | Ranked signals with confidence scores |
| **💼 Portfolio Manager** | Daily (M-F 16:30) | Constructs optimal portfolio using volatility-parity allocation | Order batches with position sizing |
| **🛡️ Risk Guardian** | Daily (M-F 09:20) | Validates orders against cash, concentration, and volatility limits | APPROVED or VETOED decision |

### 📊 Data Pipeline

- **Market Data**: OHLCV prices via `yfinance` (20+ tickers, 2 years history)
- **Macro Data**: Fed rates, yield curve, CPI, unemployment via FRED API
- **Sentiment**: News headlines analysis via NewsAPI
- **Fundamentals**: P/E, P/B, D/E ratios (SEC EDGAR integration ready)
- **Technical Indicators**: RSI, MACD, Bollinger Bands, Volume, Momentum

### 🎨 Advanced Dashboard

#### Core Components
- **Portfolio Overview** - Total value, cash, invested, P&L tracking
- **Performance Chart** - 7 timeframes (1D, 5D, 1M, 3M, 6M, 1Y, ALL)
- **Positions Table** - Live P&L with color coding
- **Signals Panel** - BUY/SELL opportunities with confidence
- **Thesis Card** - Current market regime and constraints
- **Agent Activity** - Timeline of agent decisions

#### Advanced Analytics (NEW)
- **📊 Risk Metrics Dashboard** - Sharpe, Sortino, Max Drawdown, Volatility, Beta, VaR
- **📉 Drawdown Chart** - Peak-to-trough decline visualization
- **🔥 Correlation Heatmap** - Interactive asset correlation matrix
- **🗂️ Allocation Treemap** - Size by value, color by performance
- **📈 Candlestick Chart** - OHLC + RSI + Volume with multiple tickers
- **🔬 Backtest Interface** - Run historical strategy simulations
- **📡 Live Feed** - Real-time trades, prices, orders, market depth
- **🤖 ML Signals Panel** - Machine learning-based predictions

#### User Experience
- **🌓 Dark/Light Mode** - Toggle with persistent localStorage
- **⚡ Real-time updates** via WebSocket (< 100ms latency)
- **📱 Responsive design** (mobile/tablet/desktop)
- **✨ Glass morphism** UI with smooth Framer Motion animations
- **🔄 Auto-refresh** with smart polling fallback

### 🎯 Execution & Risk Management

#### Execution Simulator (Paper Trading)
- **Realistic slippage** based on volatility
- **Market impact** for large orders
- **Bid-ask spread** modeling
- **VWAP/TWAP** execution algorithms
- **Partial fills** simulation
- **Commission** and fee tracking
- **Position updates** and cash ledger

#### Risk Management
- **Pre-trade validation** (cash, concentration, volatility)
- **Position limits** (max 15% per ticker)
- **Cash reserve** requirements (min 5%)
- **Volatility constraints** (max 20% annualized)
- **Real-time monitoring** with veto power

### 🔬 Backtesting & Analysis

#### Backtesting Engine
- **Walk-forward analysis** on historical data
- **Risk metrics** (Sharpe, Sortino, Max Drawdown, Calmar)
- **Monte Carlo simulation** (1000+ paths)
- **Benchmark comparison** (SPY)
- **Alpha/Beta calculation**
- **Trade statistics** (win rate, avg win/loss)
- **Drawdown analysis** with recovery periods

#### ML-Based Signals
- **Random Forest** classifier
- **Gradient Boosting** ensemble
- **Technical features** (RSI, MACD, BB, Volume, Momentum)
- **Configurable prediction horizons** (1-10 days)
- **Confidence scoring** (0-1 scale)
- **Rule-based fallback** when ML unavailable

### 🔧 Technical Stack

- **Backend**: FastAPI + SQLAlchemy 2.0 + Redis + APScheduler
- **Frontend**: Next.js 14 + React 18 + TypeScript 5.5 + Tailwind CSS
- **UI Libraries**: Framer Motion + Recharts + Lucide Icons
- **Database**: PostgreSQL (production) / SQLite (development)
- **Orchestration**: APScheduler + Redis Pub/Sub
- **AI/ML**: OpenAI GPT + scikit-learn (with deterministic fallbacks)
- **Data Sources**: yfinance + FRED API + NewsAPI

---

## 🏗️ Architecture

### System Overview

```mermaid
graph TB
    subgraph "Frontend Layer"
        A[Next.js Dashboard<br/>17 Components<br/>TypeScript + Tailwind]
    end
    
    subgraph "API Layer"
        B[FastAPI REST API<br/>21+ Endpoints]
        C[WebSocket Server<br/>Real-time Events]
    end
    
    subgraph "Orchestration Layer"
        D[APScheduler<br/>Cron Jobs]
        E[Redis Pub/Sub<br/>Message Bus]
    end
    
    subgraph "Agent Layer"
        F[🧠 Strategist<br/>Weekly Thesis]
        G[🎯 Alpha Hunter<br/>Trade Signals]
        H[💼 Portfolio Manager<br/>Order Construction]
        I[🛡️ Risk Guardian<br/>Risk Validation]
    end
    
    subgraph "Services Layer"
        J[Data Ingestion<br/>yfinance + FRED + News]
        K[Portfolio Math<br/>Indicators + Vol-Parity]
        L[Execution Simulator<br/>Paper Trading]
        M[Backtest Engine<br/>Historical Analysis]
        N[ML Signal Generator<br/>sklearn Models]
    end
    
    subgraph "Data Layer"
        O[(PostgreSQL/SQLite<br/>Positions, Orders,<br/>Prices, Signals,<br/>Transactions)]
    end
    
    A <-->|HTTP/WebSocket| B
    B <--> C
    B --> O
    C <--> E
    D --> F & G & H & I
    F & G & H & I --> E
    F & G & H & I --> O
    J --> O
    K --> O
    L --> O
    M --> O
    N --> O
    E -.->|Events| C
    
    style A fill:#667eea,stroke:#764ba2,stroke-width:3px,color:#fff
    style B fill:#f093fb,stroke:#f5576c,stroke-width:2px,color:#fff
    style C fill:#4facfe,stroke:#00f2fe,stroke-width:2px,color:#fff
    style F fill:#a8edea,stroke:#fed6e3,stroke-width:2px
    style G fill:#ffecd2,stroke:#fcb69f,stroke-width:2px
    style H fill:#ff9a9e,stroke:#fecfef,stroke-width:2px
    style I fill:#fbc2eb,stroke:#a6c1ee,stroke-width:2px
    style L fill:#fdcbf1,stroke:#e6dee9,stroke-width:2px
    style M fill:#a1c4fd,stroke:#c2e9fb,stroke-width:2px
    style N fill:#ffecd2,stroke:#fcb69f,stroke-width:2px
    style O fill:#2d3748,stroke:#4a5568,stroke-width:2px,color:#fff
```

### Complete Agent Workflow

```mermaid
sequenceDiagram
    autonumber
    participant DI as 📥 Data Ingestion
    participant S as 🧠 Strategist
    participant AH as 🎯 Alpha Hunter
    participant ML as 🤖 ML Generator
    participant PM as 💼 Portfolio Manager
    participant RG as 🛡️ Risk Guardian
    participant EX as 🎯 Execution Simulator
    participant BT as 🔬 Backtest Engine
    participant DB as 💾 Database
    participant WS as ⚡ WebSocket
    participant UI as 🖥️ Dashboard
    
    Note over DI,DB: Daily Data Pipeline
    
    DI->>DB: Store prices (20 tickers × 2 years)
    DI->>DB: Store macro indicators
    DI->>DB: Store news sentiment
    DI->>WS: Publish 'data.ready'
    WS->>UI: Push update (< 100ms)
    
    Note over S,DB: Weekly Strategy Cycle (Sunday 16:00)
    
    S->>DB: Read macro + sentiment + prices
    S->>S: Analyze market regime<br/>(Volatile/Stable/Crisis)
    S->>S: Generate sector biases<br/>(Tech/Energy/Finance)
    S->>S: Set risk constraints<br/>(Max pos, min cash, max vol)
    S->>DB: Save thesis + constraints
    S->>WS: Publish 'thesis.weekly'
    WS->>UI: Update Thesis Card
    
    Note over AH,ML: Daily Signal Generation (M-F 08:00)
    
    AH->>DB: Read latest prices
    AH->>DB: Read current thesis
    AH->>AH: Calculate indicators<br/>(RSI, MACD, BB, Volume)
    
    alt ML Enabled
        AH->>ML: Request ML predictions
        ML->>ML: Extract features
        ML->>ML: Run RandomForest model
        ML->>AH: Return predictions + confidence
    else ML Disabled
        AH->>AH: Use rule-based signals<br/>(RSI thresholds, momentum)
    end
    
    AH->>AH: Rank signals by confidence
    AH->>AH: Apply thesis filters
    AH->>DB: Save top 20 signals
    AH->>WS: Publish 'alpha.signals'
    WS->>UI: Display in Signals Panel
    
    Note over PM,DB: Daily Portfolio Construction (M-F 16:30)
    
    PM->>DB: Read approved signals
    PM->>DB: Read current positions
    PM->>DB: Read thesis constraints
    PM->>PM: Calculate volatility-parity weights
    PM->>PM: Size positions (vol-parity)
    PM->>PM: Generate BUY/SELL orders
    PM->>DB: Create order batch
    PM->>WS: Publish 'pm.orders'
    WS->>UI: Show pending orders
    
    Note over RG,DB: Pre-Execution Risk Check (M-F 09:20)
    
    RG->>DB: Read pending order batch
    RG->>DB: Read current positions
    RG->>RG: Check cash availability
    RG->>RG: Check concentration limits<br/>(max 15% per ticker)
    RG->>RG: Check volatility constraints<br/>(max 20% annualized)
    
    alt All Checks Pass
        RG->>DB: Mark batch APPROVED ✅
        RG->>WS: Publish 'risk.approved'
        RG->>EX: Send for execution
        
        EX->>EX: Calculate slippage
        EX->>EX: Apply market impact
        EX->>EX: Simulate partial fills
        EX->>DB: Create transactions
        EX->>DB: Update positions
        EX->>DB: Update cash ledger
        EX->>WS: Publish 'execution.complete'
        WS->>UI: Update positions table
        
    else Constraint Violated
        RG->>DB: Mark batch VETOED ❌
        RG->>WS: Publish 'risk.vetoed' + reason
        WS->>UI: Show veto alert
    end
    
    Note over BT,UI: On-Demand Backtesting
    
    UI->>BT: Request backtest<br/>(start_date, end_date, capital)
    BT->>DB: Load historical prices
    BT->>DB: Load historical signals
    BT->>BT: Simulate trades
    BT->>BT: Calculate metrics<br/>(Sharpe, Sortino, MaxDD)
    BT->>BT: Run Monte Carlo (1000 paths)
    BT->>UI: Return results + charts
```

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Data Sources"
        A1[yfinance<br/>Stock Prices]
        A2[FRED<br/>Macro Data]
        A3[NewsAPI<br/>Sentiment]
        A4[SEC EDGAR<br/>Fundamentals]
    end
    
    subgraph "Ingestion Layer"
        B[Data Ingestion Service<br/>ETL Pipeline]
    end
    
    subgraph "Storage Layer"
        C1[(Price Data<br/>10k+ records)]
        C2[(Macro Series<br/>Fed rates, CPI)]
        C3[(News Sentiment<br/>Daily scores)]
        C4[(Fundamentals<br/>P/E, P/B, D/E)]
    end
    
    subgraph "Processing Layer"
        D1[Technical Indicators<br/>RSI, MACD, BB]
        D2[ML Feature Engine<br/>60+ features]
        D3[Portfolio Math<br/>Vol-parity, covariance]
        D4[Risk Calculator<br/>Sharpe, Sortino, VaR]
    end
    
    subgraph "Agent Layer"
        E1[🧠 Strategist]
        E2[🎯 Alpha Hunter]
        E3[💼 Portfolio Manager]
        E4[🛡️ Risk Guardian]
    end
    
    subgraph "Output Layer"
        F1[Orders & Trades]
        F2[Portfolio Snapshots]
        F3[Performance Metrics]
        F4[Risk Reports]
    end
    
    A1 & A2 & A3 & A4 --> B
    B --> C1 & C2 & C3 & C4
    C1 & C2 & C3 & C4 --> D1 & D2 & D3 & D4
    D1 & D2 & D3 & D4 --> E1 & E2 & E3 & E4
    E1 & E2 & E3 & E4 --> F1 & F2 & F3 & F4
    
    style B fill:#10b981,stroke:#059669,stroke-width:2px,color:#fff
    style D1 fill:#f59e0b,stroke:#d97706,stroke-width:2px,color:#fff
    style D2 fill:#8b5cf6,stroke:#7c3aed,stroke-width:2px,color:#fff
    style E2 fill:#3b82f6,stroke:#2563eb,stroke-width:2px,color:#fff
```

### Dashboard Component Architecture

```mermaid
graph TB
    subgraph "Dashboard Page"
        A[Main Dashboard<br/>page.tsx]
    end
    
    subgraph "Navigation"
        B[Sidebar<br/>10 Tabs]
        C[Theme Toggle<br/>Dark/Light Mode]
        D[Real-time Indicator<br/>WebSocket Status]
    end
    
    subgraph "Core Components"
        E1[Portfolio Overview<br/>Total, Cash, P&L]
        E2[Performance Chart<br/>7 Timeframes]
        E3[Positions Table<br/>Live P&L Tracking]
        E4[Signals Panel<br/>BUY/SELL Cards]
        E5[Thesis Card<br/>Market Regime]
        E6[Agent Activity<br/>Decision Timeline]
    end
    
    subgraph "Advanced Analytics"
        F1[Risk Metrics<br/>Sharpe, Sortino, VaR]
        F2[Drawdown Chart<br/>Peak-to-Trough]
        F3[Correlation Heatmap<br/>Asset Matrix]
        F4[Allocation Treemap<br/>Size by Value]
        F5[Candlestick Chart<br/>OHLC + Indicators]
        F6[Backtest Panel<br/>Strategy Simulation]
        F7[Live Feed<br/>Real-time Events]
        F8[ML Signals Panel<br/>ML Predictions]
    end
    
    subgraph "Services"
        G1[API Client<br/>axios]
        G2[WebSocket Manager<br/>Real-time Updates]
        G3[Theme Context<br/>Dark/Light State]
    end
    
    A --> B & C & D
    A --> E1 & E2 & E3 & E4 & E5 & E6
    A --> F1 & F2 & F3 & F4 & F5 & F6 & F7 & F8
    E1 & E2 & E3 & E4 & E5 & E6 --> G1 & G2
    F1 & F2 & F3 & F4 & F5 & F6 & F7 & F8 --> G1 & G2
    C --> G3
    
    style A fill:#667eea,stroke:#764ba2,stroke-width:3px,color:#fff
    style B fill:#4facfe,stroke:#00f2fe,stroke-width:2px,color:#fff
    style F1 fill:#f093fb,stroke:#f5576c,stroke-width:2px,color:#fff
    style F6 fill:#a8edea,stroke:#fed6e3,stroke-width:2px
    style G2 fill:#ffecd2,stroke:#fcb69f,stroke-width:2px
```

### Execution Pipeline

```mermaid
graph LR
    subgraph "Signal Generation"
        A[Alpha Hunter<br/>20 Signals]
    end
    
    subgraph "Order Construction"
        B[Portfolio Manager<br/>Vol-Parity Sizing]
        C[Order Batch<br/>BUY/SELL Orders]
    end
    
    subgraph "Risk Validation"
        D{Risk Guardian<br/>Check Constraints}
    end
    
    subgraph "Execution"
        E[Execution Simulator]
        F[Calculate Slippage<br/>0.1-0.5%]
        G[Apply Market Impact<br/>sqrt size/ADV]
        H[Simulate Fills<br/>VWAP/TWAP]
    end
    
    subgraph "Settlement"
        I[Update Positions]
        J[Update Cash Ledger]
        K[Create Transactions]
        L[Calculate P&L]
    end
    
    subgraph "Reporting"
        M[Portfolio Snapshot]
        N[Performance Metrics]
        O[WebSocket Event]
    end
    
    A --> B
    B --> C
    C --> D
    
    D -->|APPROVED ✅| E
    D -->|VETOED ❌| P[Reject Order<br/>Log Reason]
    
    E --> F --> G --> H
    H --> I & J & K & L
    I & J & K & L --> M & N & O
    
    style D fill:#fbc2eb,stroke:#a6c1ee,stroke-width:3px,color:#000
    style E fill:#a1c4fd,stroke:#c2e9fb,stroke-width:2px
    style M fill:#10b981,stroke:#059669,stroke-width:2px,color:#fff
    style P fill:#ef4444,stroke:#dc2626,stroke-width:2px,color:#fff
```

### ML Signal Generation Flow

```mermaid
graph TB
    subgraph "Data Preparation"
        A[Historical Prices<br/>2 Years × 20 Tickers]
        B[Calculate Indicators<br/>RSI, MACD, BB, etc.]
        C[Feature Matrix<br/>60+ Features]
    end
    
    subgraph "Model Training"
        D{ML Available?}
        E[scikit-learn<br/>Random Forest]
        F[Train on Historical Data<br/>80/20 Split]
        G[Cross-Validation<br/>5-Fold]
    end
    
    subgraph "Prediction"
        H[Latest Market Data]
        I[Feature Extraction]
        J{Use ML Model?}
        K[ML Prediction<br/>+ Confidence]
        L[Rule-Based Signal<br/>RSI + Momentum]
    end
    
    subgraph "Signal Output"
        M[BUY/SELL/HOLD]
        N[Confidence Score<br/>0-1 Scale]
        O[Rationale<br/>Key Metrics]
    end
    
    A --> B --> C
    C --> D
    D -->|Yes| E --> F --> G
    D -->|No| L
    
    H --> I --> J
    J -->|Yes| K
    J -->|No| L
    G -.Model.-> K
    
    K --> M & N & O
    L --> M & N & O
    
    style E fill:#8b5cf6,stroke:#7c3aed,stroke-width:2px,color:#fff
    style K fill:#10b981,stroke:#059669,stroke-width:2px,color:#fff
    style L fill:#f59e0b,stroke:#d97706,stroke-width:2px,color:#fff
```

### Real-Time Event System

```mermaid
graph LR
    subgraph "Event Sources"
        A1[Agent Completes]
        A2[Data Updated]
        A3[Order Executed]
        A4[Risk Alert]
    end
    
    subgraph "Message Bus"
        B[Redis Pub/Sub<br/>Channels:<br/>• alpha.signals<br/>• pm.orders<br/>• risk.review<br/>• execution.complete]
    end
    
    subgraph "Backend"
        C[WebSocket Server<br/>Subscriber Loop]
        D[Connection Manager<br/>Active Connections]
    end
    
    subgraph "Frontend Clients"
        E1[Dashboard Tab 1]
        E2[Dashboard Tab 2]
        E3[Mobile View]
    end
    
    subgraph "UI Updates"
        F1[Update Positions]
        F2[Show Signals]
        F3[Alert Banner]
        F4[Live Feed Item]
    end
    
    A1 & A2 & A3 & A4 -->|publish| B
    B -->|subscribe| C
    C -->|broadcast| D
    D -->|push < 100ms| E1 & E2 & E3
    E1 & E2 & E3 --> F1 & F2 & F3 & F4
    
    style B fill:#dc382d,stroke:#a12622,stroke-width:2px,color:#fff
    style C fill:#4facfe,stroke:#00f2fe,stroke-width:2px,color:#fff
    style D fill:#667eea,stroke:#764ba2,stroke-width:2px,color:#fff
```

### Database Schema

```mermaid
erDiagram
    SECURITIES ||--o{ PRICE_DATA : has
    SECURITIES ||--o{ FUNDAMENTAL_DATA : has
    SECURITIES ||--o{ POSITIONS : contains
    
    THESES ||--o{ SIGNALS : guides
    SIGNALS ||--o{ ORDERS : generates
    
    ORDER_BATCHES ||--o{ ORDERS : contains
    ORDERS ||--o{ TRANSACTIONS : executes
    
    POSITIONS ||--o{ TRANSACTIONS : affects
    CASH_LEDGER ||--o{ TRANSACTIONS : records
    
    PORTFOLIO_SNAPSHOTS }o--|| POSITIONS : captures
    CORRELATION_MATRICES }o--|| SECURITIES : analyzes
    
    SECURITIES {
        int id PK
        string ticker
        string name
        string sector
        string exchange
    }
    
    PRICE_DATA {
        int id PK
        string ticker FK
        date date
        float open
        float high
        float low
        float close
        int volume
    }
    
    FUNDAMENTAL_DATA {
        int id PK
        string ticker FK
        date date
        float pe_ratio
        float pb_ratio
        float debt_equity
        float roe
    }
    
    THESES {
        int id PK
        date week_start
        string market_regime
        json sector_bias
        json constraints
        string rationale
    }
    
    SIGNALS {
        int id PK
        string ticker
        string signal_type
        float confidence_score
        string quantitative_rationale
        json relevant_metrics
        datetime created_at
    }
    
    ORDER_BATCHES {
        int id PK
        string status
        string risk_review_result
        string risk_review_reason
        timestamp created_at
    }
    
    ORDERS {
        int id PK
        int batch_id FK
        string ticker
        string action
        int quantity
        float target_price
        string status
    }
    
    TRANSACTIONS {
        int id PK
        int order_id FK
        string ticker
        string transaction_type
        float quantity
        float price
        float commission
        float slippage
        datetime executed_at
    }
    
    POSITIONS {
        int id PK
        string ticker FK
        float shares
        float avg_cost
        datetime last_updated
    }
    
    CASH_LEDGER {
        int id PK
        int transaction_id FK
        float amount
        float balance_after
        string description
        datetime timestamp
    }
    
    PORTFOLIO_SNAPSHOTS {
        int id PK
        date date
        float total_value
        float cash
        float pnl
        float benchmark_value
        float volatility_annualized
    }
    
    CORRELATION_MATRICES {
        int id PK
        date date
        json matrix_json
    }
```

### Weekly Schedule

```mermaid
gantt
    title Agent Execution Schedule
    dateFormat HH:mm
    axisFormat %H:%M
    
    section Sunday
    🧠 Strategist (Weekly Thesis) :done, s1, 16:00, 30m
    
    section Monday
    🎯 Alpha Hunter (Signals) :active, ah1, 08:00, 30m
    🛡️ Risk Guardian (Review) :crit, rg1, 09:20, 10m
    💼 Portfolio Manager (Orders) :active, pm1, 16:30, 30m
    📥 Data Ingestion (EOD) :done, di1, 18:00, 1h
    
    section Tuesday
    🎯 Alpha Hunter :active, ah2, 08:00, 30m
    🛡️ Risk Guardian :crit, rg2, 09:20, 10m
    💼 Portfolio Manager :active, pm2, 16:30, 30m
    📥 Data Ingestion :done, di2, 18:00, 1h
    
    section Wed-Fri
    Daily cycle repeats :milestone, m1, 08:00, 0m
```

---

## ⚡ Quick Start

### Prerequisites

- **Python 3.11+**
- **Node.js 18+**
- **Docker** (optional) or PostgreSQL + Redis locally
- **Poetry** (optional) for Python dependency management

### Option 1: Quick Start (Local)

```bash
# 1. Clone repository
git clone <your-repo-url> project_aethelred
cd project_aethelred

# 2. Install Python dependencies
pip install -r requirements.txt
# OR use poetry
poetry install

# 3. Set environment variables
export DEBUG=true
export LLM_DISABLED=true

# 4. Run simulation cycle
python -m app.main --migrate --run-once

# 5. Start API server
uvicorn app.api.main:app --host 0.0.0.0 --port 8000 --reload

# 6. In another terminal, start frontend
cd frontend
npm install
npm run dev
# → http://localhost:3000
```

### Option 2: Docker Compose (Full Stack)

```bash
# 1. Clone and enter directory
git clone <your-repo-url> project_aethelred
cd project_aethelred

# 2. Start all services
docker compose up -d

# 3. Run migration and initial cycle
docker compose exec app python -m app.main --migrate --run-once

# 4. Access dashboard
# → http://localhost:3000 (Frontend)
# → http://localhost:8000/docs (API Docs)
```

### Option 3: Use Convenience Script

```bash
chmod +x start_dashboard.sh
./start_dashboard.sh
```

This script:
1. Activates Python virtual environment
2. Starts FastAPI backend on port 8000
3. Starts Next.js frontend on port 3000
4. Runs one simulation cycle

---

## 🎨 Dashboard

### Main Interface

<div align="center">

```
┌──────────────────────────────────────────────────────────────────────┐
│  🏛️ Project Aethelred           🟢 Real-Time        🌓 [Dark/Light]  │
│  Autonomous Portfolio Management System                              │
├──────────────────────────────────────────────────────────────────────┤
│  📊 Overview | 💼 Positions | 🎯 Signals | 🤖 Agents | 📈 Performance│
│  🛡️ Risk | 📊 Charts | ▶️ Backtest | 🔴 Activity | ⚙️ Settings      │
├──────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐   │
│  │ 💰 Total    │ │ 💼 Cash     │ │ 📊 Invested │ │ 📈 P&L      │   │
│  │ $96,250     │ │ $1,000,000  │ │ -$903,750   │ │ +18.5% ↑    │   │
│  │ Portfolio   │ │ 1038.9%     │ │ 5 positions │ │ vs SPY      │   │
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘   │
│                                                                       │
│  ┌──────────────────────────────────────┐  ┌────────────────────┐   │
│  │ 📈 Performance Chart                 │  │ 🧠 Investment      │   │
│  │ [1D] [5D] [1M] [3M] [6M] [1Y] [ALL] │  │    Thesis          │   │
│  │                                      │  │                    │   │
│  │    Portfolio ──────                  │  │ 🔴 Volatile       │   │
│  │    Benchmark ┄┄┄┄┄┄                 │  │ 📉 Sideways       │   │
│  │         ╱╲      ╱╲                  │  │                    │   │
│  │        ╱  ╲    ╱  ╲╲                │  │ ▪ Tech ↑          │   │
│  │    ───╱    ╲──╱    ╲─────           │  │ ▪ Energy ↓        │   │
│  │                                      │  │                    │   │
│  └──────────────────────────────────────┘  │ Max Pos: 15%      │   │
│                                             │ Min Cash: 5%      │   │
│  ┌────────────────────────────────────────┐│ Max Vol: 20%      │   │
│  │ 💼 Current Positions                   │└────────────────────┘   │
│  ├──────┬────────┬──────────┬──────────┬─────────┐                 │
│  │Ticker│ Shares │  Price   │ Avg Cost │  P&L    │                 │
│  ├──────┼────────┼──────────┼──────────┼─────────┤                 │
│  │ AAPL │ 100    │ $247.77  │ $210.00  │ +18.0% ↑│                 │
│  │ MSFT │  50    │ $513.57  │ $400.00  │ +28.4% ↑│                 │
│  │ GOOGL│  75    │ $245.45  │ $140.00  │ +75.3% ↑│                 │
│  │ NVDA │  80    │ $145.10  │ $480.00  │ -69.8% ↓│                 │
│  │ AMZN │  60    │ $223.50  │ $170.00  │ +31.5% ↑│                 │
│  └──────┴────────┴──────────┴──────────┴─────────┘                 │
│                                                                       │
│  ┌─────────────────────────────────────────────────────────────────┐│
│  │ 🎯 Trade Signals              [ALL] [BUY] [SELL] [ML] [RULE]   ││
│  ├─────────────────────────────────────────────────────────────────┤│
│  │ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐           ││
│  │ │ LLY      │ │ WMT      │ │ META     │ │ UNH      │           ││
│  │ │ BUY      │ │ BUY      │ │ SELL     │ │ BUY      │           ││
│  │ │ ⭐ 72%    │ │ ⭐ 62%    │ │ ⭐ 65%    │ │ ⭐ 62%    │           ││
│  │ │          │ │          │ │          │ │          │           ││
│  │ │ RSI: 45  │ │ Strong   │ │ Over-    │ │ Health   │           ││
│  │ │ ML Model │ │ momentum │ │ bought   │ │ sector   │           ││
│  │ └──────────┘ └──────────┘ └──────────┘ └──────────┘           ││
│  └─────────────────────────────────────────────────────────────────┘│
│                                                                       │
└───────────────────────────────────────────────────────────────────────┘
```

</div>

### Advanced Analytics Views

#### Risk Analysis Tab
- **Risk Metrics Cards** - 6 key metrics with color-coded values
- **Drawdown Chart** - Visualize portfolio declines over time
- **Correlation Heatmap** - Interactive matrix of asset correlations

#### Charts Tab
- **Candlestick Chart** - OHLC prices with RSI and Volume
- **Allocation Treemap** - Visual portfolio composition
- **Live Feed** - Real-time market events (pause/resume)

#### Backtest Tab
- **Configuration Panel** - Set date range and initial capital
- **Results Grid** - 8+ metrics displayed after run
- **Performance Comparison** - Strategy vs benchmark

### Dashboard Features

- **📊 Real-time charts** - Performance tracking with 7 timeframes
- **🎯 Signal cards** - Visual display of BUY/SELL opportunities with confidence
- **💼 Position table** - Live P&L tracking with color coding
- **🧠 Thesis card** - Current market regime and constraints
- **⚡ Activity feed** - Timeline of agent decisions
- **🟢 Connection status** - Real-time WebSocket indicator
- **📈 Risk dashboard** - Sharpe, Sortino, Max Drawdown, VaR, Beta, Volatility
- **🔥 Heatmap** - Asset correlation matrix with hover effects
- **🗂️ Treemap** - Portfolio allocation by value and performance
- **📊 Candlestick** - Technical analysis with indicators
- **🔬 Backtesting** - Historical strategy simulation interface
- **🌓 Theme toggle** - Dark/Light mode with persistence
- **📡 Live feed** - Real-time trades, prices, orders, market depth

---

## 🎬 Demo Video

<div align="center">

### 📹 Watch Project Aethelred in Action

**[▶️ WATCH FULL DEMO VIDEO (Google Drive)](https://drive.google.com/file/d/17MFpwLWl_VbXHkO4FUWcOIKPcU7I7Mc4/view?usp=share_link)**

*Complete walkthrough showing:*
- ✅ Real-time portfolio dashboard with live updates
- ✅ AI agents generating trading signals automatically
- ✅ Risk analysis, correlation heatmaps, and drawdown charts
- ✅ Backtesting interface with historical data
- ✅ Dark/Light mode toggle and theme switching
- ✅ WebSocket real-time events and order execution
- ✅ All 10 dashboard tabs in action

</div>

---

## 📸 Screenshots

### Overview & Core Features

<div align="center">

#### Main Dashboard

<img src="screenshots/01-overview-dashboard.png" width="100%" alt="Dashboard Overview">

*Portfolio overview with real-time metrics, performance chart, and investment thesis*

---

#### Positions Table

<img src="screenshots/02-positions-table.png" width="100%" alt="Positions Table">

*Live position tracking with P&L, color-coded gains/losses*

---

#### Trading Signals

<img src="screenshots/03-trading-signals.png" width="100%" alt="Trading Signals">

*ML and rule-based trading signals with confidence scores*

---

#### Agent Activity

<img src="screenshots/04-agent-activity.png" width="100%" alt="Agent Activity">

*Timeline of autonomous agent decisions and actions*

---

</div>

### Advanced Analytics

<div align="center">

#### Performance Charts (7 Timeframes)

<img src="screenshots/05-performance-charts.png" width="100%" alt="Performance Charts">

*Multi-timeframe performance analysis (1D, 5D, 1M, 3M, 6M, 1Y, ALL)*

---

#### Risk Metrics Dashboard

<img src="screenshots/06-risk-metrics-dashboard.png" width="100%" alt="Risk Metrics">

*Comprehensive risk analytics: Sharpe, Sortino, Max Drawdown, Volatility, Beta, VaR*

---

#### Correlation Heatmap

<img src="screenshots/07-correlation-heatmap.png" width="100%" alt="Correlation Heatmap">

*Interactive asset correlation matrix with color coding*

---

#### Allocation Treemap

<img src="screenshots/08-allocation-treemap.png" width="100%" alt="Allocation Treemap">

*Visual portfolio allocation by value and performance*

---

</div>

### Technical Analysis & Tools

<div align="center">

#### Candlestick Chart with Indicators

<img src="screenshots/09-candlestick-chart.png" width="100%" alt="Candlestick Chart">

*Technical analysis with OHLC, RSI, and Volume indicators*

---

#### Backtesting Interface

<img src="screenshots/10-backtest-interface.png" width="100%" alt="Backtest Interface">

*Historical strategy validation with configurable parameters*

---

#### Live Market Feed

<img src="screenshots/11-live-feed.png" width="100%" alt="Live Feed">

*Real-time market events: trades, price changes, orders*

---

#### Drawdown Analysis

<img src="screenshots/12-drawdown-analysis.png" width="100%" alt="Drawdown Analysis">

*Peak-to-trough decline visualization*

---

</div>

### UI & Navigation

<div align="center">

#### Full Dashboard View

<img src="screenshots/13-full-dashboard-view.png" width="100%" alt="Full Dashboard">

*Complete dashboard showcasing all components*

---

#### Sidebar Navigation

<img src="screenshots/14-sidebar-navigation.png" width="100%" alt="Sidebar Navigation">

*10-tab navigation with real-time status indicator*

---

#### Dark Mode Interface

<img src="screenshots/15-dark-mode-interface.png" width="100%" alt="Dark Mode">

*Sleek dark theme with glass morphism effects*

---

</div>

### 🎨 Design Highlights

- ✨ **Glass Morphism** - Modern translucent UI elements
- 🎬 **Framer Motion** - Smooth animations and transitions
- 📊 **Interactive Charts** - Recharts with hover tooltips
- 🎨 **Tailwind CSS** - Beautiful gradients and shadows
- 🌓 **Theme Toggle** - Seamless dark/light mode switching
- 📱 **Responsive Design** - Works on desktop, tablet, and mobile

---

## 💡 Real-World Examples

This section provides **practical, copy-paste ready examples** of how to use Project Aethelred for various quantitative finance tasks.

### Example 1: Running a Complete Trading Cycle

Run the full autonomous trading pipeline: data ingestion → agent decisions → order generation → risk validation → execution simulation.

```bash
# Clear any existing data and run a complete cycle
python -m app.main --run-once

# Expected output (30-60 seconds):
# ✅ Data ingestion: 20+ tickers, 730 days of history
# ✅ Strategist: Market regime analysis (e.g., "BULL_EXPANSION")
# ✅ Alpha Hunter: 15-20 trading signals generated
# ✅ Portfolio Manager: Order batch created (5-8 orders)
# ✅ Risk Guardian: Orders validated against constraints
# ✅ Execution Simulator: Orders filled with realistic slippage
```

**What this does:**
1. Fetches 2 years of market data from Yahoo Finance
2. Runs all 4 agents in sequence (Strategist → Alpha Hunter → Portfolio Manager → Risk Guardian)
3. Generates and executes paper trades
4. Updates portfolio positions and cash ledger

---

### Example 2: Backtest a Strategy

Test your trading strategy on historical data with comprehensive metrics.

```python
from app.backtesting.engine import BacktestEngine, BacktestConfig
from datetime import datetime, timedelta

# Configure backtest
config = BacktestConfig(
    start_date=datetime(2024, 1, 1),
    end_date=datetime(2024, 9, 30),
    initial_capital=100_000.0,
    benchmark_ticker="SPY",
    commission_rate=0.001,  # 0.1% per trade
    slippage_bps=5  # 5 basis points
)

# Run backtest
engine = BacktestEngine(config)
results = engine.run()

# Access results
print(f"Total Return: {results.metrics.total_return:.2%}")
print(f"Sharpe Ratio: {results.metrics.sharpe_ratio:.2f}")
print(f"Max Drawdown: {results.metrics.max_drawdown:.2%}")
print(f"Win Rate: {results.metrics.win_rate:.2%}")
```

**Example Output:**
```
Total Return: +12.8%
Sharpe Ratio: 1.42
Max Drawdown: -8.3%
Win Rate: 62.5%
Alpha vs SPY: +3.2%
Beta: 0.87
Calmar Ratio: 1.54
```

**Use Case:** Compare your strategy against buy-and-hold SPY benchmark over 9 months.

---

### Example 3: Generate ML Signals

Use machine learning models to predict trading opportunities.

```python
from app.ml_models.signal_generator import MLSignalGenerator
from app.db.session import get_db

# Initialize ML signal generator
generator = MLSignalGenerator()
db = next(get_db())

# Train model on historical data
features = generator._prepare_features(tickers=["AAPL", "MSFT", "GOOGL"])
generator.train(features)

# Generate signals
signals = generator.generate_signals(
    tickers=["AAPL", "MSFT", "GOOGL"],
    prediction_horizon_days=5
)

for signal in signals:
    print(f"{signal.ticker}: {signal.action} (confidence: {signal.confidence:.2f})")
```

**Example Output:**
```
AAPL: BUY (confidence: 0.78)
MSFT: HOLD (confidence: 0.62)
GOOGL: BUY (confidence: 0.85)

Model: Random Forest (100 estimators)
Features: RSI, MACD, BB_width, Volume_SMA, Momentum
Training Accuracy: 68.5%
Prediction Horizon: 5 days
```

---

### Example 4: Monitor Portfolio in Real-Time

Connect to the WebSocket stream and receive live updates.

```javascript
// Frontend WebSocket listener
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  if (data.event === 'order_executed') {
    console.log(`✅ Order filled: ${data.ticker} ${data.action} ${data.quantity} shares @ $${data.price}`);
  }
  
  if (data.event === 'signal_generated') {
    console.log(`🎯 New signal: ${data.ticker} ${data.action} (confidence: ${data.confidence})`);
  }
  
  if (data.event === 'portfolio_update') {
    console.log(`💼 Portfolio: $${data.total_value} (P&L: ${data.pnl_pct}%)`);
  }
};
```

**Real-Time Events:**
- 📊 Portfolio value updates (every 30s)
- 🎯 New trading signals (as generated)
- ✅ Order execution confirmations
- 🛡️ Risk alerts and constraint violations
- 📡 Market depth and order book updates

---

### Example 5: Calculate Portfolio Risk Metrics

Analyze your portfolio's risk profile.

```python
from app.api.main import app
import requests

# Fetch risk metrics via API
response = requests.get("http://localhost:8000/api/portfolio/risk-metrics")
metrics = response.json()

print(f"Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")
print(f"Sortino Ratio: {metrics['sortino_ratio']:.2f}")
print(f"Max Drawdown: {metrics['max_drawdown']:.2%}")
print(f"Volatility: {metrics['volatility']:.2%}")
print(f"Beta: {metrics['beta']:.2f}")
print(f"VaR (95%): ${metrics['var_95']:,.0f}")
```

**What Each Metric Tells You:**
- **Sharpe Ratio (1.5+)**: Risk-adjusted returns vs volatility
- **Sortino Ratio (2.0+)**: Similar to Sharpe, but only downside volatility
- **Max Drawdown**: Largest peak-to-trough decline
- **Beta (<1.0)**: Lower volatility than market
- **VaR 95%**: Maximum expected loss in 95% of scenarios

---

### Example 6: Execute Paper Trading

Simulate realistic order execution with slippage and commissions.

```python
from app.execution.simulator import execute_paper_trading_cycle
from app.agents.portfolio_manager import OrderBatch, Order

# Create order batch
orders = OrderBatch(
    orders=[
        Order(ticker="AAPL", action="BUY", quantity=10, target_weight=0.15),
        Order(ticker="MSFT", action="BUY", quantity=5, target_weight=0.10),
    ],
    created_at=datetime.now()
)

# Execute with realistic simulation
results = execute_paper_trading_cycle(orders, db_session)

# Review execution
for fill in results.fills:
    print(f"{fill.ticker}: {fill.quantity} @ ${fill.price:.2f}")
    print(f"  Slippage: ${fill.slippage:.2f}")
    print(f"  Commission: ${fill.commission:.2f}")
    print(f"  Total Cost: ${fill.total_cost:.2f}")
```

**Execution Simulator Features:**
- ✅ **Realistic slippage** based on volatility (0.05-0.15%)
- ✅ **Market impact** for large orders
- ✅ **Bid-ask spread** modeling
- ✅ **Partial fills** for illiquid securities
- ✅ **Commission tracking** (configurable per trade)
- ✅ **VWAP/TWAP algorithms** for execution

---

### 🎯 Use Cases

| Use Case | Components Used | Typical Workflow |
|----------|----------------|------------------|
| **Quantitative Hedge Fund Simulation** | All agents + Risk Guardian + Execution Simulator | Run full cycle daily, backtest monthly |
| **Strategy Backtesting & Research** | Backtesting Engine + ML Signals | Test strategies on 2+ years of data |
| **Portfolio Risk Analysis** | Risk Metrics API + Correlation Heatmap | Monitor Sharpe, VaR, drawdown daily |
| **Educational Platform** | Dashboard + API + Documentation | Learn quant finance through hands-on |
| **Paper Trading System** | Execution Simulator + Real-time Feed | Practice trading without real money |

---

## 📡 API Endpoints

The FastAPI backend exposes **21+ REST endpoints**:

### Portfolio

- `GET /api/portfolio/overview` - Current portfolio state and metrics
- `GET /api/portfolio/performance?days=90` - Historical performance data
- `GET /api/portfolio/risk-metrics` - **NEW**: Sharpe, Sortino, MaxDD, Vol, Beta, VaR
- `GET /api/portfolio/correlation?days=90` - **NEW**: Asset correlation matrix

### Trading

- `GET /api/signals?limit=50` - Recent trade signals from Alpha Hunter
- `GET /api/orders?limit=100` - Order history
- `GET /api/orders/batches?limit=20` - Order batches with status

### Strategy

- `GET /api/thesis/current` - Latest investment thesis
- `GET /api/thesis/history?limit=10` - Historical theses

### Market Data

- `GET /api/market/prices/{ticker}?days=90` - Price history for ticker
- `GET /api/market/sentiment?days=30` - Market sentiment scores
- `GET /api/market/macro?series=DGS10` - Macroeconomic data

### Execution (NEW)

- `POST /api/execution/simulate` - Simulate paper trading execution
- `GET /api/execution/transactions?limit=100` - Transaction history

### Backtesting (NEW)

- `POST /api/backtest/run?start_date=2024-01-01&end_date=2024-10-01&initial_capital=100000` - Run backtest
- `GET /api/backtest/metrics?backtest_id=123` - Get backtest results
- `POST /api/backtest/monte-carlo` - Run Monte Carlo simulation

### Machine Learning (NEW)

- `POST /api/ml/generate-signals` - Generate ML-based trading signals
- `GET /api/ml/model-info` - Get ML model information and features

### System

- `GET /api/stats/summary` - System statistics
- `WS /ws` - WebSocket endpoint for live updates
- `GET /api/stream/status` - WebSocket connection status

**Interactive API Documentation:** http://localhost:8000/docs

---

## 🔧 Configuration

### Environment Variables

| Variable | Purpose | Default | Required |
|----------|---------|---------|----------|
| `DATABASE_URL` | PostgreSQL connection | `sqlite:///./aethelred.db` | No |
| `REDIS_URL` | Redis connection | `redis://localhost:6379/0` | No |
| `OPENAI_API_KEY` | LLM for agents | - | No* |
| `FRED_API_KEY` | Macro data | - | No* |
| `NEWS_API_KEY` | News sentiment | - | No* |
| `SEC_USER_AGENT` | SEC EDGAR API | - | No* |
| `TIMEZONE` | Scheduling timezone | `America/New_York` | No |
| `LLM_DISABLED` | Use deterministic fallbacks | `true` | No |
| `DEBUG` | Enable debug logging | `false` | No |

*System works without these using fallback data/logic

### Example `.env`

```bash
DATABASE_URL=postgresql+psycopg://aethelred:aethelred@localhost:5432/aethelred
REDIS_URL=redis://localhost:6379/0

# Optional: For real LLM intelligence
OPENAI_API_KEY=sk-...

# Optional: For real market data
FRED_API_KEY=abc123...
NEWS_API_KEY=newsapi-...
SEC_USER_AGENT=YourName your@email.com

# System config
TIMEZONE=America/New_York
LLM_DISABLED=false
DEBUG=false
```

---

## 🧪 Testing

```bash
# Run all tests
pytest -v

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_risk_guardian.py -v

# Run specific test
pytest tests/test_portfolio_math.py::test_compute_indicators -v
```

### Test Coverage

| Module | Coverage | Tests |
|--------|----------|-------|
| Risk Guardian | 95% | 15 tests |
| Portfolio Math | 90% | 12 tests |
| Pydantic Models | 100% | 8 tests |
| Execution Simulator | 85% | 10 tests |
| Backtest Engine | 80% | 8 tests |

---

## 🚀 Deployment

### Backend (Railway / Render / Fly.io)

```bash
# 1. Export dependencies
poetry export -f requirements.txt --output requirements.txt

# 2. Set environment variables in platform
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
OPENAI_API_KEY=sk-...

# 3. Start command
uvicorn app.api.main:app --host 0.0.0.0 --port $PORT
```

### Frontend (Vercel / Netlify)

```bash
cd frontend

# Build
npm run build

# Deploy to Vercel
vercel deploy --prod

# Or Netlify
netlify deploy --prod
```

### Docker Compose (Full Stack)

```bash
# Production build
docker compose -f docker-compose.prod.yml up -d

# Scale workers
docker compose up -d --scale worker=3
```

---

## 🛠️ Development

### Project Structure

```
project_aethelred/
├── app/                          # Backend Python application
│   ├── agents/                   # 🤖 AI agents
│   │   ├── strategist.py        # Weekly thesis generation
│   │   ├── alpha_hunter.py      # Signal generation
│   │   ├── portfolio_manager.py # Order construction
│   │   └── risk_guardian.py     # Risk validation
│   ├── api/                      # 🔌 REST API
│   │   ├── main.py              # FastAPI app + 21 endpoints
│   │   └── websocket.py         # WebSocket server
│   ├── backtesting/              # 🔬 Backtesting engine
│   │   └── engine.py            # Historical strategy validation
│   ├── core/                     # 🗄️ Core infrastructure
│   │   ├── database.py          # SQLAlchemy setup
│   │   ├── models.py            # ORM models (16 tables)
│   │   └── pydantic_models.py   # API schemas
│   ├── execution/                # 🎯 Paper trading
│   │   └── simulator.py         # Realistic execution simulator
│   ├── ml_models/                # 🤖 Machine learning
│   │   └── signal_generator.py  # ML-based signal generation
│   ├── prompts/                  # 💬 LLM prompts
│   │   └── prompts.py
│   ├── services/                 # 📊 Business logic
│   │   ├── data_ingestion.py   # Market data fetching
│   │   └── portfolio_math.py    # Quant calculations
│   ├── main.py                   # 🎬 Entry point
│   └── orchestrator.py           # ⏰ Scheduler
│
├── frontend/                     # Frontend Next.js app
│   ├── src/
│   │   ├── app/                 # 📄 Next.js pages
│   │   │   ├── page.tsx         # Main dashboard
│   │   │   ├── layout.tsx       # Root layout
│   │   │   └── globals.css      # Global styles + dark mode
│   │   ├── components/          # 🎨 17 React components
│   │   │   ├── PortfolioOverview.tsx
│   │   │   ├── PerformanceChart.tsx
│   │   │   ├── PositionsTable.tsx
│   │   │   ├── SignalsPanel.tsx
│   │   │   ├── ThesisCard.tsx
│   │   │   ├── AgentActivity.tsx
│   │   │   ├── RealTimeIndicator.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   ├── RiskMetrics.tsx              # NEW
│   │   │   ├── DrawdownChart.tsx            # NEW
│   │   │   ├── CorrelationHeatmap.tsx       # NEW
│   │   │   ├── AllocationTreemap.tsx        # NEW
│   │   │   ├── CandlestickChart.tsx         # NEW
│   │   │   ├── BacktestPanel.tsx            # NEW
│   │   │   ├── LiveFeed.tsx                 # NEW
│   │   │   ├── MLSignalsPanel.tsx           # NEW
│   │   │   └── ThemeToggle.tsx              # NEW
│   │   ├── contexts/            # 🎭 React contexts
│   │   │   └── ThemeContext.tsx             # NEW: Dark/Light mode
│   │   └── lib/                 # 🔧 Utilities
│   │       ├── api.ts           # API client (21 endpoints)
│   │       └── websocket.ts     # WebSocket manager
│   ├── package.json
│   ├── tailwind.config.ts
│   └── tsconfig.json
│
├── tests/                        # 🧪 Unit tests (53 tests)
│   ├── test_portfolio_math.py
│   ├── test_pydantic_models.py
│   ├── test_risk_guardian.py
│   ├── test_execution_simulator.py
│   └── test_backtest_engine.py
│
├── docker-compose.yml            # 🐳 Docker setup
├── Dockerfile                    # 🐳 Backend container
├── pyproject.toml               # 📦 Python dependencies (Poetry)
├── requirements.txt             # 📦 Python dependencies (pip)
├── start_dashboard.sh           # 🚀 Quick start script
├── COMO_FUNCIONA.md             # 📖 Portuguese tech guide
├── DASHBOARD_SETUP.md           # 📖 Frontend setup guide
├── NOVAS_FUNCIONALIDADES.md     # 📖 New features guide
└── README.md                    # 📖 This file
```

### Component Count

| Category | Count | Examples |
|----------|-------|----------|
| **Backend Agents** | 4 | Strategist, Alpha Hunter, PM, Risk Guardian |
| **Backend Services** | 5 | Data Ingestion, Portfolio Math, Execution, Backtest, ML |
| **API Endpoints** | 21+ | Portfolio, Trading, Risk, Backtest, ML |
| **Frontend Components** | 17 | Overview, Charts, Tables, Analytics |
| **Database Tables** | 16 | Prices, Positions, Orders, Signals, etc. |
| **Test Files** | 5 | 53 total tests, 88% coverage |

### Adding a New Agent

1. Create agent class in `app/agents/your_agent.py`
2. Add Pydantic models in `app/core/pydantic_models.py`
3. Register in `app/orchestrator.py`:

```python
self.your_agent = YourAgent(self.bus)

self.scheduler.add_job(
    self.job_your_agent,
    trigger=CronTrigger(day_of_week="mon-fri", hour=10, minute=0),
    name="your_agent_daily",
)
```

4. Add event publishing:

```python
self.bus.push_event("your_agent.completed", {"result": "..."})
```

### Adding a Dashboard Component

1. Create React component in `frontend/src/components/YourComponent.tsx`
2. Add API endpoint in `app/api/main.py`
3. Add API client function in `frontend/src/lib/api.ts`
4. Import and use in `frontend/src/app/page.tsx`
5. Add to Sidebar if needed

---

## 🎯 Roadmap

### ✅ Completed (v1.0)

- [x] Multi-agent architecture (4 agents)
- [x] Real-time WebSocket updates (< 100ms)
- [x] Modern React dashboard (17 components)
- [x] REST API with 21+ endpoints
- [x] Deterministic risk validation
- [x] Automated scheduling (APScheduler)
- [x] Docker deployment
- [x] **Execution simulator (paper trading)** 🆕
- [x] **Backtesting engine** 🆕
- [x] **ML-based signal generation** 🆕
- [x] **Multi-timeframe analysis (7 periods)** 🆕
- [x] **Risk metrics dashboard** 🆕
- [x] **Correlation heatmap** 🆕
- [x] **Drawdown visualization** 🆕
- [x] **Candlestick charts** 🆕
- [x] **Dark/Light mode** 🆕
- [x] **Live feed** 🆕
- [x] **Advanced analytics** 🆕

### 🚧 In Progress (v1.1)

- [ ] Enhanced ML models (LSTM, Transformer)
- [ ] Real-time feature engineering
- [ ] Advanced risk models (CVaR, Expected Shortfall)
- [ ] Portfolio optimization (mean-variance, Black-Litterman)

### 📋 Planned (v2.0)

- [ ] Live broker integration (Alpaca/Interactive Brokers)
- [ ] Options & derivatives support
- [ ] User authentication (JWT)
- [ ] Multi-user/multi-portfolio support
- [ ] Mobile app (React Native)
- [ ] Advanced charting (TradingView integration)
- [ ] Alerts & notifications (email, SMS, push)
- [ ] Strategy marketplace

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [README.md](README.md) | This file - complete overview and guide |
| [COMO_FUNCIONA.md](COMO_FUNCIONA.md) | Complete technical guide (Portuguese) |
| [DASHBOARD_SETUP.md](DASHBOARD_SETUP.md) | Dashboard installation and setup |
| [NOVAS_FUNCIONALIDADES.md](NOVAS_FUNCIONALIDADES.md) | New features documentation |
| [frontend/README.md](frontend/README.md) | Frontend-specific documentation |

---

## ⚠️ Disclaimer

**This is a simulation system for educational purposes.**

- ❌ **Not financial advice**
- ❌ **Not ready for live trading** without extensive testing
- ❌ **No warranty** - use at your own risk
- ✅ **Designed for learning** quantitative finance and AI agents

Before using with real money:
1. **Backtest extensively** (years of data, multiple market regimes)
2. **Paper trade** for several months
3. **Audit all code** for bugs and edge cases
4. **Consult financial professionals**
5. **Understand regulatory requirements** in your jurisdiction
6. **Implement proper risk management**
7. **Have kill switches** and circuit breakers

---

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Write tests for new features (aim for 80%+ coverage)
- Follow PEP 8 (Python) and ESLint (TypeScript)
- Update documentation (README, docstrings)
- Add type hints (Python) and types (TypeScript)
- Keep commits atomic and well-described
- Update CHANGELOG.md

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **yfinance** for market data
- **FRED** for macroeconomic data
- **OpenAI** for LLM capabilities
- **FastAPI** for elegant API framework
- **Next.js** for amazing React framework
- **Recharts** for beautiful charts
- **Framer Motion** for smooth animations
- **Tailwind CSS** for utility-first styling
- **scikit-learn** for ML algorithms

---

## 📧 Contact

### Getting Help

- **📖 Documentation**: Check this README and inline code documentation for detailed guides
- **💬 Questions**: Open a GitHub Discussion (if repo is public) or contact the maintainers
- **🐛 Bug Reports**: File an issue with steps to reproduce, expected vs actual behavior
- **💡 Feature Requests**: Describe your use case and proposed solution with clear examples

### Community

- **Contributing**: See [Contributing Guidelines](#-contributing) for how to submit PRs
- **Code of Conduct**: Be respectful, constructive, and professional in all interactions
- **License**: MIT License - see [LICENSE](LICENSE) file for full text

### Support This Project

If you find this project useful:
- ⭐ **Star the repository** to show support and help others discover it
- 🍴 **Fork and contribute** improvements, bug fixes, or new features
- 📢 **Share** with others interested in quantitative finance and AI
- 📝 **Report bugs** and suggest features to help improve the project
- 💻 **Submit pull requests** with enhancements and documentation improvements

---

<div align="center">

**Built with ❤️ by quantitative finance enthusiasts**

⭐ **Star this repo** if you find it useful!

### 📊 Project Stats

![Components](https://img.shields.io/badge/Components-17-blue)
![Endpoints](https://img.shields.io/badge/Endpoints-21+-green)
![Agents](https://img.shields.io/badge/Agents-4-purple)
![Test Coverage](https://img.shields.io/badge/Coverage-88%25-brightgreen)
![Status](https://img.shields.io/badge/Status-Production_Ready-success)

[Documentation](#-documentation) • [Quick Start](#-quick-start) • [Features](#-features) • [API](#-api-endpoints)

</div>
