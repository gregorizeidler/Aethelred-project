"use client";

import { motion } from "framer-motion";
import { TrendingUp, TrendingDown, Briefcase } from "lucide-react";

interface Position {
  ticker: string;
  shares: number;
  avg_cost: number;
  current_price: number;
  market_value: number;
  pnl: number;
  pnl_pct: number;
  weight: number;
}

interface PositionsTableProps {
  positions: Position[];
  detailed?: boolean;
}

export default function PositionsTable({ positions, detailed = false }: PositionsTableProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass rounded-xl p-6"
    >
      {/* Header */}
      <div className="flex items-center space-x-3 mb-6">
        <div className="p-2 bg-gradient-to-br from-purple-500 to-pink-500 rounded-lg">
          <Briefcase className="w-5 h-5 text-white" />
        </div>
        <div>
          <h3 className="text-xl font-bold text-white">Current Positions</h3>
          <p className="text-gray-400 text-sm">{positions.length} holdings</p>
        </div>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-gray-700">
              <th className="text-left py-3 px-4 text-gray-400 font-medium text-sm">Ticker</th>
              <th className="text-right py-3 px-4 text-gray-400 font-medium text-sm">Shares</th>
              <th className="text-right py-3 px-4 text-gray-400 font-medium text-sm">Avg Cost</th>
              <th className="text-right py-3 px-4 text-gray-400 font-medium text-sm">Price</th>
              <th className="text-right py-3 px-4 text-gray-400 font-medium text-sm">Value</th>
              <th className="text-right py-3 px-4 text-gray-400 font-medium text-sm">P&L</th>
              <th className="text-right py-3 px-4 text-gray-400 font-medium text-sm">Weight</th>
            </tr>
          </thead>
          <tbody>
            {positions.map((position, index) => (
              <motion.tr
                key={position.ticker}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.05 }}
                className="border-b border-gray-800 hover:bg-gray-800/50 transition-colors"
              >
                <td className="py-4 px-4">
                  <span className="font-bold text-white">{position.ticker}</span>
                </td>
                <td className="py-4 px-4 text-right text-gray-300">
                  {position.shares.toFixed(2)}
                </td>
                <td className="py-4 px-4 text-right text-gray-300">
                  ${position.avg_cost.toFixed(2)}
                </td>
                <td className="py-4 px-4 text-right text-white font-medium">
                  ${position.current_price.toFixed(2)}
                </td>
                <td className="py-4 px-4 text-right text-white font-bold">
                  ${position.market_value.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                </td>
                <td className="py-4 px-4 text-right">
                  <div className={`flex items-center justify-end space-x-1 ${position.pnl >= 0 ? "text-green-500" : "text-red-500"}`}>
                    {position.pnl >= 0 ? (
                      <TrendingUp className="w-4 h-4" />
                    ) : (
                      <TrendingDown className="w-4 h-4" />
                    )}
                    <span className="font-medium">
                      ${Math.abs(position.pnl).toFixed(2)} ({position.pnl_pct.toFixed(1)}%)
                    </span>
                  </div>
                </td>
                <td className="py-4 px-4 text-right">
                  <div className="flex items-center justify-end space-x-2">
                    <span className="text-gray-300">{position.weight.toFixed(1)}%</span>
                    <div className="w-16 bg-gray-700 rounded-full h-2">
                      <div
                        className="bg-gradient-to-r from-purple-500 to-pink-500 h-2 rounded-full"
                        style={{ width: `${Math.min(position.weight * 5, 100)}%` }}
                      />
                    </div>
                  </div>
                </td>
              </motion.tr>
            ))}
          </tbody>
        </table>
      </div>
    </motion.div>
  );
}

