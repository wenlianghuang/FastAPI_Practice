import os

os.environ.setdefault("PYTEST_RUNNING", "1")

from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete

from app.database import async_session_factory
from app.main import app
from app.models.item import ItemRecord


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as http_client:
        yield http_client


@pytest.fixture
async def clean_items_table() -> AsyncIterator[None]:
    async with async_session_factory() as session:
        await session.execute(delete(ItemRecord))
        await session.commit()
    yield
