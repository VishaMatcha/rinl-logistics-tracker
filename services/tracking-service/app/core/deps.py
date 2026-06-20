"""
The tracking-service doesn't own the users table — auth-service does.
So instead of querying a User model, it just verifies the JWT signature
and trusts the claims embedded in it (id, email, role). This is the
standard pattern for microservices sharing one JWT secret: each service
verifies independently, none of them need to call each other over the
network just to check "is this user logged in?"
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt

from app.core.config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=True)


class CurrentUser:
    def __init__(self, id: int, email: str, role: str):
        self.id = id
        self.email = email
        self.role = role


def get_current_user(token: str = Depends(oauth2_scheme)) -> CurrentUser:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        if payload.get("type") != "access":
            raise credentials_exception
        return CurrentUser(id=int(payload["sub"]), email=payload.get("email", ""), role=payload.get("role", "operator"))
    except (JWTError, KeyError, ValueError):
        raise credentials_exception


def require_manager(current_user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    """Use as a dependency on routes only managers should access."""
    if current_user.role != "manager":
        raise HTTPException(status_code=403, detail="Manager role required")
    return current_user
