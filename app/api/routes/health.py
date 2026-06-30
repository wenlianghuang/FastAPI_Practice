from fastapi import APIRouter, Response, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import engine

router = APIRouter(tags=["health"])

@router.get("/health", status_code=status.HTTP_200_OK)
async def health():
    return Response(status_code=status.HTTP_200_OK)

@router.get('/ready', status_code=status.HTTP_200_OK)
async def ready(response: Response):
    """Readiness: app can serve traffic (DB reachable)."""
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception as e:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return Response(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, content=str(e))
    return Response(status_code=status.HTTP_200_OK)