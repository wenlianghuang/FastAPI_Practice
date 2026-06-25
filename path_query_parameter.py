"""
Items API — path & query parameters practice.

Business logic lives under ``app/`` (routes → services → repositories → database).
This module is the uvicorn entry point only.

Run:
    uv run uvicorn path_query_parameter:app --reload

Multi-worker / multi-instance (shared PostgreSQL):
    DATABASE_URL="postgresql+asyncpg://user:pass@host:5432/items" \\
        uv run uvicorn path_query_parameter:app --workers 4
"""

from app.main import app

__all__ = ["app"]


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("path_query_parameter:app", host="0.0.0.0", port=8000, reload=True)
