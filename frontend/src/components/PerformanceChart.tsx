"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Area, AreaChart } from "recharts";
import { fetchPerformance } from "@/lib/api";
import { TrendingUp } from "lucide-react";

export default function PerformanceChart() {
  const [data, setData] = useState<any[]>([]);
  const [timeframe, setTimeframe] = useState(90);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, [timeframe]);

  const loadData = async () => {
    setLoading(true);
    try {
      const result = await fetchPerformance(timeframe);
      const formatted = result.data.map((item: any) => {
        const itemDate = new Date(item.date);
        // Formato de data baseado no período
        let dateFormat;
        if (timeframe <= 7) {
          // Para 1D e 5D: mostrar hora
          dateFormat = itemDate.toLocaleString("en-US", { 
            month: "short", 
            day: "numeric",
            hour: timeframe === 1 ? "2-digit" : undefined,
            minute: timeframe === 1 ? "2-digit" : undefined
          });
        } else if (timeframe <= 30) {
          // Para 1M: dia e mês
          dateFormat = itemDate.toLocaleDateString("en-US", { 
            month: "short", 
            day: "numeric" 
          });
        } else {
          // Para períodos longos: mês e dia
          dateFormat = itemDate.toLocaleDateString("en-US", { 
            month: "short", 
            day: "numeric" 
          });
        }
        
        return {
          date: dateFormat,
          value: item.total_value,
          benchmark: item.benchmark || item.benchmark_value || item.total_value * 0.95,
        };
      });
      setData(formatted);
    } catch (error) {
      console.error("Failed to load performance data:", error);
    } finally {
      setLoading(false);
    }
  };

  const timeframes = [
    { label: "1D", days: 1 },
    { label: "5D", days: 5 },
    { label: "1M", days: 30 },
    { label: "3M", days: 90 },
    { label: "6M", days: 180 },
    { label: "1Y", days: 365 },
    { label: "ALL", days: 730 }, // 2 anos
  ];

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="glass rounded-xl p-6"
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-gradient-to-br from-blue-500 to-cyan-500 rounded-lg">
            <TrendingUp className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="text-xl font-bold text-white">Portfolio Performance</h3>
            <p className="text-gray-400 text-sm">vs S&P 500 Benchmark</p>
          </div>
        </div>

        {/* Timeframe Selector */}
        <div className="flex flex-wrap gap-2">
          {timeframes.map((tf) => (
            <motion.button
              key={tf.days}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={() => setTimeframe(tf.days)}
              className={`
                px-3 py-1.5 rounded-lg font-medium text-xs transition-all
                ${
                  timeframe === tf.days
                    ? "bg-gradient-to-r from-blue-600 to-cyan-600 text-white shadow-lg"
                    : "bg-gray-800 text-gray-400 hover:bg-gray-700 hover:text-white"
                }
              `}
            >
              {tf.label}
            </motion.button>
          ))}
        </div>
      </div>

      {/* Chart */}
      {loading ? (
        <div className="h-80 flex items-center justify-center">
          <div className="animate-spin rounded-full h-12 w-12 border-4 border-blue-500 border-t-transparent" />
        </div>
      ) : (
        <ResponsiveContainer width="100%" height={320}>
          <AreaChart data={data}>
            <defs>
              <linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
              </linearGradient>
              <linearGradient id="colorBenchmark" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#6366f1" stopOpacity={0.2} />
                <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis dataKey="date" stroke="#9ca3af" style={{ fontSize: "12px" }} />
            <YAxis stroke="#9ca3af" style={{ fontSize: "12px" }} />
            <Tooltip
              contentStyle={{
                backgroundColor: "#1f2937",
                border: "1px solid #374151",
                borderRadius: "8px",
                color: "#fff",
              }}
            />
            <Legend />
            <Area
              type="monotone"
              dataKey="value"
              stroke="#3b82f6"
              strokeWidth={2}
              fill="url(#colorValue)"
              name="Portfolio"
            />
            <Area
              type="monotone"
              dataKey="benchmark"
              stroke="#6366f1"
              strokeWidth={2}
              strokeDasharray="5 5"
              fill="url(#colorBenchmark)"
              name="S&P 500"
            />
          </AreaChart>
        </ResponsiveContainer>
      )}
    </motion.div>
  );
}

