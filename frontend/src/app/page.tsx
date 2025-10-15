"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import Sidebar from "@/components/Sidebar";
import PortfolioOverview from "@/components/PortfolioOverview";
import PerformanceChart from "@/components/PerformanceChart";
import PositionsTable from "@/components/PositionsTable";
import SignalsPanel from "@/components/SignalsPanel";
import ThesisCard from "@/components/ThesisCard";
import AgentActivity from "@/components/AgentActivity";
import RealTimeIndicator from "@/components/RealTimeIndicator";
import RiskMetrics from "@/components/RiskMetrics";
import DrawdownChart from "@/components/DrawdownChart";
import CorrelationHeatmap from "@/components/CorrelationHeatmap";
import AllocationTreemap from "@/components/AllocationTreemap";
import CandlestickChart from "@/components/CandlestickChart";
import BacktestPanel from "@/components/BacktestPanel";
import LiveFeed from "@/components/LiveFeed";
import ThemeToggle from "@/components/ThemeToggle";
import { ThemeProvider } from "@/contexts/ThemeContext";
import { fetchPortfolioOverview } from "@/lib/api";
import { useWebSocket } from "@/lib/websocket";

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState("overview");
  const [portfolioData, setPortfolioData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const ws = useWebSocket();

  useEffect(() => {
    loadData();
    
    // Subscribe to real-time events
    const unsubSignals = ws.on("alpha.signals", () => {
      console.log("🎯 New signals detected, refreshing...");
      loadData();
    });

    const unsubOrders = ws.on("pm.orders", () => {
      console.log("💼 New orders detected, refreshing...");
      loadData();
    });

    const unsubThesis = ws.on("thesis.weekly", () => {
      console.log("🧠 New thesis detected, refreshing...");
      loadData();
    });

    // Fallback polling (reduced frequency since we have WebSocket)
    const interval = setInterval(loadData, 30000); // Every 30s instead of 5s
    
    return () => {
      unsubSignals();
      unsubOrders();
      unsubThesis();
      clearInterval(interval);
    };
  }, [ws]);

  const loadData = async () => {
    try {
      const data = await fetchPortfolioOverview();
      setPortfolioData(data);
    } catch (error) {
      console.error("Failed to load portfolio data:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <ThemeProvider>
      <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900">
        <Sidebar activeTab={activeTab} onTabChange={setActiveTab} />
        <RealTimeIndicator />
        <ThemeToggle />
      
      <div className="ml-64 p-8">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h1 className="text-4xl font-bold gradient-text mb-2">
            Project Aethelred
          </h1>
          <p className="text-gray-400">
            Autonomous Multi-Agent Portfolio Management System
          </p>
        </motion.div>

        {/* Main Content */}
        {activeTab === "overview" && (
          <div className="space-y-6">
            {/* Portfolio Overview Cards */}
            <PortfolioOverview data={portfolioData} loading={loading} />

            {/* Charts Row */}
            <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
              <div className="xl:col-span-2">
                <PerformanceChart />
              </div>
              <div>
                <ThesisCard />
              </div>
            </div>

            {/* Positions Table */}
            <PositionsTable positions={portfolioData?.positions || []} />

            {/* Agent Activity */}
            <AgentActivity />
          </div>
        )}

        {activeTab === "signals" && (
          <SignalsPanel />
        )}

        {activeTab === "positions" && (
          <PositionsTable positions={portfolioData?.positions || []} detailed />
        )}

        {activeTab === "agents" && (
          <div className="space-y-6">
            <AgentActivity />
          </div>
        )}

        {activeTab === "performance" && (
          <div className="space-y-6">
            <PerformanceChart />
            <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
              <DrawdownChart />
              <CorrelationHeatmap />
            </div>
            <AllocationTreemap />
            <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
              <PortfolioOverview data={portfolioData} loading={loading} />
              <ThesisCard />
            </div>
          </div>
        )}

        {activeTab === "activity" && (
          <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
            <div className="xl:col-span-2 space-y-6">
              <AgentActivity />
              <SignalsPanel />
            </div>
            <div>
              <LiveFeed />
            </div>
          </div>
        )}

        {activeTab === "risk" && (
          <div className="space-y-6">
            <RiskMetrics />
            <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
              <DrawdownChart />
              <CorrelationHeatmap />
            </div>
          </div>
        )}

        {activeTab === "charts" && (
          <div className="space-y-6">
            <CandlestickChart />
            <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
              <AllocationTreemap />
              <LiveFeed />
            </div>
          </div>
        )}

        {activeTab === "backtest" && (
          <BacktestPanel />
        )}

        {activeTab === "settings" && (
          <div className="space-y-6">
            <div className="glass rounded-xl p-8">
              <h2 className="text-2xl font-bold text-white mb-4">Settings</h2>
              <p className="text-gray-400">System configuration and preferences</p>
              <div className="mt-6 space-y-4">
                <div className="flex items-center justify-between p-4 bg-gray-800/50 rounded-lg">
                  <div>
                    <h3 className="font-medium text-white">Real-time Updates</h3>
                    <p className="text-sm text-gray-400">Enable WebSocket connections</p>
                  </div>
                  <div className="w-12 h-6 bg-green-600 rounded-full" />
                </div>
                <div className="flex items-center justify-between p-4 bg-gray-800/50 rounded-lg">
                  <div>
                    <h3 className="font-medium text-white">Refresh Interval</h3>
                    <p className="text-sm text-gray-400">30 seconds</p>
                  </div>
                </div>
                <div className="flex items-center justify-between p-4 bg-gray-800/50 rounded-lg">
                  <div>
                    <h3 className="font-medium text-white">API Endpoint</h3>
                    <p className="text-sm text-gray-400">http://localhost:8000</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
      </div>
    </ThemeProvider>
  );
}

