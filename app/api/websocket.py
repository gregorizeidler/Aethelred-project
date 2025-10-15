"""
WebSocket support for real-time updates.
"""
from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

from fastapi import WebSocket, WebSocketDisconnect
from redis import Redis

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections and broadcasts."""

    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Client connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"Client disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        await websocket.send_json(message)

    async def broadcast(self, message: dict):
        """Send message to all connected clients."""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error sending to client: {e}")
                disconnected.append(connection)
        
        # Remove dead connections
        for conn in disconnected:
            try:
                self.active_connections.remove(conn)
            except ValueError:
                pass


manager = ConnectionManager()


async def redis_subscriber(redis_url: str):
    """
    Subscribe to Redis channels and broadcast to WebSocket clients.
    Run this as a background task.
    """
    redis = Redis.from_url(redis_url, decode_responses=True)
    pubsub = redis.pubsub()
    
    # Subscribe to all event channels
    channels = [
        "data.ready",
        "thesis.weekly",
        "alpha.signals",
        "pm.orders",
        "risk.review",
    ]
    pubsub.subscribe(*channels)
    
    logger.info(f"Redis subscriber started, listening to: {channels}")
    
    try:
        while True:
            message = pubsub.get_message()
            if message and message["type"] == "message":
                channel = message["channel"]
                data = json.loads(message["data"])
                
                # Broadcast to all WebSocket clients
                event = {
                    "type": "event",
                    "channel": channel,
                    "data": data,
                    "timestamp": data.get("ts"),
                }
                
                await manager.broadcast(event)
                logger.debug(f"Broadcasted event from {channel}: {data}")
            
            await asyncio.sleep(0.1)  # Don't hammer Redis
    except Exception as e:
        logger.exception(f"Redis subscriber error: {e}")
    finally:
        pubsub.close()
        redis.close()

