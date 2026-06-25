import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Application settings. Override DATABASE_URL for multi-instance deployments."""

    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://app:appsecret@localhost:5433/items",
    )


settings = Settings()
