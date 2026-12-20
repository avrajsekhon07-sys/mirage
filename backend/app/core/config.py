from pydantic_settings import BaseSettings
import secrets
from typing import List

from pydantic import Field
import os

class Settings(BaseSettings):
    APP_NAME: str = "Mirage"
    DEBUG: bool = False
    # REQUIRED in production — set via environment variable, never hardcode.
    # Generate: python -c "import secrets; print(secrets.token_hex(32))"
    # If it is not set, a random key is made at startup (logins then reset whenever the server restarts).
    SECRET_KEY: str = Field(default_factory=lambda: secrets.token_hex(32))
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/mirage"
    ALLOWED_ORIGINS: List[str] = ["*"]
    WS_HEARTBEAT_INTERVAL: int = 30
    SIMULATOR_INTERVAL_SECONDS: float = 5.0

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
