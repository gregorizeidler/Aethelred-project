# 🎯 Como o Project Aethelred Funciona

Guia completo do funcionamento do sistema de ponta a ponta.

---

## 📐 Arquitetura Geral

```
┌─────────────────────────────────────────────────────────────┐
│                    PROJECT AETHELRED                        │
│         Sistema Autônomo de Gestão de Portfólio            │
└─────────────────────────────────────────────────────────────┘

┌─────────────────┐      ┌──────────────────┐      ┌──────────┐
│   FRONTEND      │◄─────┤   BACKEND API    │◄─────┤ DATABASE │
│   (Next.js)     │ HTTP │   (FastAPI)      │      │ (Postgres)│
│  localhost:3000 │      │  localhost:8000  │      │          │
└─────────────────┘      └──────────────────┘      └──────────┘
                                 │
                                 ▼
                    ┌────────────────────────┐
                    │    ORCHESTRATOR        │
                    │   (APScheduler)        │
                    └────────────────────────┘
                                 │
                ┌────────────────┼────────────────┐
                ▼                ▼                ▼
        ┌──────────┐     ┌──────────┐    ┌──────────┐
        │ AGENTS   │     │ SERVICES │    │   DATA   │
        └──────────┘     └──────────┘    └──────────┘
                                 │
                                 ▼
                         ┌──────────┐
                         │  REDIS   │
                         │ Pub/Sub  │
                         └──────────┘
```

---

## 🔄 Ciclo Completo de Execução

### **Modo 1: Serviço Contínuo (Produção)**

Quando você roda `python -m app.main`, o sistema entra em modo contínuo:

```python
# app/main.py
orchestrator = Orchestrator()
orchestrator.start()  # Inicia APScheduler

# Sistema fica rodando 24/7 aguardando os horários agendados
```

**Cronograma Semanal:**

```
DOMINGO
├─ 16:00 → Strategist cria tese semanal

SEGUNDA-FEIRA
├─ 08:00 → Alpha Hunter gera sinais de trading
├─ 09:20 → Risk Guardian revisa ordens pendentes
├─ 16:30 → Portfolio Manager cria ordens
└─ 18:00 → Data Ingestion atualiza preços/macro/news

TERÇA-FEIRA  
├─ 08:00 → Alpha Hunter gera sinais
├─ 09:20 → Risk Guardian revisa ordens
├─ 16:30 → Portfolio Manager cria ordens
└─ 18:00 → Data Ingestion atualiza dados

... (Repete SEG-SEX)

SÁBADO
└─ (Sistema em repouso)
```

### **Modo 2: Execução Única (Desenvolvimento/Teste)**

```bash
python -m app.main --migrate --run-once
```

Executa **um ciclo completo imediatamente**:

```
1. Migrate → Cria tabelas no banco
2. Data Ingestion → Baixa dados de mercado
3. Strategist → Gera tese (se não existir para semana)
4. Alpha Hunter → Analisa e gera sinais
5. Portfolio Manager → Cria ordens baseadas nos sinais
6. Risk Guardian → Aprova ou veta as ordens
7. Termina
```

---

## 🤖 Fluxo Detalhado dos Agentes

### **1️⃣ Data Ingestion** (Fundação)

**Quando**: Diariamente às 18:00 (após fechamento do mercado)

**O que faz:**
```python
# app/services/data_ingestion.py

1. update_sp500_universe(session)
   ├─ Lista hardcoded de ~20 tickers (AAPL, MSFT, etc)
   └─ Insere na tabela 'securities' se não existir

2. ingest_daily_prices(session)
   ├─ Usa yfinance para baixar últimos 400 dias
   ├─ Download de OHLCV (Open/High/Low/Close/Volume)
   └─ Salva em 'price_data' (ticker, date, open, high, low, close, volume)

3. ingest_macro_and_news(session)
   ├─ FRED API: DGS10, DGS2 (curva de juros), CPIAUCSL (inflação), UNRATE (desemprego)
   ├─ NewsAPI: Headlines de negócios
   ├─ Análise de sentimento simples (palavras positivas vs negativas)
   └─ Salva em 'macro_series' e 'news_sentiment'

4. ingest_fundamentals(session)
   ├─ Placeholder: apenas insere linhas vazias
   └─ TODO: Integrar SEC EDGAR para P/E, P/B, D/E reais
```

