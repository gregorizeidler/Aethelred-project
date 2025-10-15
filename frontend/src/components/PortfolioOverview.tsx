"use client";

import { motion } from "framer-motion";
import { TrendingUp, TrendingDown, DollarSign, Wallet, PieChart, Activity } from "lucide-react";

interface PortfolioOverviewProps {
  data: any;
  loading: boolean;
}

export default function PortfolioOverview({ data, loading }: PortfolioOverviewProps) {
  if (loading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="glass rounded-xl p-6 animate-pulse">
            <div className="h-4 bg-gray-700 rounded w-1/2 mb-4" />
            <div className="h-8 bg-gray-700 rounded w-3/4" />
          </div>
        ))}
      </div>
    );
  }

  const cards = [
    {
      title: "Total Value",
      value: `$${data?.total_value?.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }) || "0.00"}`,
      change: data?.pnl || 0,
      icon: DollarSign,
      color: "from-blue-500 to-cyan-500",
    },
    {
      title: "Cash",
      value: `$${data?.cash?.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }) || "0.00"}`,
      subtitle: `${data?.cash_pct?.toFixed(1) || 0}% of portfolio`,
      icon: Wallet,
      color: "from-green-500 to-emerald-500",
    },
    {
      title: "Invested",
      value: `$${data?.invested?.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }) || "0.00"}`,
      subtitle: `${data?.positions?.length || 0} positions`,
      icon: PieChart,
      color: "from-purple-500 to-pink-500",
    },
    {
      title: "Volatility",
      value: `${(data?.volatility * 100 || 0).toFixed(1)}%`,
      subtitle: "Annualized",
      icon: Activity,
      color: "from-orange-500 to-red-500",
    },
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {cards.map((card, index) => {
        const Icon = card.icon;
        const isPositive = card.change ? card.change > 0 : undefined;

        return (
          <motion.div
            key={card.title}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            whileHover={{ scale: 1.02, y: -4 }}
            className="glass rounded-xl p-6 hover:shadow-2xl transition-all duration-300"
          >
            <div className="flex items-start justify-between mb-4">
              <div>
                <p className="text-gray-400 text-sm font-medium mb-1">{card.title}</p>
                <h3 className="text-2xl font-bold text-white">{card.value}</h3>
              </div>
              <div className={`p-3 rounded-lg bg-gradient-to-br ${card.color}`}>
                <Icon className="w-6 h-6 text-white" />
              </div>
            </div>

            {card.subtitle && (
              <p className="text-gray-500 text-sm">{card.subtitle}</p>
            )}

            {isPositive !== undefined && (
              <div className={`flex items-center space-x-1 mt-2 ${isPositive ? "text-green-500" : "text-red-500"}`}>
                {isPositive ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
                <span className="text-sm font-medium">
                  {isPositive ? "+" : ""}{card.change.toFixed(2)}
                </span>
              </div>
            )}
          </motion.div>
        );
      })}
    </div>
  );
}

