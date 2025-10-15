"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Activity, Brain, Target, Briefcase, Shield, Clock } from "lucide-react";
import { fetchOrderBatches } from "@/lib/api";

const agentIcons = {
  strategist: Brain,
  alpha_hunter: Target,
  portfolio_manager: Briefcase,
  risk_guardian: Shield,
};

const agentColors = {
  strategist: "from-purple-500 to-pink-500",
  alpha_hunter: "from-yellow-500 to-orange-500",
  portfolio_manager: "from-blue-500 to-cyan-500",
  risk_guardian: "from-red-500 to-rose-500",
};

export default function AgentActivity() {
  const [batches, setBatches] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadActivity();
    const interval = setInterval(loadActivity, 15000);
    return () => clearInterval(interval);
  }, []);

  const loadActivity = async () => {
    try {
      const data = await fetchOrderBatches(10);
      setBatches(data.batches);
    } catch (error) {
      console.error("Failed to load agent activity:", error);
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
      <div className="flex items-center space-x-3 mb-6">
        <div className="p-2 bg-gradient-to-br from-green-500 to-emerald-500 rounded-lg">
          <Activity className="w-5 h-5 text-white" />
        </div>
        <div>
          <h3 className="text-xl font-bold text-white">Agent Activity</h3>
          <p className="text-gray-400 text-sm">Recent system actions</p>
        </div>
      </div>

      {/* Activity Timeline */}
      {loading ? (
        <div className="space-y-4">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="flex items-center space-x-4 animate-pulse">
              <div className="w-10 h-10 bg-gray-700 rounded-lg" />
              <div className="flex-1 space-y-2">
                <div className="h-4 bg-gray-700 rounded w-3/4" />
                <div className="h-3 bg-gray-700 rounded w-1/2" />
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="space-y-4 max-h-96 overflow-y-auto pr-2">
          {batches.map((batch, index) => (
            <motion.div
              key={batch.id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: index * 0.1 }}
              whileHover={{ scale: 1.02, x: 4 }}
              className="flex items-start space-x-4 p-4 rounded-lg bg-gray-800/50 hover:bg-gray-800 transition-all cursor-pointer"
            >
              {/* Icon */}
              <div className="p-2 bg-gradient-to-br from-blue-500 to-cyan-500 rounded-lg">
                <Briefcase className="w-5 h-5 text-white" />
              </div>

              {/* Content */}
              <div className="flex-1">
                <div className="flex items-center justify-between mb-1">
                  <h4 className="font-bold text-white">Order Batch #{batch.id}</h4>
                  <span
                    className={`
                      px-2 py-1 rounded-full text-xs font-medium
                      ${
                        batch.status === "APPROVED"
                          ? "bg-green-900/30 text-green-400 border border-green-500/30"
                          : batch.status === "VETOED"
                          ? "bg-red-900/30 text-red-400 border border-red-500/30"
                          : "bg-yellow-900/30 text-yellow-400 border border-yellow-500/30"
                      }
                    `}
                  >
                    {batch.status}
                  </span>
                </div>

                <p className="text-sm text-gray-400 mb-2">
                  {batch.order_count} orders created
                </p>

                {/* Orders Preview */}
                <div className="flex flex-wrap gap-1">
                  {batch.orders.slice(0, 5).map((order: any, i: number) => (
                    <span
                      key={i}
                      className={`
                        px-2 py-1 rounded text-xs font-medium
                        ${
                          order.action === "BUY"
                            ? "bg-green-900/30 text-green-400"
                            : "bg-red-900/30 text-red-400"
                        }
                      `}
                    >
                      {order.action} {order.ticker}
                    </span>
                  ))}
                  {batch.orders.length > 5 && (
                    <span className="px-2 py-1 rounded text-xs text-gray-500">
                      +{batch.orders.length - 5} more
                    </span>
                  )}
                </div>

                {/* Timestamp */}
                <div className="flex items-center space-x-1 mt-2 text-xs text-gray-500">
                  <Clock className="w-3 h-3" />
                  <span>{new Date(batch.created_at).toLocaleString()}</span>
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </motion.div>
  );
}

