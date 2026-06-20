"""
The actual WebSocket endpoint clients connect to:
    ws://localhost:8002/ws/live-tracking?token=<jwt>

Flow:
1. Browser opens the connection with its JWT as a query param.
2. We verify the token before accepting — unauthenticated sockets are
   rejected immediately (policy violation close code 1008).
3. Once accepted, the socket just sits open. The simulator script
   (data/simulator.py) calls manager.broadcast(...) independently,
   pushing location updates to every connected client.
4. We also listen for incoming messages so clients can send a simple
   ping/pong or filter requests later if needed.
"""
import logging

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.core.ws_auth import verify_ws_token
from app.websocket.connection_manager import manager

logger = logging.getLogger("tracking-service.ws_routes")
router = APIRouter()


@router.websocket("/ws/live-tracking")
async def live_tracking_ws(websocket: WebSocket, token: str = Query(...)):
    payload = verify_ws_token(token)
    if payload is None:
        await websocket.close(code=1008)  # 1008 = policy violation (used here for "unauthorized")
        return

    await manager.connect(websocket)
    try:
        while True:
            # We don't require clients to send anything, but reading keeps
            # the connection alive and lets us detect disconnects promptly.
            data = await websocket.receive_text()
            logger.debug(f"Received from client: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
