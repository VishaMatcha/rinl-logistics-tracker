"""
Internal-only endpoint that the data/simulator.py script calls. It's
deliberately NOT under /api and NOT protected by JWT, because it's
meant to be called from the simulator process on the same machine/
network, not by browsers. In a real production setup this would be
locked to internal network access only (e.g. not exposed past an
internal load balancer, or protected by a separate service-to-service
secret).
"""
from fastapi import APIRouter

from app.schemas.shipment import LiveLocationEvent
from app.websocket.connection_manager import manager

router = APIRouter(prefix="/internal", tags=["internal"])


@router.post("/broadcast-location")
async def broadcast_location(event: LiveLocationEvent):
    await manager.broadcast(event.model_dump())
    return {"broadcasted": True, "connections": len(manager.active_connections)}
