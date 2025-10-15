"use client";

import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Target, TrendingUp, TrendingDown, Sparkles, Filter } from "lucide-react";
import { fetchSignals } from "@/lib/api";

interface Signal {
  id: number;
  ticker: string;
  signal_type: string;
  confidence: number;
  rationale: string;
  metrics: any;
  created_at: string;
}

export default function SignalsPanel() {
  const [signals, setSignals] = useState<Signal[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<"ALL" | "BUY" | "SELL">("ALL");

  useEffect(() => {
    loadSignals();
    const interval = setInterval(loadSignals, 10000);
    return () => clearInterval(interval);
  }, []);

  const loadSignals = async () => {
    try {
      const data = await fetchSignals(100);
      setSignals(data.signals);
    } catch (error) {
      console.error("Failed to load signals:", error);
    } finally {
      setLoading(false);
    }
  };

  const filteredSignals = signals.filter(
    (s) => filter === "ALL" || s.signal_type === filter
  );

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass rounded-xl p-6"
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-gradient-to-br from-yellow-500 to-orange-500 rounded-lg">
            <Target className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="text-xl font-bold text-white">Trade Signals</h3>
            <p className="text-gray-400 text-sm">Alpha Hunter recommendations</p>
          </div>
        </div>

        {/* Filter */}
        <div className="flex items-center space-x-2">
          <Filter className="w-4 h-4 text-gray-400" />
          {["ALL", "BUY", "SELL"].map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f as any)}
              className={`
                px-4 py-2 rounded-lg font-medium text-sm transition-all
                ${
                  filter === f
                    ? "bg-gradient-to-r from-yellow-600 to-orange-600 text-white"
                    : "bg-gray-800 text-gray-400 hover:bg-gray-700"
                }
              `}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      {/* Signals Grid */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="bg-gray-800 rounded-lg p-4 animate-pulse">
              <div className="h-4 bg-gray-700 rounded w-1/2 mb-3" />
              <div className="h-3 bg-gray-700 rounded w-3/4" />
            </div>
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 max-h-[600px] overflow-y-auto pr-2">
          <AnimatePresence>
            {filteredSignals.map((signal, index) => (
              <motion.div
                key={signal.id}
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.9 }}
                transition={{ delay: index * 0.05 }}
                whileHover={{ scale: 1.03, y: -4 }}
                className={`
                  relative rounded-lg p-5 border-2 transition-all cursor-pointer
                  ${
                    signal.signal_type === "BUY"
                      ? "bg-green-900/20 border-green-500/50 hover:border-green-500"
                      : "bg-red-900/20 border-red-500/50 hover:border-red-500"
                  }
                `}
              >
                {/* Badge */}
                <div className="absolute top-3 right-3">
                  <div
                    className={`
                      px-3 py-1 rounded-full text-xs font-bold flex items-center space-x-1
                      ${
                        signal.signal_type === "BUY"
                          ? "bg-green-500 text-white"
                          : "bg-red-500 text-white"
                      }
                    `}
                  >
                    {signal.signal_type === "BUY" ? (
                      <TrendingUp className="w-3 h-3" />
                    ) : (
                      <TrendingDown className="w-3 h-3" />
                    )}
                    <span>{signal.signal_type}</span>
                  </div>
                </div>

                {/* Ticker */}
                <div className="mb-3">
                  <h4 className="text-2xl font-bold text-white">{signal.ticker}</h4>
                  <div className="flex items-center space-x-1 mt-1">
                    <Sparkles className="w-3 h-3 text-yellow-400" />
                    <span className="text-sm text-gray-400">
                      Confidence: {(signal.confidence * 100).toFixed(0)}%
                    </span>
                  </div>
                </div>

                {/* Rationale */}
                <p className="text-sm text-gray-300 mb-3 line-clamp-3">
                  {signal.rationale}
                </p>

                {/* Metrics */}
                {signal.metrics && (
                  <div className="space-y-1">
                    {Object.entries(signal.metrics).slice(0, 3).map(([key, value]: [string, any]) => (
                      <div key={key} className="flex justify-between text-xs">
                        <span className="text-gray-400">{key}:</span>
                        <span className="text-white font-medium">
                          {typeof value === "number" ? value.toFixed(2) : value}
                        </span>
                      </div>
                    ))}
                  </div>
                )}

                {/* Timestamp */}
                <div className="mt-3 pt-3 border-t border-gray-700">
                  <span className="text-xs text-gray-500">
                    {new Date(signal.created_at).toLocaleString()}
                  </span>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
        </div>
      )}
    </motion.div>
  );
}

