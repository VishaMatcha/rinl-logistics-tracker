"""
WebSocket connections can't easily send an 'Authorization: Bearer' header
from a browser, so the token is passed as a query string:
    ws://localhost:8002/ws/live-tracking?token=<jwt>
This function verifies that token the same way the REST routes do.
"""
from jose import JWTError, jwt

from app.core.config import settings


def verify_ws_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        if payload.get("type") != "access":
            return None
        return payload
    except JWTError:
        return None
