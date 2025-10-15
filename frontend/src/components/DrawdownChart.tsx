"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine } from "recharts";
import { TrendingDown } from "lucide-react";
import { fetchPerformance } from "@/lib/api";

export default function DrawdownChart() {
  const [data, setData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [maxDrawdown, setMaxDrawdown] = useState(0);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const result = await fetchPerformance(180); // 6 months
      
      // Calculate drawdown
      let peak = result.data[0]?.total_value || 1000000;
      const drawdownData = result.data.map((item: any) => {
        if (item.total_value > peak) {
          peak = item.total_value;
        }
        const drawdown = ((item.total_value - peak) / peak) * 100;
        
        return {
          date: new Date(item.date).toLocaleDateString("en-US", { month: "short", day: "numeric" }),
          drawdown: drawdown,
        };
      });

      const maxDD = Math.min(...drawdownData.map((d: any) => d.drawdown));
      setMaxDrawdown(maxDD);
      setData(drawdownData);
    } catch (error) {
      console.error("Failed to load drawdown data:", error);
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
          <div className="p-2 bg-gradient-to-br from-red-500 to-orange-500 rounded-lg">
            <TrendingDown className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="text-xl font-bold text-white">Drawdown Analysis</h3>
            <p className="text-gray-400 text-sm">Peak-to-trough decline</p>
          </div>
        </div>
        <div className="text-right">
          <div className="text-sm text-gray-400">Max Drawdown</div>
          <div className="text-2xl font-bold text-red-400">
            {maxDrawdown.toFixed(2)}%
          </div>
        </div>
      </div>

      {/* Chart */}
      {loading ? (
        <div className="h-64 flex items-center justify-center">
          <div className="animate-spin rounded-full h-12 w-12 border-4 border-red-500 border-t-transparent" />
        </div>
      ) : (
        <ResponsiveContainer width="100%" height={280}>
          <AreaChart data={data}>
            <defs>
              <linearGradient id="colorDrawdown" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#ef4444" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#ef4444" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis 
              dataKey="date" 
              stroke="#9ca3af" 
              style={{ fontSize: "12px" }}
              angle={-45}
              textAnchor="end"
              height={60}
            />
            <YAxis 
              stroke="#9ca3af" 
              style={{ fontSize: "12px" }}
              tickFormatter={(value) => `${value.toFixed(1)}%`}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "#1f2937",
                border: "1px solid #374151",
                borderRadius: "8px",
                color: "#fff",
              }}
              formatter={(value: any) => [`${value.toFixed(2)}%`, "Drawdown"]}
            />
            <ReferenceLine y={0} stroke="#6b7280" strokeDasharray="3 3" />
            <Area
              type="monotone"
              dataKey="drawdown"
              stroke="#ef4444"
              strokeWidth={2}
              fill="url(#colorDrawdown)"
            />
          </AreaChart>
        </ResponsiveContainer>
      )}

      {/* Info */}
      <div className="mt-4 p-4 bg-gray-800/50 rounded-lg">
        <p className="text-sm text-gray-300">
          <span className="font-medium text-white">Drawdown</span> measures the decline from a historical peak.
          A lower maximum drawdown indicates better downside protection.
        </p>
      </div>
    </motion.div>
  );
}

