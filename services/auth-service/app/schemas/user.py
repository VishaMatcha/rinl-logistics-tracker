"""
Pydantic schemas define the EXACT shape of JSON going in and out of the API.
Keeping these separate from the SQLAlchemy models (models/user.py) means
we never accidentally leak fields like hashed_password to the client.
"""
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=100)
    password: str = Field(min_length=8, max_length=128)
    role: str = Field(default="operator", pattern="^(operator|manager)$")


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str

    class Config:
        from_attributes = True  # allows .from_orm-style conversion from SQLAlchemy objects


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str
