"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { PlayCircle, Settings, TrendingUp, AlertCircle } from "lucide-react";
import { runBacktest } from "@/lib/api";

export default function BacktestPanel() {
  const [config, setConfig] = useState({
    startDate: "2024-01-01",
    endDate: "2024-10-01",
    initialCapital: 100000,
  });
  const [results, setResults] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const executeBacktest = async () => {
    setLoading(true);
    try {
      const result = await runBacktest(config.startDate, config.endDate, config.initialCapital);
      setResults(result);
    } catch (error) {
      console.error("Backtest failed:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-6"
    >
      {/* Header */}
      <div className="flex items-center space-x-3">
        <div className="p-2 bg-gradient-to-br from-blue-500 to-cyan-500 rounded-lg">
          <PlayCircle className="w-6 h-6 text-white" />
        </div>
        <div>
          <h2 className="text-2xl font-bold text-white">Backtest Strategy</h2>
          <p className="text-gray-400">Test your strategy on historical data</p>
        </div>
      </div>

      {/* Configuration */}
      <div className="glass rounded-xl p-6">
        <div className="flex items-center space-x-2 mb-4">
          <Settings className="w-5 h-5 text-blue-400" />
          <h3 className="text-lg font-bold text-white">Configuration</h3>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Start Date
            </label>
            <input
              type="date"
              value={config.startDate}
              onChange={(e) => setConfig({ ...config, startDate: e.target.value })}
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-white focus:border-blue-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              End Date
            </label>
            <input
              type="date"
              value={config.endDate}
              onChange={(e) => setConfig({ ...config, endDate: e.target.value })}
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-white focus:border-blue-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Initial Capital ($)
            </label>
            <input
              type="number"
              value={config.initialCapital}
              onChange={(e) => setConfig({ ...config, initialCapital: parseFloat(e.target.value) })}
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-white focus:border-blue-500 focus:outline-none"
            />
          </div>
        </div>

        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          onClick={executeBacktest}
          disabled={loading}
          className="mt-6 w-full bg-gradient-to-r from-blue-600 to-cyan-600 text-white font-bold py-3 px-6 rounded-lg hover:from-blue-700 hover:to-cyan-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? (
            <span className="flex items-center justify-center">
              <div className="animate-spin rounded-full h-5 w-5 border-2 border-white border-t-transparent mr-2" />
              Running Backtest...
            </span>
          ) : (
            <span className="flex items-center justify-center">
              <PlayCircle className="w-5 h-5 mr-2" />
              Run Backtest
            </span>
          )}
        </motion.button>
      </div>

      {/* Results */}
      {results && (
        <div className="glass rounded-xl p-6">
          <div className="flex items-center space-x-2 mb-6">
            <TrendingUp className="w-5 h-5 text-green-400" />
            <h3 className="text-lg font-bold text-white">Results</h3>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {results.metrics && Object.entries(results.metrics).slice(0, 8).map(([key, value]: [string, any]) => (
              <div key={key} className="bg-gray-800/50 rounded-lg p-4">
                <div className="text-sm text-gray-400 mb-1">
                  {key.replace(/_/g, " ").replace(/\b\w/g, (l: string) => l.toUpperCase())}
                </div>
                <div className="text-xl font-bold text-white">
                  {typeof value === "number"
                    ? value > 1
                      ? value.toFixed(2)
                      : `${(value * 100).toFixed(2)}%`
                    : value}
                </div>
              </div>
            ))}
          </div>

          {results.metrics.sharpe_ratio < 1 && (
            <div className="mt-4 flex items-start space-x-2 p-4 bg-yellow-900/20 border border-yellow-500/30 rounded-lg">
              <AlertCircle className="w-5 h-5 text-yellow-400 mt-0.5" />
              <div>
                <div className="font-medium text-yellow-400">Low Sharpe Ratio</div>
                <div className="text-sm text-gray-300">
                  Consider adjusting your strategy parameters to improve risk-adjusted returns.
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </motion.div>
  );
}