**Dados gerados:**
- Tabela `price_data`: ~20 tickers × 400 dias = ~8,000 linhas
- Tabela `macro_series`: 4 séries × 120 dias = ~480 linhas
- Tabela `news_sentiment`: 1 score diário

---

### **2️⃣ Strategist** (Cérebro Estratégico)

**Quando**: Domingos às 16:00

**Input:**
- Performance da última semana
- Dados macro (curva de juros, inflação, etc)
- Sentimento de notícias
- Yield curve slope (DGS10 - DGS2)

**Processo:**
```python
# app/agents/strategist.py

1. Coleta contexto dos últimos 7 dias
   ├─ MacroSeries (FRED data)
   ├─ NewsSentiment
   └─ Portfolio performance snapshot

2. Calcula yield_curve_slope_bp
   └─ Diferença entre bonds 10Y e 2Y (inversão indica recessão)

3. Monta prompt para LLM:
   """
   Você é um estrategista quantitativo. 
   
   Performance: +2.3% semana, vol 15%
   Macro: Yield curve -25bp (invertida), CPI 3.2%, Unemployment 4.1%
   Sentiment: 0.15 (levemente positivo)
   
   Crie uma tese de investimento para a próxima semana.
   """

4. Chama OpenAI API (ou fallback deterministico)
   └─ Retorna JSON estruturado

5. Valida com Pydantic (StrategistThesisModel)
   ├─ market_regime: "Bull", "Bear", "Volatile Sideways"
   ├─ sector_allocation_bias: {"overweight": ["Tech"], "underweight": [...]}
   ├─ factor_tilts: ["Low-Volatility", "Value"]
   └─ constraints: {max_single: 15%, min_cash: 5%, target_vol: 18%}

6. Salva na tabela 'theses'
```

**Output:**
```json
{
  "week_start_date": "2024-03-10",
  "market_regime": "Volatile Sideways",
  "sector_allocation_bias": {
    "overweight": ["Technology", "Industrials"],
    "underweight": ["Consumer Staples"]
  },
  "factor_tilts": ["Favor Low-Volatility", "Value Orientation"],
  "constraints": {
    "max_single_asset_allocation_pct": 15.0,
    "min_cash_reserve_pct": 5.0,
    "target_annual_volatility_pct": 18.0
  },
  "rationale": "Com curva invertida e volatilidade elevada..."
}
```

---

### **3️⃣ Alpha Hunter** (Caçador de Oportunidades)

**Quando**: Segunda a Sexta às 08:00 (pré-mercado)

**Input:**
- Tese atual do Strategist
- Preços históricos (últimos 365 dias)
- Fundamentos (P/E, P/B, D/E)

**Processo:**
```python
# app/agents/alpha_hunter.py

1. _collect_features(session)
   ├─ Para cada ticker do S&P 500:
   ├─ Calcula indicadores técnicos:
   │   ├─ RSI (Relative Strength Index)
   │   ├─ MACD (Moving Average Convergence Divergence)
   │   ├─ SMA 50 vs SMA 200 (golden cross / death cross)
   │   ├─ Momentum 21 dias
   │   └─ Volume surge (volume atual vs média)
   └─ Retorna DataFrame com features

2. _merge_fundamentals(session)
   └─ Adiciona P/E, P/B, Debt/Equity de FundamentalData

3. Monta prompt para LLM:
   """
   Você é um trader quantitativo.
   
   TESE ATUAL: Regime = Volatile Sideways, Overweight Tech
   
   FEATURES:
   AAPL: RSI=62, MACD=bullish, SMA50>200, Mom21=+3.2%, P/E=28
   MSFT: RSI=55, MACD=bullish, SMA50>200, Mom21=+1.8%, P/E=32
   XOM:  RSI=78, MACD=bearish, SMA50<200, Mom21=-2.1%, P/E=12
   ...
   
   Selecione 10-20 melhores sinais BUY/SELL com justificativas.
   """

4. LLM analisa e retorna sinais ranqueados

5. Valida com Pydantic (AlphaSignalsResponseModel)

6. Salva na tabela 'signals'
```

**Output:**
```json
{
  "signals": [
    {
      "ticker": "AAPL",
      "signal_type": "BUY",
      "confidence_score": 0.82,
      "quantitative_rationale": "RSI saudável 50-70, momentum positivo, alinhado com overweight Tech",
      "relevant_metrics": {"RSI": 62, "Momentum21D": 3.2, "P/E": 28}
    },
    {
      "ticker": "XOM",
      "signal_type": "SELL", 
      "confidence_score": 0.75,
      "quantitative_rationale": "RSI overbought >75, momentum negativo, desalinhado com tese",
      "relevant_metrics": {"RSI": 78, "Momentum21D": -2.1}
    }
  ]
}
```

