"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Brain, Sparkles, Play, AlertCircle } from "lucide-react";
import axios from "axios";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function MLSignalsPanel() {
  const [loading, setLoading] = useState(false);
  const [signals, setSignals] = useState<any[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [minConfidence, setMinConfidence] = useState(0.65);

  const generateSignals = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await axios.post(
        `${API_BASE}/api/ml/generate-signals`,
        null,
        {
          params: {
            min_confidence: minConfidence,
          },
        }
      );
      
      setSignals(response.data.signals);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to generate ML signals");
    } finally {
      setLoading(false);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass rounded-xl p-6"
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-gradient-to-br from-purple-500 to-pink-500 rounded-lg">
            <Brain className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="text-xl font-bold text-white">ML Signal Generator</h3>
            <p className="text-gray-400 text-sm">Random Forest predictions</p>
          </div>
        </div>
        
        {/* Confidence Slider */}
        <div className="flex items-center space-x-3">
          <span className="text-sm text-gray-400">Min Confidence:</span>
          <input
            type="range"
            min="0.5"
            max="0.9"
            step="0.05"
            value={minConfidence}
            onChange={(e) => setMinConfidence(parseFloat(e.target.value))}
            className="w-32"
          />
          <span className="text-sm font-medium text-white">{(minConfidence * 100).toFixed(0)}%</span>
        </div>
      </div>

      {/* Generate Button */}
      <button
        onClick={generateSignals}
        disabled={loading}
        className="w-full flex items-center justify-center space-x-2 px-6 py-3 bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 rounded-lg font-medium text-white transition-all disabled:opacity-50 mb-6"
      >
        {loading ? (
          <>
            <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
            <span>Training Model...</span>
          </>
        ) : (
          <>
            <Play className="w-5 h-5" />
            <span>Generate ML Signals</span>
          </>
        )}
      </button>

      {/* Error */}
      {error && (
        <div className="mb-4 p-4 bg-red-900/30 border border-red-500/50 rounded-lg flex items-center space-x-2">
          <AlertCircle className="w-5 h-5 text-red-400" />
          <span className="text-red-400">{error}</span>
        </div>
      )}

      {/* Signals Grid */}
      {signals.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {signals.map((signal, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: index * 0.05 }}
              className={`
                p-4 rounded-lg border-2 transition-all
                ${
                  signal.signal_type === "BUY"
                    ? "bg-green-900/20 border-green-500/50"
                    : signal.signal_type === "SELL"
                    ? "bg-red-900/20 border-red-500/50"
                    : "bg-gray-800/20 border-gray-500/50"
                }
              `}
            >
              {/* Ticker & Signal */}
              <div className="flex items-center justify-between mb-3">
                <h4 className="text-xl font-bold text-white">{signal.ticker}</h4>
                <span
                  className={`
                    px-3 py-1 rounded-full text-xs font-bold
                    ${
                      signal.signal_type === "BUY"
                        ? "bg-green-500 text-white"
                        : signal.signal_type === "SELL"
                        ? "bg-red-500 text-white"
                        : "bg-gray-500 text-white"
                    }
                  `}
                >
                  {signal.signal_type}
                </span>
              </div>

              {/* Confidence */}
              <div className="flex items-center space-x-2 mb-3">
                <Sparkles className="w-4 h-4 text-yellow-400" />
                <span className="text-sm text-gray-400">
                  Confidence: {(signal.confidence * 100).toFixed(1)}%
                </span>
              </div>

              {/* Model */}
              <div className="text-xs text-gray-500 mb-3">
                Model: {signal.model_type}
              </div>

              {/* Features */}
              <div className="space-y-1 text-xs">
                {Object.entries(signal.features || {}).slice(0, 3).map(([key, value]: [string, any]) => (
                  <div key={key} className="flex justify-between">
                    <span className="text-gray-400">{key}:</span>
                    <span className="text-white font-medium">
                      {typeof value === "number" ? value.toFixed(3) : value}
                    </span>
                  </div>
                ))}
              </div>
            </motion.div>
          ))}
        </div>
      )}

      {signals.length === 0 && !loading && (
        <div className="text-center py-8 text-gray-400">
          <Brain className="w-12 h-12 mx-auto mb-3 opacity-50" />
          <p>Click "Generate ML Signals" to train model and get predictions</p>
        </div>
      )}
    </motion.div>
  );
}

