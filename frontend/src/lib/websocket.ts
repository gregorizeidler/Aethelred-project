/**
 * WebSocket client for real-time updates
 */

type EventHandler = (data: any) => void;

class WebSocketClient {
  private ws: WebSocket | null = null;
  private reconnectTimeout: NodeJS.Timeout | null = null;
  private handlers: Map<string, EventHandler[]> = new Map();
  private reconnectDelay = 3000;
  private url: string;

  constructor(url: string = "ws://localhost:8000/ws") {
    this.url = url;
  }

  connect() {
    if (this.ws?.readyState === WebSocket.OPEN) {
      console.log("WebSocket already connected");
      return;
    }

    console.log("Connecting to WebSocket...");
    this.ws = new WebSocket(this.url);

    this.ws.onopen = () => {
      console.log("✅ WebSocket connected");
      this.emit("connection", { status: "connected" });
    };

    this.ws.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data);
        console.log("📨 WebSocket message:", message);

        // Emit to specific channel handlers
        if (message.channel) {
          this.emit(message.channel, message.data);
        }

        // Emit to type handlers
        if (message.type) {
          this.emit(message.type, message);
        }

        // Emit to global handler
        this.emit("*", message);
      } catch (error) {
        console.error("Failed to parse WebSocket message:", error);
      }
    };

    this.ws.onerror = (error) => {
      console.error("❌ WebSocket error:", error);
      this.emit("error", error);
    };

    this.ws.onclose = () => {
      console.log("🔌 WebSocket disconnected");
      this.emit("disconnect", {});
      this.scheduleReconnect();
    };
  }

  disconnect() {
    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout);
      this.reconnectTimeout = null;
    }

    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }

  private scheduleReconnect() {
    if (this.reconnectTimeout) return;

    console.log(`🔄 Reconnecting in ${this.reconnectDelay}ms...`);
    this.reconnectTimeout = setTimeout(() => {
      this.reconnectTimeout = null;
      this.connect();
    }, this.reconnectDelay);
  }

  /**
   * Subscribe to events
   * @param channel - Event channel (e.g., 'alpha.signals', 'pm.orders')
   * @param handler - Callback function
   */
  on(channel: string, handler: EventHandler) {
    if (!this.handlers.has(channel)) {
      this.handlers.set(channel, []);
    }
    this.handlers.get(channel)!.push(handler);

    // Return unsubscribe function
    return () => {
      const handlers = this.handlers.get(channel);
      if (handlers) {
        const index = handlers.indexOf(handler);
        if (index > -1) {
          handlers.splice(index, 1);
        }
      }
    };
  }

  private emit(channel: string, data: any) {
    const handlers = this.handlers.get(channel);
    if (handlers) {
      handlers.forEach((handler) => handler(data));
    }
  }

  send(data: any) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
    } else {
      console.warn("WebSocket not connected, cannot send:", data);
    }
  }

  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN;
  }
}

// Singleton instance
let wsClient: WebSocketClient | null = null;

export function getWebSocketClient(): WebSocketClient {
  if (!wsClient) {
    const wsUrl = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000/ws";
    wsClient = new WebSocketClient(wsUrl);
  }
  return wsClient;
}

export function useWebSocket() {
  const client = getWebSocketClient();

  if (typeof window !== "undefined") {
    // Auto-connect on client side
    if (!client.isConnected()) {
      client.connect();
    }
  }

  return client;
}