---

### **4️⃣ Portfolio Manager** (Executor)

**Quando**: Segunda a Sexta às 16:30 (pós-mercado)

**Input:**
- Tese atual
- Sinais do Alpha Hunter
- Estado atual do portfólio (posições, cash)
- Preços atuais

**Processo:**
```python
# app/agents/portfolio_manager.py

1. compute_portfolio_state(session)
   ├─ Lê tabela 'positions'
   ├─ Lê último preço de cada ativo
   ├─ Calcula equity total, cash disponível
   └─ Retorna PortfolioState

2. Filtra sinais de alta confiança (>= 0.55)
   └─ Seleciona top 25 tickers

3. compute_covariance_from_prices(session, tickers)
   ├─ Calcula matriz de covariância dos retornos
   └─ Usada para diversificação

4. size_positions_vol_parity(...)
   ├─ Algoritmo de alocação por paridade de volatilidade
   ├─ Respeita constraints da tese:
   │   ├─ Nenhum ativo > 15% do portfolio
   │   ├─ Manter min 5% em cash
   │   └─ Vol target de 18% anualizado
   └─ Retorna target shares para cada ticker

5. Monta prompt para LLM:
   """
   PORTFOLIO ATUAL:
   Cash: $50,000
   AAPL: 100 shares @ $180
   MSFT: 50 shares @ $400
   
   SINAIS:
   BUY AAPL (conf 0.82)
   SELL XOM (conf 0.75)
   
   TARGETS (vol-parity):
   AAPL: 120 shares (comprar +20)
   MSFT: 50 shares (manter)
   XOM: 0 shares (vender -30)
   
   Converta em ordens executáveis com justificativas.
   """

6. LLM gera ordens específicas

7. Cria OrderBatch com status PENDING
   └─ Cada Order tem: ticker, action (BUY/SELL), quantity, justification

8. Salva na tabela 'orders' e 'order_batches'
```

**Output:**
```json
{
  "orders": [
    {
      "ticker": "AAPL",
      "action": "BUY",
      "quantity": 20,
      "justification": "Aumentar exposição em Tech conforme tese, sinal forte 0.82"
    },
    {
      "ticker": "XOM", 
      "action": "SELL",
      "quantity": 30,
      "justification": "Reduzir Energy por momentum negativo e sobrecompra"
    }
  ]
}
```

---

### **5️⃣ Risk Guardian** (Guardião)

**Quando**: Segunda a Sexta às 09:20 (antes da execução hipotética)

**Input:**
- Último OrderBatch com status PENDING
- Tese atual (constraints)
- Estado do portfólio

**Processo:**
```python
# app/agents/risk_guardian.py

# É DETERMINISTICO (não usa LLM)

1. Busca último order_batch com status PENDING

2. _evaluate(session, orders, state, constraints)
   
   CHECK 1: Cash suficiente?
   ├─ Soma notional de todas ordens BUY
   ├─ Compara com cash disponível
   └─ Se insuficiente: VETO

   CHECK 2: Não vender mais do que tem?
   ├─ Para cada SELL order:
   ├─ Verifica quantity <= shares em positions
   └─ Se exceder: VETO

   CHECK 3: Concentração individual?
   ├─ Simula portfolio após executar ordens
   ├─ Para cada posição, calcula weight = value / total_equity
   ├─ Verifica se algum > max_single_asset_allocation_pct (15%)
   └─ Se exceder: VETO

   CHECK 4: Volatilidade projetada?
   ├─ Calcula covariance matrix
   ├─ Projeta portfolio volatility anualizada
   ├─ Compara com target_annual_volatility_pct (18%)
   └─ Se exceder: VETO

3. Se passou todos os checks:
   ├─ batch.status = APPROVED
   └─ Cada order.status = APPROVED

4. Se falhou algum check:
   ├─ batch.status = VETOED
   ├─ Cada order.status = VETOED
   └─ Log do motivo

5. Salva no banco
```

**Output:**
- Batch status: `APPROVED` ou `VETOED`
- Se vetoed, reason: "Insufficient cash" / "Concentration breach" / etc

