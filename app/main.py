from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.routes.items import router as items_router
from app.database import async_session_factory, engine
from app.repositories.item_repository import ItemRepository
from app.schemas.item import Item
from app.schemas.response import ErrorDetail, ErrorEnvelope
from app.exceptions import ItemNotFoundError, EmptyPatchError, InvalidPaginationError
from app.api.routes.health import router as health_router
import logging
from app.config import settings
logger = logging.getLogger(__name__)
SEED_ITEMS = [
    Item(name="Apple", description="Fresh apple", price=10.0, tax=1.0),
    Item(name="Banana", description="Sweet banana", price=8.0, tax=0.5),
]


@asynccontextmanager
async def lifespan(_: FastAPI):
    #async with async_session_factory() as session:
    #    repository = ItemRepository(session)
    #    await repository.seed(SEED_ITEMS)

    yield

    await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(lifespan=lifespan)

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorEnvelope(
                error=ErrorDetail(code="http_error", message=str(exc.detail)),
            ).model_dump(),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ):
        return JSONResponse(
            status_code=422,
            content=ErrorEnvelope(
                error=ErrorDetail(
                    code="validation_error",
                    message="Request validation failed",
                    details=exc.errors(),
                ),
            ).model_dump(),
        )

    @app.exception_handler(ItemNotFoundError)
    async def item_not_found_error_handler(request: Request, exc: ItemNotFoundError):
        return JSONResponse(
            status_code=404,
            content=ErrorEnvelope(
                error=ErrorDetail(code="item_not_found", message=str(exc)),
            ).model_dump(),
        )

    @app.exception_handler(EmptyPatchError)
    async def empty_patch_error_handler(request: Request, exc: EmptyPatchError):
        return JSONResponse(
            status_code=400,
            content=ErrorEnvelope(
                error=ErrorDetail(code="empty_patch", message=exc.message),
            ).model_dump(),
        )

    @app.exception_handler(InvalidPaginationError)
    async def invalid_pagination_error_handler(request: Request, exc: InvalidPaginationError):
        return JSONResponse(
            status_code=400,
            content=ErrorEnvelope(
                error=ErrorDetail(code="invalid_pagination", message=exc.message),
            ).model_dump(),
        )
    @app.exception_handler(Exception)
    async def unexpected_error_handler(request: Request, exc: Exception):
        logger.exception(
            "Unexpected error occurred",
            request.method,
            request.url.path,
            exc_info=True,
        )
        message = "Internal server error"
        if settings.app_env == "dev":
            message = str(exc)
        return JSONResponse(
            status_code=500,
            content=ErrorEnvelope(
                error=ErrorDetail(
                    code="internal_server_error",
                    message=message,
                ),
            ).model_dump(),
        )
    app.include_router(health_router)
    app.include_router(items_router)
    return app


app = create_app()
