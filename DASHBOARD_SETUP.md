# 🚀 Dashboard Setup Guide

Guia completo para configurar e executar o dashboard avançado do Project Aethelred.

## 📋 Pré-requisitos

### 1. Python 3.11+
```bash
python --version  # deve ser 3.11 ou superior
```

### 2. Poetry (Gerenciador de dependências Python)
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

### 3. Node.js 18+ e npm
```bash
node --version  # deve ser 18 ou superior
npm --version
```

### 4. Banco de Dados (escolha uma opção)

**Opção A - Docker (Recomendado):**
```bash
docker compose up -d db redis
```

**Opção B - PostgreSQL local:**
```bash
# macOS
brew install postgresql redis
brew services start postgresql
brew services start redis

# Linux
sudo apt-get install postgresql redis-server
sudo systemctl start postgresql redis-server
```

---

## 🔧 Instalação Rápida

### Método 1: Script Automático (Recomendado)

```bash
# Tornar o script executável
chmod +x start_dashboard.sh

# Executar
./start_dashboard.sh
```

O script irá:
- ✅ Iniciar o backend FastAPI na porta 8000
- ✅ Instalar dependências do frontend (se necessário)
- ✅ Iniciar o Next.js na porta 3000
- ✅ Abrir ambos os serviços

### Método 2: Manual

#### Backend (Terminal 1)

```bash
# 1. Instalar dependências Python
poetry install

# 2. Configurar variáveis de ambiente
cp .env.example .env
# Editar .env com suas credenciais

# 3. Criar schema do banco
poetry run python -m app.main --migrate

# 4. Iniciar API
poetry run python -m app.api.main
```

Backend estará em: **http://localhost:8000**

#### Frontend (Terminal 2)

```bash
# 1. Entrar na pasta frontend
cd frontend

# 2. Instalar dependências
npm install

# 3. Configurar variáveis
cp .env.example .env
# Verificar se NEXT_PUBLIC_API_URL=http://localhost:8000

# 4. Iniciar dev server
npm run dev
```

Frontend estará em: **http://localhost:3000**

---

## 🎨 Estrutura do Dashboard

### Páginas Principais

1. **Overview** (`/`) 
   - Cards de métricas principais
   - Gráfico de performance
   - Tabela de posições
   - Tese de investimento atual
   - Atividade dos agentes

2. **Signals** 
   - Lista de sinais de trading
   - Filtros por tipo (BUY/SELL)
   - Métricas detalhadas
   - Níveis de confiança

3. **Positions**
   - Tabela detalhada de holdings
   - P&L por posição
   - Pesos no portfólio
   - Gráficos individuais

4. **Agents**
   - Status de cada agente
   - Histórico de decisões
   - Métricas de performance

5. **Performance**
   - Gráficos históricos avançados
   - Comparação com benchmarks
   - Análise de risco
   - Drawdown tracking

---

## 🔌 Endpoints da API

O backend expõe os seguintes endpoints:

### Portfolio
- `GET /api/portfolio/overview` - Visão geral do portfólio
- `GET /api/portfolio/performance?days=90` - Performance histórica

### Sinais & Ordens
- `GET /api/signals?limit=50` - Sinais de trading
- `GET /api/orders?limit=100` - Histórico de ordens
- `GET /api/orders/batches?limit=20` - Batches de ordens

### Tese & Estratégia
- `GET /api/thesis/current` - Tese de investimento atual
- `GET /api/thesis/history?limit=10` - Histórico de teses

### Dados de Mercado
- `GET /api/market/prices/{ticker}?days=90` - Preços históricos
- `GET /api/market/sentiment?days=30` - Sentimento de mercado
- `GET /api/market/macro?series=DGS10` - Dados macroeconômicos

### Estatísticas
- `GET /api/stats/summary` - Estatísticas do sistema

Documentação interativa: **http://localhost:8000/docs**

---

## 🎭 Componentes Principais

### 1. PortfolioOverview
Cards animados com métricas principais:
- Total Value
- Cash disponível
- Valor investido
- Volatilidade

### 2. PerformanceChart
Gráfico de área com:
- Performance do portfólio
- Benchmark (S&P 500)
- Seletor de timeframe (1M, 3M, 6M, 1Y)

### 3. PositionsTable
Tabela interativa com:
- Holdings atuais
- P&L por posição
- Peso no portfólio
- Preço médio vs atual

