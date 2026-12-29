import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
)

from app.api import routes_health, routes_items
from app.api.error_handlers import HANDLERS
from app.config.constants import HEADER
from app.config.settings import Settings
from app.db.engine import open_database
from app.logging_setup import configure_logging
from app.mirror.protocol import MirrorClient
from app.mirror.supabase_client import SupabaseClient, open_http
from app.retry.worker import Worker


@asynccontextmanager
async def run_worker(worker: Worker) -> AsyncIterator[None]:
    task = asyncio.create_task(worker.run())
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings: Settings = app.state.config
    engine = await open_database(settings.database_path)
    try:
        async with run_services(app, engine):
            yield
    finally:
        await engine.dispose()


@asynccontextmanager
async def run_services(
    app: FastAPI, engine: AsyncEngine
) -> AsyncIterator[None]:
    settings = app.state.config
    async with open_http(settings) as http:
        default = SupabaseClient(settings, http)
        worker = configure_worker(app, async_sessionmaker(engine), default)
        async with run_worker(worker):
            yield


def configure_worker(
    app: FastAPI,
    sessions: async_sessionmaker[AsyncSession],
    default: MirrorClient,
) -> Worker:
    client = default if app.state.client is None else app.state.client
    worker = Worker(app.state.config, sessions, client, asyncio.Event())
    app.state.worker = worker
    return worker


def configure_api(app: FastAPI, config: Settings) -> None:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[config.extension_origin],
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=[HEADER, "Content-Type"],
    )


def add_routes(app: FastAPI) -> None:
    for kind, handler in HANDLERS.items():
        app.add_exception_handler(kind, handler)
    app.include_router(routes_health.router)
    app.include_router(routes_items.router)


def create_app(
    config: Settings, client: MirrorClient | None = None
) -> FastAPI:
    app = FastAPI(lifespan=lifespan)
    app.state.config = config
    app.state.client = client
    configure_api(app, config)
    add_routes(app)
    return app


def start() -> FastAPI:
    config = Settings()
    configure_logging(config.log_level)
    return create_app(config)
