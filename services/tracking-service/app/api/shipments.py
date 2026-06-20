"""
REST endpoints for shipments:
    GET  /api/shipments              -> list all (cached in Redis)
    GET  /api/shipments/{id}         -> single shipment
    POST /api/shipments              -> create (manager only)
    PATCH /api/shipments/{id}/status -> update status, broadcasts the change over WS
    GET  /api/shipments/{id}/history -> GPS ping history for the map trail
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import CurrentUser, get_current_user, require_manager
from app.db.session import get_db
from app.models.location_ping import LocationPing
from app.models.shipment import Shipment
from app.schemas.shipment import (
    LocationPingOut,
    ShipmentCreate,
    ShipmentOut,
    ShipmentStatusUpdate,
)
from app.services.cache import get_cached_shipments, invalidate_shipments_cache, set_cached_shipments
from app.websocket.connection_manager import manager

router = APIRouter(prefix="/api/shipments", tags=["shipments"])


@router.get("", response_model=list[ShipmentOut])
def list_shipments(db: Session = Depends(get_db), current_user: CurrentUser = Depends(get_current_user)):
    cached = get_cached_shipments()
    if cached is not None:
        return cached

    shipments = db.query(Shipment).order_by(Shipment.updated_at.desc()).all()
    result = [ShipmentOut.model_validate(s).model_dump() for s in shipments]
    set_cached_shipments(result)
    return result


@router.get("/{shipment_id}", response_model=ShipmentOut)
def get_shipment(shipment_id: int, db: Session = Depends(get_db), current_user: CurrentUser = Depends(get_current_user)):
    shipment = db.query(Shipment).filter(Shipment.id == shipment_id).first()
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
    return shipment


@router.post("", response_model=ShipmentOut, status_code=201)
def create_shipment(
    payload: ShipmentCreate,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(require_manager),
):
    shipment = Shipment(**payload.model_dump())
    db.add(shipment)
    db.commit()
    db.refresh(shipment)
    invalidate_shipments_cache()
    return shipment


@router.patch("/{shipment_id}/status", response_model=ShipmentOut)
async def update_status(
    shipment_id: int,
    payload: ShipmentStatusUpdate,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    shipment = db.query(Shipment).filter(Shipment.id == shipment_id).first()
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")

    shipment.status = payload.status
    db.commit()
    db.refresh(shipment)
    invalidate_shipments_cache()

    # Push the status change to every connected dashboard immediately.
    await manager.broadcast({
        "type": "status_update",
        "shipment_id": shipment.id,
        "vehicle_id": shipment.vehicle_id,
        "status": shipment.status,
    })
    return shipment


@router.get("/{shipment_id}/history", response_model=list[LocationPingOut])
def get_shipment_history(
    shipment_id: int,
    limit: int = 200,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    pings = (
        db.query(LocationPing)
        .filter(LocationPing.shipment_id == shipment_id)
        .order_by(LocationPing.recorded_at.asc())
        .limit(limit)
        .all()
    )
    return pings
