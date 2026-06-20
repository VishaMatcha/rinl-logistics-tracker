from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "RINL Tracking Service"
    ENV: str = "development"

    DATABASE_URL: str = "postgresql+psycopg2://rinl_user:rinl_pass@localhost:5432/rinl_db"
    REDIS_URL: str = "redis://localhost:6379/0"

    # Must match the auth-service's secret — both services verify the same tokens.
    JWT_SECRET_KEY: str = "change-this-in-env-file"
    JWT_ALGORITHM: str = "HS256"

    ALLOWED_ORIGINS: str = "http://localhost:4200,http://localhost:3000"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
