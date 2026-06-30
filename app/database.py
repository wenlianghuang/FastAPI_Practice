import os

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from app.config import settings


class Base(DeclarativeBase):
    pass


def create_engine() -> AsyncEngine:
    engine_kwargs: dict = {"echo": False}
    if os.getenv("CI") or os.getenv("PYTEST_RUNNING"):
        engine_kwargs["poolclass"] = NullPool

    return create_async_engine(
        settings.database_url,
        **engine_kwargs,
    )


engine = create_engine()
async_session_factory = async_sessionmaker(engine, expire_on_commit=False)
