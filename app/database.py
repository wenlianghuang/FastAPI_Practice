from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


class Base(DeclarativeBase):
    pass


def create_engine() -> AsyncEngine:

    return create_async_engine(
        settings.database_url,
        echo=False,
    )


engine = create_engine()
async_session_factory = async_sessionmaker(engine, expire_on_commit=False)
