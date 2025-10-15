"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Brain, TrendingUp, Shield, Target } from "lucide-react";
import { fetchCurrentThesis } from "@/lib/api";

export default function ThesisCard() {
  const [thesis, setThesis] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadThesis();
  }, []);

  const loadThesis = async () => {
    try {
      const data = await fetchCurrentThesis();
      setThesis(data);
    } catch (error) {
      console.error("Failed to load thesis:", error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="glass rounded-xl p-6 animate-pulse">
        <div className="h-6 bg-gray-700 rounded w-3/4 mb-4" />
        <div className="space-y-2">
          <div className="h-4 bg-gray-700 rounded w-full" />
          <div className="h-4 bg-gray-700 rounded w-5/6" />
        </div>
      </div>
    );
  }

  if (!thesis) {
    return (
      <div className="glass rounded-xl p-6">
        <p className="text-gray-400">No thesis available</p>
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="glass rounded-xl p-6 h-full"
    >
      {/* Header */}
      <div className="flex items-center space-x-3 mb-4">
        <div className="p-2 bg-gradient-to-br from-indigo-500 to-purple-500 rounded-lg">
          <Brain className="w-5 h-5 text-white" />
        </div>
        <div>
          <h3 className="text-lg font-bold text-white">Investment Thesis</h3>
          <p className="text-gray-400 text-xs">
            Week of {new Date(thesis.week_start).toLocaleDateString()}
          </p>
        </div>
      </div>

      {/* Market Regime */}
      <div className="mb-4 p-3 bg-gradient-to-r from-indigo-900/30 to-purple-900/30 rounded-lg border border-indigo-500/30">
        <div className="flex items-center space-x-2 mb-1">
          <TrendingUp className="w-4 h-4 text-indigo-400" />
          <span className="text-xs font-medium text-gray-400">Market Regime</span>
        </div>
        <p className="text-white font-bold">{thesis.market_regime}</p>
      </div>

      {/* Sector Allocation */}
      <div className="mb-4">
        <div className="flex items-center space-x-2 mb-2">
          <Target className="w-4 h-4 text-purple-400" />
          <span className="text-xs font-medium text-gray-400">Sector Bias</span>
        </div>
        <div className="space-y-2">
          {thesis.sector_allocation?.overweight?.length > 0 && (
            <div>
              <span className="text-xs text-green-400">Overweight:</span>
              <div className="flex flex-wrap gap-1 mt-1">
                {thesis.sector_allocation.overweight.map((sector: string) => (
                  <span
                    key={sector}
                    className="px-2 py-1 bg-green-900/30 text-green-400 text-xs rounded-full border border-green-500/30"
                  >
                    {sector}
                  </span>
                ))}
              </div>
            </div>
          )}
          {thesis.sector_allocation?.underweight?.length > 0 && (
            <div>
              <span className="text-xs text-red-400">Underweight:</span>
              <div className="flex flex-wrap gap-1 mt-1">
                {thesis.sector_allocation.underweight.map((sector: string) => (
                  <span
                    key={sector}
                    className="px-2 py-1 bg-red-900/30 text-red-400 text-xs rounded-full border border-red-500/30"
                  >
                    {sector}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Factor Tilts */}
      {thesis.factor_tilts?.length > 0 && (
        <div className="mb-4">
          <div className="flex items-center space-x-2 mb-2">
            <Shield className="w-4 h-4 text-cyan-400" />
            <span className="text-xs font-medium text-gray-400">Factor Tilts</span>
          </div>
          <div className="flex flex-wrap gap-1">
            {thesis.factor_tilts.map((factor: string) => (
              <span
                key={factor}
                className="px-2 py-1 bg-cyan-900/30 text-cyan-400 text-xs rounded-full border border-cyan-500/30"
              >
                {factor}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Constraints */}
      {thesis.constraints && (
        <div className="mb-4 p-3 bg-gray-800/50 rounded-lg">
          <span className="text-xs font-medium text-gray-400 block mb-2">Risk Constraints</span>
          <div className="space-y-1 text-xs">
            <div className="flex justify-between">
              <span className="text-gray-400">Max Single Asset:</span>
              <span className="text-white font-medium">
                {thesis.constraints.max_single_asset_allocation_pct}%
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Min Cash:</span>
              <span className="text-white font-medium">
                {thesis.constraints.min_cash_reserve_pct}%
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Target Volatility:</span>
              <span className="text-white font-medium">
                {thesis.constraints.target_annual_volatility_pct}%
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Rationale */}
      <div className="text-xs text-gray-400 leading-relaxed">
        {thesis.rationale}
      </div>
    </motion.div>
  );
}