### 4. SignalsPanel
Grid de cards com:
- Sinais de BUY/SELL
- Níveis de confiança
- Rationale quantitativo
- Métricas relevantes

### 5. ThesisCard
Card com:
- Regime de mercado
- Bias setorial
- Factor tilts
- Constraints de risco

### 6. AgentActivity
Timeline de:
- Batches de ordens
- Status (APPROVED/VETOED)
- Preview das ordens
- Timestamps

---

## 🎨 Customização

### Cores e Tema

Edite `frontend/tailwind.config.ts`:

```typescript
colors: {
  primary: { 500: "#0ea5e9" },  // Azul
  success: { 500: "#22c55e" },  // Verde
  danger: { 500: "#ef4444" },   // Vermelho
}
```

### Animações

Componentes usam Framer Motion. Para ajustar:

```tsx
<motion.div
  initial={{ opacity: 0, y: 20 }}
  animate={{ opacity: 1, y: 0 }}
  transition={{ duration: 0.5 }}
>
```

### Auto-refresh

Ajuste os intervalos em cada componente:

```tsx
useEffect(() => {
  loadData();
  const interval = setInterval(loadData, 5000); // 5 segundos
  return () => clearInterval(interval);
}, []);
```

---

## 🐛 Troubleshooting

### Erro: "Cannot connect to API"

**Solução:**
```bash
# Verificar se backend está rodando
curl http://localhost:8000/

# Se não estiver, iniciar:
poetry run python -m app.api.main
```

### Erro: "Module not found"

**Backend:**
```bash
poetry install
```

**Frontend:**
```bash
cd frontend
npm install
```

### Erro: "Database connection failed"

**Verificar PostgreSQL:**
```bash
# Docker
docker compose ps

# Local
pg_isready
```

**Verificar DATABASE_URL em `.env`:**
```
DATABASE_URL=postgresql+psycopg://user:pass@localhost:5432/aethelred
```

### Erro: "Redis connection refused"

**Verificar Redis:**
```bash
# Docker
docker compose ps redis

# Local
redis-cli ping  # deve retornar PONG
```

### Frontend não atualiza automaticamente

1. Limpar cache:
```bash
cd frontend
rm -rf .next node_modules
npm install
npm run dev
```

2. Verificar CORS no backend (`app/api/main.py`):
```python
allow_origins=["http://localhost:3000"]
```

---

## 📊 Dados de Exemplo

Se o banco estiver vazio, rode um ciclo de simulação:

```bash
poetry run python -m app.main --migrate --run-once
```

Isso irá:
1. ✅ Criar schema do banco
2. ✅ Ingerir dados de mercado
3. ✅ Gerar tese semanal
4. ✅ Criar sinais de trading
5. ✅ Gerar ordens
6. ✅ Revisar com Risk Guardian

---

## 🚀 Deploy em Produção

### Backend (Railway / Render / Fly.io)

```bash
# Build
poetry export -f requirements.txt --output requirements.txt

# Comando de start
uvicorn app.api.main:app --host 0.0.0.0 --port $PORT
```

### Frontend (Vercel / Netlify)

```bash
cd frontend
npm run build

# Vercel
vercel deploy

# Netlify
netlify deploy --prod
```

### Docker Compose (Completo)

```bash
docker compose up -d
```

Acesse:
- Backend: http://localhost:8000
- Frontend: http://localhost:3000

---

## 📖 Recursos Adicionais

- **Next.js Docs**: https://nextjs.org/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Tailwind CSS**: https://tailwindcss.com/docs
- **Framer Motion**: https://www.framer.com/motion/
- **Recharts**: https://recharts.org/

---

## 💡 Próximos Passos

Depois de tudo funcionando, você pode:

1. ✅ Adicionar autenticação (JWT)
2. ✅ Implementar WebSocket para real-time
3. ✅ Criar mais páginas (Settings, Reports, etc)
4. ✅ Adicionar testes (Jest, Pytest)
5. ✅ Configurar CI/CD
6. ✅ Deploy em produção

---

## 🤝 Suporte

Se encontrar problemas:

1. Verificar logs do backend
2. Verificar console do navegador (F12)
3. Conferir configuração em `.env`
4. Verificar se todas as portas estão livres (8000, 3000)

**Happy Trading! 📈**

