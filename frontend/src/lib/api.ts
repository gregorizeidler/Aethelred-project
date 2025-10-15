import axios from "axios";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE,
  timeout: 10000,
  headers: {
    "Content-Type": "application/json",
  },
});

export const fetchPortfolioOverview = async () => {
  const response = await api.get("/api/portfolio/overview");
  return response.data;
};

export const fetchPerformance = async (days: number = 90) => {
  const response = await api.get(`/api/portfolio/performance?days=${days}`);
  return response.data;
};

export const fetchSignals = async (limit: number = 50) => {
  const response = await api.get(`/api/signals?limit=${limit}`);
  return response.data;
};

export const fetchOrders = async (limit: number = 100) => {
  const response = await api.get(`/api/orders?limit=${limit}`);
  return response.data;
};

export const fetchOrderBatches = async (limit: number = 20) => {
  const response = await api.get(`/api/orders/batches?limit=${limit}`);
  return response.data;
};

export const fetchCurrentThesis = async () => {
  const response = await api.get("/api/thesis/current");
  return response.data;
};

export const fetchThesisHistory = async (limit: number = 10) => {
  const response = await api.get(`/api/thesis/history?limit=${limit}`);
  return response.data;
};

export const fetchTickerPrices = async (ticker: string, days: number = 90) => {
  const response = await api.get(`/api/market/prices/${ticker}?days=${days}`);
  return response.data;
};

export const fetchMarketSentiment = async (days: number = 30) => {
  const response = await api.get(`/api/market/sentiment?days=${days}`);
  return response.data;
};

export const fetchMacroData = async (series?: string) => {
  const url = series ? `/api/market/macro?series=${series}` : "/api/market/macro";
  const response = await api.get(url);
  return response.data;
};

export const fetchSystemStats = async () => {
  const response = await api.get("/api/stats/summary");
  return response.data;
};

export const fetchRiskMetrics = async () => {
  const response = await api.get("/api/portfolio/risk-metrics");
  return response.data;
};

export const runBacktest = async (startDate: string, endDate: string, initialCapital: number) => {
  const response = await api.post(
    `/api/backtest/run?start_date=${startDate}&end_date=${endDate}&initial_capital=${initialCapital}`
  );
  return response.data;
};

export const fetchCorrelationMatrix = async (days: number = 90) => {
  const response = await api.get(`/api/portfolio/correlation?days=${days}`);
  return response.data;
};

