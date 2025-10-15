"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Shield, TrendingDown, Activity, Target, AlertTriangle, BarChart3 } from "lucide-react";
import { fetchRiskMetrics } from "@/lib/api";

interface RiskMetrics {
  sharpe_ratio: number;
  sortino_ratio: number;
  max_drawdown: number;
  volatility: number;
  beta: number;
  var_95: number;
}

export default function RiskMetrics() {
  const [metrics, setMetrics] = useState<RiskMetrics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadMetrics();
    const interval = setInterval(loadMetrics, 60000); // 1 min
    return () => clearInterval(interval);
  }, []);

  const loadMetrics = async () => {
    try {
      const data = await fetchRiskMetrics();
      setMetrics(data);
    } catch (error) {
      console.error("Failed to load risk metrics:", error);
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (value: number, metric: string) => {
    switch (metric) {
      case "sharpe":
      case "sortino":
        return value > 1.5 ? "text-green-400" : value > 1 ? "text-yellow-400" : "text-red-400";
      case "drawdown":
        return value > -0.1 ? "text-green-400" : value > -0.2 ? "text-yellow-400" : "text-red-400";
      case "volatility":
        return value < 0.15 ? "text-green-400" : value < 0.25 ? "text-yellow-400" : "text-red-400";
      default:
        return "text-white";
    }
  };

  const riskCards = metrics ? [
    {
      title: "Sharpe Ratio",
      value: metrics.sharpe_ratio.toFixed(2),
      description: "Risk-adjusted return",
      icon: Target,
      color: getRiskColor(metrics.sharpe_ratio, "sharpe"),
      bgGradient: "from-blue-500 to-cyan-500",
    },
    {
      title: "Sortino Ratio",
      value: metrics.sortino_ratio.toFixed(2),
      description: "Downside risk-adjusted",
      icon: Activity,
      color: getRiskColor(metrics.sortino_ratio, "sortino"),
      bgGradient: "from-purple-500 to-pink-500",
    },
    {
      title: "Max Drawdown",
      value: `${(metrics.max_drawdown * 100).toFixed(1)}%`,
      description: "Largest peak-to-trough decline",
      icon: TrendingDown,
      color: getRiskColor(metrics.max_drawdown, "drawdown"),
      bgGradient: "from-red-500 to-orange-500",
    },
    {
      title: "Volatility",
      value: `${(metrics.volatility * 100).toFixed(1)}%`,
      description: "Annualized standard deviation",
      icon: AlertTriangle,
      color: getRiskColor(metrics.volatility, "volatility"),
      bgGradient: "from-yellow-500 to-amber-500",
    },
    {
      title: "Beta",
      value: metrics.beta.toFixed(2),
      description: "Market correlation",
      icon: BarChart3,
      color: "text-white",
      bgGradient: "from-indigo-500 to-purple-500",
    },
    {
      title: "VaR (95%)",
      value: `${(metrics.var_95 * 100).toFixed(1)}%`,
      description: "Value at Risk (1-day, 95%)",
      icon: Shield,
      color: "text-white",
      bgGradient: "from-teal-500 to-emerald-500",
    },
  ] : [];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-6"
    >
      {/* Header */}
      <div className="flex items-center space-x-3">
        <div className="p-2 bg-gradient-to-br from-red-500 to-orange-500 rounded-lg">
          <Shield className="w-6 h-6 text-white" />
        </div>
        <div>
          <h2 className="text-2xl font-bold text-white">Risk Metrics</h2>
          <p className="text-gray-400">Portfolio risk analysis and metrics</p>
        </div>
      </div>

      {/* Risk Cards Grid */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="glass rounded-xl p-6 animate-pulse">
              <div className="h-24 bg-gray-700 rounded" />
            </div>
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {riskCards.map((card, index) => {
            const Icon = card.icon;
            return (
              <motion.div
                key={card.title}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                whileHover={{ scale: 1.02, y: -4 }}
                className="glass rounded-xl p-6 cursor-pointer transition-all"
              >
                <div className="flex items-start justify-between mb-4">
                  <div className={`p-3 bg-gradient-to-br ${card.bgGradient} rounded-lg`}>
                    <Icon className="w-6 h-6 text-white" />
                  </div>
                  <div className={`text-3xl font-bold ${card.color}`}>
                    {card.value}
                  </div>
                </div>
                <h3 className="text-lg font-bold text-white mb-1">{card.title}</h3>
                <p className="text-sm text-gray-400">{card.description}</p>
              </motion.div>
            );
          })}
        </div>
      )}

      {/* Risk Interpretation */}
      <div className="glass rounded-xl p-6">
        <h3 className="text-lg font-bold text-white mb-4">Risk Interpretation</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          <div className="space-y-2">
            <p className="text-gray-300">
              <span className="font-medium text-white">Sharpe Ratio:</span>
              {" "}{metrics && metrics.sharpe_ratio > 1.5 ? "Excellent" : metrics && metrics.sharpe_ratio > 1 ? "Good" : "Needs improvement"}
              {" "}risk-adjusted returns
            </p>
            <p className="text-gray-300">
              <span className="font-medium text-white">Max Drawdown:</span>
              {" "}Portfolio can decline up to {metrics && (metrics.max_drawdown * 100).toFixed(1)}% from peak
            </p>
            <p className="text-gray-300">
              <span className="font-medium text-white">Beta:</span>
              {" "}{metrics && metrics.beta < 1 ? "Less volatile" : "More volatile"} than market
            </p>
          </div>
          <div className="space-y-2">
            <p className="text-gray-300">
              <span className="font-medium text-white">Sortino Ratio:</span>
              {" "}Focuses on downside risk only
            </p>
            <p className="text-gray-300">
              <span className="font-medium text-white">Volatility:</span>
              {" "}{metrics && (metrics.volatility * 100).toFixed(1)}% annualized price swings
            </p>
            <p className="text-gray-300">
              <span className="font-medium text-white">VaR:</span>
              {" "}95% chance loss won't exceed {metrics && (metrics.var_95 * 100).toFixed(1)}% in 1 day
            </p>
          </div>
        </div>
      </div>
    </motion.div>
  );
}

