"""
The 'users' table. This is the single source of truth for who's allowed
to log in. role distinguishes "manager" (sees all dashboards) from
"operator" (logs shipment updates) — used later for permission checks.
"""
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String

from app.db.session import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="operator", nullable=False)  # "operator" | "manager"
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