---

## 🔌 Como o Backend API Se Conecta

### **FastAPI Server**

```python
# app/api/main.py

# Inicialização
app = FastAPI(title="Project Aethelred API")

# CORS para permitir frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
)

# Rotas principais:

@app.get("/api/portfolio/overview")
def get_portfolio_overview():
    with get_session() as session:
        state = compute_portfolio_state(session)
        positions = session.query(Position).all()
        # ... calcula métricas
        return {...}

@app.get("/api/signals")
def get_signals(limit: int = 50):
    with get_session() as session:
        signals = session.query(SignalRecord)\
            .order_by(desc(created_at))\
            .limit(limit).all()
        return {"signals": [...]}
```

**Rodando:**
```bash
poetry run python -m app.api.main

# Ou com uvicorn diretamente:
uvicorn app.api.main:app --reload
```

Acesse: http://localhost:8000/docs (Swagger UI interativo)

---

## 🎨 Como o Frontend Se Conecta

### **Next.js App**

```typescript
// frontend/src/lib/api.ts

// Cliente HTTP
const api = axios.create({
  baseURL: "http://localhost:8000",
});

// Funções helper
export const fetchPortfolioOverview = async () => {
  const response = await api.get("/api/portfolio/overview");
  return response.data;
};
```

```tsx
// frontend/src/app/page.tsx

export default function Dashboard() {
  const [data, setData] = useState(null);

  useEffect(() => {
    // Carrega dados ao montar
    loadData();
    
    // Auto-refresh a cada 5 segundos
    const interval = setInterval(loadData, 5000);
    return () => clearInterval(interval);
  }, []);

  const loadData = async () => {
    const portfolioData = await fetchPortfolioOverview();
    setData(portfolioData);
  };

  return (
    <div>
      <PortfolioOverview data={data} />
      <PerformanceChart />
      <PositionsTable positions={data?.positions} />
    </div>
  );
}
```

**Rodando:**
```bash
cd frontend
npm run dev
```

Acesse: http://localhost:3000

---

## 🗄️ Estrutura do Banco de Dados

### **Tabelas Principais**

```sql
-- Universo de ativos
securities (id, ticker, name, sector)

-- Preços históricos
price_data (id, ticker, date, open, high, low, close, volume)

-- Fundamentos
fundamental_data (id, ticker, period_end, pe, pb, debt_to_equity, revenue, net_income)

-- Macro economia
macro_series (id, series, date, value)  -- DGS10, CPIAUCSL, etc

-- Sentimento de notícias
news_sentiment (id, ticker, date, sentiment_score, summary)

-- Tese semanal do Strategist
theses (id, week_start_date, market_regime, sector_allocation_bias, factor_tilts, constraints, rationale)

-- Sinais do Alpha Hunter
signals (id, ticker, signal_type, confidence_score, quantitative_rationale, relevant_metrics, created_at)

-- Ordens do Portfolio Manager
order_batches (id, status, created_at)
orders (id, ticker, action, quantity, status, justification, batch_id)

-- Posições atuais
positions (id, ticker, shares, avg_cost)

-- Transações (futuro)
transactions (id, ticker, action, quantity, price, ts, order_id)

-- Histórico de cash
cash_ledger (id, delta, reason, ts)

-- Snapshots diários
portfolio_snapshots (id, date, total_value, cash, pnl, benchmark_value, volatility_annualized)
```

---

## 🚀 Fluxo Completo End-to-End

### **Cenário: Usuário inicia o sistema pela primeira vez**

```bash
# Terminal 1: Backend orchestrator
poetry run python -m app.main --migrate --run-once
```

**O que acontece:**

