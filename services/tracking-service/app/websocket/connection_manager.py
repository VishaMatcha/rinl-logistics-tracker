"""
Keeps track of every browser currently connected to the live feed and
broadcasts messages to all of them. This is the piece that makes
WebSocket different from a normal HTTP request: the connection stays
open, and the server can push data whenever it wants — it doesn't wait
to be asked.
"""
import json
import logging

from fastapi import WebSocket

logger = logging.getLogger("tracking-service.websocket")


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Client connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"Client disconnected. Total connections: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """Send a JSON message to every connected client. Drops dead sockets quietly."""
        dead_sockets = []
        payload = json.dumps(message, default=str)
        for connection in self.active_connections:
            try:
                await connection.send_text(payload)
            except Exception:
                dead_sockets.append(connection)
        for dead in dead_sockets:
            self.disconnect(dead)


# A single shared instance — every part of the app imports THIS object,
# so they're all broadcasting to the same pool of connected clients.
manager = ConnectionManager()
