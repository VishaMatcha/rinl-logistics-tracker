from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ShipmentOut(BaseModel):
    id: int
    vehicle_id: str
    origin: str
    destination: str
    status: str
    eta_variation_hours: float
    traffic_congestion_level: float
    fuel_consumption_rate: float
    updated_at: datetime

    class Config:
        from_attributes = True


class ShipmentCreate(BaseModel):
    vehicle_id: str = Field(min_length=1, max_length=50)
    origin: str
    destination: str
    status: str = Field(default="in_transit", pattern="^(in_transit|delayed|delivered)$")
    eta_variation_hours: float = 0.0
    traffic_congestion_level: float = 0.0
    fuel_consumption_rate: float = 0.0


class ShipmentStatusUpdate(BaseModel):
    status: str = Field(pattern="^(in_transit|delayed|delivered)$")


class LocationPingOut(BaseModel):
    id: int
    shipment_id: int
    latitude: float
    longitude: float
    recorded_at: datetime

    class Config:
        from_attributes = True


class LiveLocationEvent(BaseModel):
    """Shape of every message pushed down the WebSocket."""
    type: str = "location_update"
    shipment_id: int
    vehicle_id: str
    latitude: float
    longitude: float
    recorded_at: datetime
    status: Optional[str] = None
