"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { ComposedChart, Bar, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine } from "recharts";
import { TrendingUp } from "lucide-react";
import { fetchTickerPrices } from "@/lib/api";

interface CandleData {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  rsi?: number;
  macd?: number;
}

export default function CandlestickChart() {
  const [data, setData] = useState<CandleData[]>([]);
  const [selectedTicker, setSelectedTicker] = useState("AAPL");
  const [timeframe, setTimeframe] = useState(30);
  const [showIndicators, setShowIndicators] = useState({ rsi: true, volume: true });
  const [loading, setLoading] = useState(true);

  const tickers = ["AAPL", "MSFT", "GOOGL", "NVDA", "AMZN", "TSLA", "META"];

  useEffect(() => {
    loadData();
  }, [selectedTicker, timeframe]);

  const loadData = async () => {
    setLoading(true);
    try {
      const result = await fetchTickerPrices(selectedTicker, timeframe);
      
      // Process data and calculate indicators
      const prices = result.prices || [];
      const processed = prices.map((item: any, index: number) => {
        // Simple RSI calculation (mock for now)
        const rsi = 30 + Math.random() * 40; // Mock RSI between 30-70
        
        return {
          date: new Date(item.date).toLocaleDateString("en-US", { month: "short", day: "numeric" }),
          open: item.open,
          high: item.high,
          low: item.low,
          close: item.close,
          volume: item.volume,
          rsi: rsi,
          candleColor: item.close >= item.open ? 1 : -1,
        };
      });

      setData(processed);
    } catch (error) {
      console.error("Failed to load candle data:", error);
    } finally {
      setLoading(false);
    }
  };

  const CustomCandlestick = (props: any) => {
    const { x, y, width, height, open, close, high, low } = props;
    const isGreen = close > open;
    const color = isGreen ? "#10b981" : "#ef4444";
    const wickX = x + width / 2;

    return (
      <g>
        {/* Wick */}
        <line
          x1={wickX}
          y1={y - (high - Math.max(open, close)) * (height / (high - low))}
          x2={wickX}
          y2={y + height + (Math.min(open, close) - low) * (height / (high - low))}
          stroke={color}
          strokeWidth={1}
        />
        {/* Body */}
        <rect
          x={x}
          y={y}
          width={width}
          height={height}
          fill={color}
          stroke={color}
          strokeWidth={1}
        />
      </g>
    );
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
          <div className="p-2 bg-gradient-to-br from-emerald-500 to-teal-500 rounded-lg">
            <TrendingUp className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="text-xl font-bold text-white">Price Chart</h3>
            <p className="text-gray-400 text-sm">OHLC with technical indicators</p>
          </div>
        </div>

        {/* Controls */}
        <div className="flex items-center space-x-4">
          {/* Ticker Selector */}
          <select
            value={selectedTicker}
            onChange={(e) => setSelectedTicker(e.target.value)}
            className="bg-gray-800 text-white px-3 py-2 rounded-lg border border-gray-700 focus:border-blue-500 focus:outline-none text-sm"
          >
            {tickers.map((ticker) => (
              <option key={ticker} value={ticker}>
                {ticker}
              </option>
            ))}
          </select>

          {/* Timeframe */}
          <div className="flex space-x-1">
            {[7, 30, 90].map((days) => (
              <button
                key={days}
                onClick={() => setTimeframe(days)}
                className={`
                  px-3 py-1.5 rounded-lg text-xs font-medium transition-all
                  ${timeframe === days
                    ? "bg-blue-600 text-white"
                    : "bg-gray-800 text-gray-400 hover:bg-gray-700"
                  }
                `}
              >
                {days}D
              </button>
            ))}
          </div>

          {/* Indicators Toggle */}
          <div className="flex space-x-2">
            <button
              onClick={() => setShowIndicators({ ...showIndicators, rsi: !showIndicators.rsi })}
              className={`
                px-3 py-1.5 rounded-lg text-xs font-medium transition-all
                ${showIndicators.rsi ? "bg-purple-600 text-white" : "bg-gray-800 text-gray-400"}
              `}
            >
              RSI
            </button>
            <button
              onClick={() => setShowIndicators({ ...showIndicators, volume: !showIndicators.volume })}
              className={`
                px-3 py-1.5 rounded-lg text-xs font-medium transition-all
                ${showIndicators.volume ? "bg-cyan-600 text-white" : "bg-gray-800 text-gray-400"}
              `}
            >
              VOL
            </button>
          </div>
        </div>
      </div>

      {loading ? (
        <div className="h-96 flex items-center justify-center">
          <div className="animate-spin rounded-full h-12 w-12 border-4 border-emerald-500 border-t-transparent" />
        </div>
      ) : (
        <div className="space-y-4">
          {/* Price Chart */}
          <ResponsiveContainer width="100%" height={300}>
            <ComposedChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis 
                dataKey="date" 
                stroke="#9ca3af" 
                style={{ fontSize: "11px" }}
                angle={-45}
                textAnchor="end"
                height={60}
              />
              <YAxis 
                stroke="#9ca3af" 
                style={{ fontSize: "11px" }}
                domain={['dataMin - 5', 'dataMax + 5']}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#1f2937",
                  border: "1px solid #374151",
                  borderRadius: "8px",
                  color: "#fff",
                }}
                formatter={(value: any, name: string) => {
                  if (name === "volume") return [value.toLocaleString(), "Volume"];
                  return [`$${value.toFixed(2)}`, name.toUpperCase()];
                }}
              />
              <Line type="monotone" dataKey="close" stroke="#10b981" strokeWidth={2} dot={false} />
            </ComposedChart>
          </ResponsiveContainer>

          {/* RSI Indicator */}
          {showIndicators.rsi && (
            <ResponsiveContainer width="100%" height={100}>
              <ComposedChart data={data}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis dataKey="date" hide />
                <YAxis domain={[0, 100]} stroke="#9ca3af" style={{ fontSize: "11px" }} />
                <ReferenceLine y={70} stroke="#ef4444" strokeDasharray="3 3" label="Overbought" />
                <ReferenceLine y={30} stroke="#10b981" strokeDasharray="3 3" label="Oversold" />
                <Line type="monotone" dataKey="rsi" stroke="#a855f7" strokeWidth={2} dot={false} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#1f2937",
                    border: "1px solid #374151",
                    borderRadius: "8px",
                  }}
                />
              </ComposedChart>
            </ResponsiveContainer>
          )}

          {/* Volume */}
          {showIndicators.volume && (
            <ResponsiveContainer width="100%" height={100}>
              <ComposedChart data={data}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis dataKey="date" hide />
                <YAxis stroke="#9ca3af" style={{ fontSize: "11px" }} />
                <Bar dataKey="volume" fill="#06b6d4" opacity={0.6} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#1f2937",
                    border: "1px solid #374151",
                    borderRadius: "8px",
                  }}
                />
              </ComposedChart>
            </ResponsiveContainer>
          )}
        </div>
      )}
    </motion.div>
  );
}

