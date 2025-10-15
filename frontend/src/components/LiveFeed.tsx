"use client";

import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Activity, TrendingUp, TrendingDown, DollarSign, BarChart2 } from "lucide-react";

interface FeedItem {
  id: string;
  type: "trade" | "price" | "order" | "market";
  ticker: string;
  message: string;
  value?: number;
  change?: number;
  timestamp: Date;
}

export default function LiveFeed() {
  const [feed, setFeed] = useState<FeedItem[]>([]);
  const [paused, setPaused] = useState(false);

  useEffect(() => {
    if (paused) return;

    // Simulate real-time feed
    const interval = setInterval(() => {
      const newItem = generateFeedItem();
      setFeed((prev) => [newItem, ...prev].slice(0, 50)); // Keep last 50 items
    }, 3000); // New item every 3 seconds

    return () => clearInterval(interval);
  }, [paused]);

  const generateFeedItem = (): FeedItem => {
    const tickers = ["AAPL", "MSFT", "GOOGL", "NVDA", "AMZN", "TSLA", "META"];
    const types: FeedItem["type"][] = ["trade", "price", "order", "market"];
    
    const ticker = tickers[Math.floor(Math.random() * tickers.length)];
    const type = types[Math.floor(Math.random() * types.length)];
    const value = 100 + Math.random() * 400;
    const change = (Math.random() - 0.5) * 5;

    let message = "";
    switch (type) {
      case "trade":
        message = `Executed ${Math.floor(Math.random() * 100)} shares at $${value.toFixed(2)}`;
        break;
      case "price":
        message = `Price ${change > 0 ? "up" : "down"} ${Math.abs(change).toFixed(2)}%`;
        break;
      case "order":
        message = `New ${change > 0 ? "BUY" : "SELL"} order placed`;
        break;
      case "market":
        message = `Market depth: ${Math.floor(Math.random() * 1000)}k volume`;
        break;
    }

    return {
      id: `${Date.now()}-${Math.random()}`,
      type,
      ticker,
      message,
      value,
      change,
      timestamp: new Date(),
    };
  };

  const getIcon = (type: FeedItem["type"]) => {
    switch (type) {
      case "trade":
        return <DollarSign className="w-4 h-4" />;
      case "price":
        return <Activity className="w-4 h-4" />;
      case "order":
        return <BarChart2 className="w-4 h-4" />;
      case "market":
        return <TrendingUp className="w-4 h-4" />;
    }
  };

  const getColor = (item: FeedItem) => {
    if (item.change === undefined) return "from-gray-600 to-gray-700";
    return item.change > 0 ? "from-green-600 to-emerald-600" : "from-red-600 to-rose-600";
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass rounded-xl p-6 h-[600px] flex flex-col"
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-gradient-to-br from-green-500 to-emerald-500 rounded-lg">
            <Activity className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="text-xl font-bold text-white">Live Market Feed</h3>
            <p className="text-gray-400 text-sm">Real-time trades & price changes</p>
          </div>
        </div>

        <button
          onClick={() => setPaused(!paused)}
          className={`
            px-4 py-2 rounded-lg font-medium text-sm transition-all
            ${paused
              ? "bg-green-600 hover:bg-green-700 text-white"
              : "bg-gray-800 hover:bg-gray-700 text-gray-300"
            }
          `}
        >
          {paused ? "Resume" : "Pause"}
        </button>
      </div>

      {/* Feed */}
      <div className="flex-1 overflow-y-auto space-y-2 pr-2">
        <AnimatePresence initial={false}>
          {feed.map((item) => (
            <motion.div
              key={item.id}
              initial={{ opacity: 0, x: -20, height: 0 }}
              animate={{ opacity: 1, x: 0, height: "auto" }}
              exit={{ opacity: 0, x: 20, height: 0 }}
              transition={{ duration: 0.3 }}
              className={`
                p-3 rounded-lg bg-gradient-to-r ${getColor(item)}
                flex items-center space-x-3
              `}
            >
              {/* Icon */}
              <div className="p-2 bg-white/10 rounded-lg">
                {getIcon(item.type)}
              </div>

              {/* Content */}
              <div className="flex-1">
                <div className="flex items-center space-x-2">
                  <span className="font-bold text-white">{item.ticker}</span>
                  <span className="text-xs text-white/60">
                    {item.timestamp.toLocaleTimeString()}
                  </span>
                </div>
                <div className="text-sm text-white/90">{item.message}</div>
              </div>

              {/* Change */}
              {item.change !== undefined && (
                <div className="flex items-center space-x-1">
                  {item.change > 0 ? (
                    <TrendingUp className="w-4 h-4 text-white" />
                  ) : (
                    <TrendingDown className="w-4 h-4 text-white" />
                  )}
                  <span className="text-sm font-bold text-white">
                    {Math.abs(item.change).toFixed(2)}%
                  </span>
                </div>
              )}
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {/* Stats */}
      <div className="mt-4 pt-4 border-t border-gray-700 grid grid-cols-3 gap-4 text-center">
        <div>
          <div className="text-2xl font-bold text-white">{feed.length}</div>
          <div className="text-xs text-gray-400">Total Items</div>
        </div>
        <div>
          <div className="text-2xl font-bold text-green-400">
            {feed.filter((f) => (f.change || 0) > 0).length}
          </div>
          <div className="text-xs text-gray-400">Positive</div>
        </div>
        <div>
          <div className="text-2xl font-bold text-red-400">
            {feed.filter((f) => (f.change || 0) < 0).length}
          </div>
          <div className="text-xs text-gray-400">Negative</div>
        </div>
      </div>
    </motion.div>
  );
}

