"""
Each row is one GPS ping for a shipment at a point in time — this is
literally the dataset's hourly GPS rows, loaded in via data/seed.py.
The simulator (data/simulator.py) walks through these in order and
broadcasts them over WebSocket to fake a live feed.
"""
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer

from app.db.session import Base


class LocationPing(Base):
    __tablename__ = "location_pings"

    id = Column(Integer, primary_key=True, index=True)
    shipment_id = Column(Integer, ForeignKey("shipments.id"), index=True, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    recorded_at = Column(DateTime, nullable=False)
    inserted_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
