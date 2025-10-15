"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { LayoutGrid } from "lucide-react";
import { fetchPortfolioOverview } from "@/lib/api";

interface Position {
  ticker: string;
  market_value: number;
  pnl_pct: number;
  weight: number;
}

export default function AllocationTreemap() {
  const [positions, setPositions] = useState<Position[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 30000);
    return () => clearInterval(interval);
  }, []);

  const loadData = async () => {
    try {
      const data = await fetchPortfolioOverview();
      setPositions(data.positions || []);
    } catch (error) {
      console.error("Failed to load positions:", error);
    } finally {
      setLoading(false);
    }
  };

  const getPnLColor = (pnl: number) => {
    if (pnl > 15) return "from-green-600 to-emerald-600";
    if (pnl > 5) return "from-green-500 to-green-600";
    if (pnl > 0) return "from-green-400 to-green-500";
    if (pnl > -5) return "from-red-400 to-red-500";
    if (pnl > -15) return "from-red-500 to-red-600";
    return "from-red-600 to-red-700";
  };

  const getBoxSize = (weight: number) => {
    // Normalize weight to flex grow value
    return Math.max(weight / 5, 1); // Min flex of 1
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass rounded-xl p-6"
    >
      {/* Header */}
      <div className="flex items-center space-x-3 mb-6">
        <div className="p-2 bg-gradient-to-br from-indigo-500 to-purple-500 rounded-lg">
          <LayoutGrid className="w-5 h-5 text-white" />
        </div>
        <div>
          <h3 className="text-xl font-bold text-white">Portfolio Allocation</h3>
          <p className="text-gray-400 text-sm">Size = value, Color = P&L</p>
        </div>
      </div>

      {loading ? (
        <div className="h-96 flex items-center justify-center">
          <div className="animate-spin rounded-full h-12 w-12 border-4 border-indigo-500 border-t-transparent" />
        </div>
      ) : (
        <div className="h-96 flex flex-wrap gap-2">
          {positions.map((position, index) => (
            <motion.div
              key={position.ticker}
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: index * 0.1 }}
              whileHover={{ scale: 1.05, zIndex: 10 }}
              style={{ flex: `${getBoxSize(position.weight)} 1 auto` }}
              className={`
                min-h-[120px] rounded-xl p-4
                bg-gradient-to-br ${getPnLColor(position.pnl_pct)}
                flex flex-col justify-between
                cursor-pointer transition-all
                shadow-lg hover:shadow-2xl
              `}
            >
              {/* Ticker */}
              <div>
                <div className="text-white font-bold text-lg mb-1">
                  {position.ticker}
                </div>
                <div className="text-white/80 text-xs">
                  {position.weight.toFixed(1)}% of portfolio
                </div>
              </div>

              {/* Value & P&L */}
              <div>
                <div className="text-white font-bold text-xl">
                  ${(position.market_value / 1000).toFixed(1)}k
                </div>
                <div className={`
                  text-sm font-medium
                  ${position.pnl_pct > 0 ? 'text-white' : 'text-white/90'}
                `}>
                  {position.pnl_pct > 0 ? '↑' : '↓'} {Math.abs(position.pnl_pct).toFixed(1)}%
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      )}

      {/* Legend */}
      <div className="mt-6 grid grid-cols-2 md:grid-cols-3 gap-4 text-xs">
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 bg-gradient-to-br from-green-600 to-emerald-600 rounded"></div>
          <span className="text-gray-400">High Gain (&gt;15%)</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 bg-gradient-to-br from-green-400 to-green-500 rounded"></div>
          <span className="text-gray-400">Gain (0-15%)</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 bg-gradient-to-br from-red-400 to-red-500 rounded"></div>
          <span className="text-gray-400">Loss (0 to -15%)</span>
        </div>
      </div>
    </motion.div>
  );
}