```
[2024-03-15 10:00:00] INFO | Ensuring database schema exists...
✅ Tabelas criadas (securities, price_data, theses, signals, orders, etc)

[2024-03-15 10:00:05] INFO | Running a one-shot simulation cycle...
[2024-03-15 10:00:05] INFO | Starting data ingestion...

📥 Data Ingestion (2-3 minutos)
├─ Baixando preços de AAPL, MSFT, AMZN... via yfinance
├─ 8,234 linhas inseridas em price_data
├─ Buscando FRED: DGS10, DGS2, CPIAUCSL, UNRATE
├─ 456 linhas inseridas em macro_series
└─ NewsAPI: 50 headlines, sentiment score: 0.12

[2024-03-15 10:03:12] INFO | Running Strategist agent (weekly)...

🧠 Strategist (30 segundos)
├─ Analisando performance: +0.0% (portfolio novo)
├─ Yield curve slope: -18bp (invertida)
├─ Sentiment: +0.12 (levemente positivo)
├─ LLM chamado (OpenAI gpt-4)
├─ Tese gerada: "Volatile Sideways"
└─ Thesis id=1 salva no banco

[2024-03-15 10:03:45] INFO | Running Alpha Hunter agent (daily)...

🎯 Alpha Hunter (45 segundos)
├─ Calculando RSI, MACD, SMA para 20 tickers
├─ Features preparadas: 20 linhas × 8 métricas
├─ LLM analisando features vs tese
├─ 15 sinais gerados (8 BUY, 7 SELL)
└─ Alpha Hunter produced 15 signals

[2024-03-15 10:04:32] INFO | Running Portfolio Manager agent (daily)...

💼 Portfolio Manager (30 segundos)
├─ Estado atual: Cash $100,000, 0 posições
├─ Sinais de alta confiança: 12
├─ Calculando covariância 12×12
├─ Sizing por vol-parity: target vol 18%
├─ Targets calculados: AAPL 120sh, MSFT 50sh, ...
├─ LLM convertendo em ordens
└─ PM emitted 8 orders in batch 1

[2024-03-15 10:05:05] INFO | Running Risk Guardian (pre-execution)...

🛡️ Risk Guardian (5 segundos)
├─ Verificando batch id=1 (8 orders)
├─ ✅ CHECK 1: Cash suficiente ($85,000 < $100,000)
├─ ✅ CHECK 2: Não vender posições inexistentes
├─ ✅ CHECK 3: Max concentração 14.2% < 15%
├─ ✅ CHECK 4: Vol projetada 16.8% < 18%
└─ Risk Guardian result: APPROVED

[2024-03-15 10:05:10] INFO | One-shot cycle complete.
```

---

```bash
# Terminal 2: Backend API
poetry run python -m app.api.main
```

```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

---

```bash
# Terminal 3: Frontend
cd frontend
npm run dev
```

```
  ▲ Next.js 14.2.0
  - Local:        http://localhost:3000

✓ Ready in 2.3s
```

---

### **Usuário abre http://localhost:3000**

```
1. Navegador carrega página React

2. useEffect() chama fetchPortfolioOverview()
   └─ GET http://localhost:8000/api/portfolio/overview

3. Backend:
   ├─ Lê table 'positions' (vazio ainda, pois ordens não foram executadas)
   ├─ Lê table 'portfolio_snapshots' (vazio)
   ├─ Retorna: cash=$100k, invested=$0, positions=[]

4. Dashboard renderiza:
   ├─ Cards: Total Value $100k, Cash $100k
   ├─ Chart: (vazio, sem histórico)
   ├─ Positions table: (vazio)
   
5. SignalsPanel chama fetchSignals()
   └─ GET http://localhost:8000/api/signals?limit=50
   └─ Retorna 15 sinais do Alpha Hunter
   └─ Renderiza grid de cards com BUY/SELL

6. ThesisCard chama fetchCurrentThesis()
   └─ GET http://localhost:8000/api/thesis/current
   └─ Mostra: "Volatile Sideways", overweight Tech, etc

7. AgentActivity chama fetchOrderBatches()
   └─ GET http://localhost:8000/api/orders/batches
   └─ Mostra: Batch #1 (8 orders, APPROVED)
```

---

## 🔄 Modo Contínuo (Produção)

```bash
# Sem --run-once
poetry run python -m app.main
```

```
[2024-03-15 10:00:00] INFO | Starting orchestrator schedules...
[2024-03-15 10:00:00] INFO | Orchestrator started.

📅 Agendas configuradas:
  ├─ ingest_daily_data:     M-F 18:00
  ├─ strategist_weekly:     SUN 16:00
  ├─ alpha_daily:           M-F 08:00
  ├─ pm_daily:              M-F 16:30
  └─ risk_pre_execution:    M-F 09:20

Type 'quit' to stop the orchestrator:
```

**Sistema fica rodando indefinidamente, executando jobs nos horários:**

```
Segunda 08:00 → Alpha Hunter cria novos sinais
Segunda 09:20 → Risk Guardian revisa último batch
Segunda 16:30 → Portfolio Manager cria novas ordens
Segunda 18:00 → Data Ingestion atualiza dados

