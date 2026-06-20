"""
One row = one shipment/truck run. This mirrors the structure of the
logistics dataset (vehicle id, route, ETA, status) so seeding from the
CSV is a direct mapping.
"""
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String

from app.db.session import Base


class Shipment(Base):
    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(String, index=True, nullable=False)
    origin = Column(String, nullable=False)
    destination = Column(String, nullable=False)
    status = Column(String, default="in_transit", index=True)  # in_transit | delayed | delivered
    eta_variation_hours = Column(Float, default=0.0)
    traffic_congestion_level = Column(Float, default=0.0)  # 0-10 scale, from dataset
    fuel_consumption_rate = Column(Float, default=0.0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
