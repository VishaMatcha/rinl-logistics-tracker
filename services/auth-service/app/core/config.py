"""
Central configuration for the auth-service.
Reads everything from environment variables (loaded from .env in dev).
Never hardcode secrets here — this file only defines WHAT settings exist,
not their real values.
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # --- App ---
    APP_NAME: str = "RINL Auth Service"
    ENV: str = "development"

    # --- Database ---
    DATABASE_URL: str = "postgresql+psycopg2://rinl_user:rinl_pass@localhost:5432/rinl_db"

    # --- JWT ---
    JWT_SECRET_KEY: str = "change-this-in-env-file"  # overridden by .env
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # --- CORS ---
    ALLOWED_ORIGINS: str = "http://localhost:4200,http://localhost:3000"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
