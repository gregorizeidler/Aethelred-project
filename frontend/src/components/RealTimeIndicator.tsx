"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Wifi, WifiOff, Activity } from "lucide-react";
import { useWebSocket } from "@/lib/websocket";

export default function RealTimeIndicator() {
  const [connected, setConnected] = useState(false);
  const [lastEvent, setLastEvent] = useState<string | null>(null);
  const ws = useWebSocket();

  useEffect(() => {
    // Subscribe to connection events
    const unsubConnect = ws.on("connection", () => {
      setConnected(true);
    });

    const unsubDisconnect = ws.on("disconnect", () => {
      setConnected(false);
    });

    // Subscribe to all events
    const unsubAll = ws.on("*", (data) => {
      if (data.channel) {
        setLastEvent(data.channel);
        setTimeout(() => setLastEvent(null), 3000);
      }
    });

    // Check initial connection
    setConnected(ws.isConnected());

    return () => {
      unsubConnect();
      unsubDisconnect();
      unsubAll();
    };
  }, [ws]);

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      className="fixed bottom-6 right-6 z-50"
    >
      <div
        className={`
          flex items-center space-x-2 px-4 py-2 rounded-full
          backdrop-blur-lg border shadow-lg
          ${
            connected
              ? "bg-green-900/30 border-green-500/50"
              : "bg-red-900/30 border-red-500/50"
          }
        `}
      >
        {connected ? (
          <>
            <Wifi className="w-4 h-4 text-green-400" />
            <span className="text-sm font-medium text-green-400">
              Real-Time
            </span>
            {lastEvent && (
              <motion.div
                initial={{ scale: 0.8, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                exit={{ scale: 0.8, opacity: 0 }}
                className="flex items-center space-x-1"
              >
                <Activity className="w-3 h-3 text-green-400 animate-pulse" />
                <span className="text-xs text-green-300">{lastEvent}</span>
              </motion.div>
            )}
          </>
        ) : (
          <>
            <WifiOff className="w-4 h-4 text-red-400" />
            <span className="text-sm font-medium text-red-400">
              Disconnected
            </span>
          </>
        )}
      </div>
    </motion.div>
  );
}