...ciclo continua...

Domingo 16:00 → Strategist atualiza tese semanal
```

---

## 🔌 Comunicação entre Componentes

### **Redis Pub/Sub** (Mensageria)

```python
# app/orchestrator.py

class MessageBus:
    def __init__(self, url: str):
        self.redis = Redis.from_url(url)
    
    def publish(self, channel: str, payload: dict):
        self.redis.publish(channel, json.dumps(payload))

# Agentes publicam eventos:
self.bus.push_event("data.ready", {"message": "Daily data ingested"})
self.bus.push_event("thesis.weekly", {"id": thesis.id})
self.bus.push_event("alpha.signals", {"count": len(signals)})
self.bus.push_event("pm.orders", {"batch_id": batch.id})
self.bus.push_event("risk.review", {"status": status})
```

**Para que serve:**
- Desacoplamento entre agentes
- Logs estruturados de eventos
- Futuro: WebSocket para real-time no frontend

---

## 📦 Dependências Críticas

### **Python (Backend)**
- **FastAPI**: Web framework REST API
- **SQLAlchemy**: ORM para banco de dados
- **Pydantic**: Validação de dados estruturados
- **APScheduler**: Cron jobs (agendamento)
- **Redis**: Message broker
- **yfinance**: Dados de mercado
- **pandas/numpy**: Processamento numérico
- **OpenAI**: LLM para agentes

### **Node/TypeScript (Frontend)**
- **Next.js**: Framework React SSR
- **Tailwind CSS**: Estilização
- **Framer Motion**: Animações
- **Recharts**: Gráficos
- **Axios**: Cliente HTTP
- **Lucide React**: Ícones

---

## 🎛️ Variáveis de Ambiente

```bash
# .env (backend)

DATABASE_URL=postgresql+psycopg://user:pass@localhost:5432/aethelred
REDIS_URL=redis://localhost:6379/0

OPENAI_API_KEY=sk-...           # Para LLMs
FRED_API_KEY=abc123             # Para dados macro
NEWS_API_KEY=newsapi-...        # Para sentiment
SEC_USER_AGENT=seu@email.com    # Para SEC EDGAR

TIMEZONE=America/New_York       # Horários do mercado
LLM_DISABLED=false              # true = modo deterministico
DEBUG=false
```

```bash
# .env (frontend)

NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 🧪 Testando o Sistema

```bash
# 1. Testar apenas backend
poetry run pytest -v

# 2. Testar ciclo completo
poetry run python -m app.main --migrate --run-once

# 3. Testar API manualmente
curl http://localhost:8000/api/portfolio/overview

# 4. Testar frontend
cd frontend
npm run build   # verifica erros TypeScript
```

---

## 🐛 Debug e Logs

### **Ver o que cada agente está fazendo:**

```python
# Logs estruturados
import logging
logging.basicConfig(level=logging.DEBUG)

# Saída:
# 2024-03-15 10:00:00 | INFO | app.orchestrator | Starting data ingestion...
# 2024-03-15 10:00:05 | DEBUG | app.services.data_ingestion | Downloading prices for 20 tickers
# 2024-03-15 10:00:45 | INFO | app.agents.strategist | Strategist completed, thesis id=1
```

### **Inspecionar banco de dados:**

```bash
# Via psql
psql postgresql://user:pass@localhost:5432/aethelred

# Queries úteis
SELECT * FROM theses ORDER BY created_at DESC LIMIT 1;
SELECT ticker, signal_type, confidence_score FROM signals ORDER BY created_at DESC LIMIT 10;
SELECT * FROM orders WHERE batch_id = 1;
```

---

## 🎯 Resumo do Fluxo

```
DADOS → ESTRATÉGIA → SINAIS → ORDENS → VALIDAÇÃO → (EXECUÇÃO)

1. Data Ingestion busca preços, macro, news
2. Strategist analisa contexto e cria tese semanal
3. Alpha Hunter calcula features técnicas e gera sinais
4. Portfolio Manager converte sinais em ordens (vol-parity)
5. Risk Guardian valida constraints e aprova/veta
6. (Futuro: Executor simula fills e atualiza positions)
7. API REST expõe tudo via endpoints
8. Frontend consome API e renderiza dashboard interativo
```

**É um sistema autônomo end-to-end que simula um hedge fund quantitativo! 🚀**

