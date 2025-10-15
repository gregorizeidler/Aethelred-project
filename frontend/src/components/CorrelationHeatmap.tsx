"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Grid3x3 } from "lucide-react";
import { fetchCorrelationMatrix } from "@/lib/api";

export default function CorrelationHeatmap() {
  const [data, setData] = useState<any[]>([]);
  const [tickers, setTickers] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const result = await fetchCorrelationMatrix(90);
      setTickers(result.tickers || []);
      setData(result.matrix || []);
    } catch (error) {
      console.error("Failed to load correlation data:", error);
    } finally {
      setLoading(false);
    }
  };

  const getCorrelationColor = (value: number) => {
    if (value >= 0.8) return "bg-red-600";
    if (value >= 0.6) return "bg-orange-500";
    if (value >= 0.4) return "bg-yellow-500";
    if (value >= 0.2) return "bg-green-500";
    if (value >= 0) return "bg-blue-500";
    if (value >= -0.2) return "bg-cyan-500";
    return "bg-purple-500";
  };

  const getTextColor = (value: number) => {
    return value > 0.5 ? "text-white" : "text-gray-900";
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass rounded-xl p-6"
    >
      {/* Header */}
      <div className="flex items-center space-x-3 mb-6">
        <div className="p-2 bg-gradient-to-br from-purple-500 to-pink-500 rounded-lg">
          <Grid3x3 className="w-5 h-5 text-white" />
        </div>
        <div>
          <h3 className="text-xl font-bold text-white">Correlation Heatmap</h3>
          <p className="text-gray-400 text-sm">Asset correlation matrix</p>
        </div>
      </div>

      {loading ? (
        <div className="h-64 flex items-center justify-center">
          <div className="animate-spin rounded-full h-12 w-12 border-4 border-purple-500 border-t-transparent" />
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr>
                <th className="p-2"></th>
                {tickers.map((ticker) => (
                  <th key={ticker} className="p-2 text-center text-sm font-bold text-white">
                    {ticker}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {tickers.map((tickerRow, i) => (
                <tr key={tickerRow}>
                  <td className="p-2 text-sm font-bold text-white">
                    {tickerRow}
                  </td>
                  {data[i]?.map((value: number, j: number) => (
                    <motion.td
                      key={j}
                      whileHover={{ scale: 1.1, zIndex: 10 }}
                      className="p-2"
                    >
                      <div
                        className={`
                          ${getCorrelationColor(value)}
                          ${getTextColor(value)}
                          p-3 rounded-lg text-center text-sm font-bold
                          transition-all cursor-pointer
                        `}
                        title={`${tickers[i]} vs ${tickers[j]}: ${value.toFixed(2)}`}
                      >
                        {value.toFixed(2)}
                      </div>
                    </motion.td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Legend */}
      <div className="mt-6 flex items-center justify-center space-x-4 text-xs">
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 bg-red-600 rounded"></div>
          <span className="text-gray-400">High (0.8+)</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 bg-yellow-500 rounded"></div>
          <span className="text-gray-400">Medium (0.4-0.8)</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 bg-blue-500 rounded"></div>
          <span className="text-gray-400">Low (0-0.4)</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 bg-purple-500 rounded"></div>
          <span className="text-gray-400">Negative</span>
        </div>
      </div>

      {/* Info */}
      <div className="mt-4 p-4 bg-gray-800/50 rounded-lg">
        <p className="text-sm text-gray-300">
          <span className="font-medium text-white">High correlation</span> (red) means assets move together.
          <span className="font-medium text-white ml-2">Low/negative correlation</span> (blue/purple) provides better diversification.
        </p>
      </div>
    </motion.div>
  );
}

