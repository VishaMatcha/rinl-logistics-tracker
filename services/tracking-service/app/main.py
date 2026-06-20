"""
Run with:
    uvicorn app.main:app --reload --port 8002
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.internal import router as internal_router
from app.api.shipments import router as shipments_router
from app.core.config import settings
from app.db.session import Base, engine
from app.models import location_ping, shipment  # noqa: F401
from app.websocket.routes import router as ws_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(shipments_router)
app.include_router(ws_router)
app.include_router(internal_router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "tracking-service"}
