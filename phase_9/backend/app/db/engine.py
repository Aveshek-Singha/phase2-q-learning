from pathlib import Path

from sqlalchemy import URL
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from app.config.constants import BUSY_TIMEOUT
from app.db.models import Base


async def open_database(path: Path) -> AsyncEngine:
    path.parent.mkdir(parents=True, exist_ok=True)
    url = URL.create("sqlite+aiosqlite", database=str(path))
    opts = {"timeout": BUSY_TIMEOUT}
    engine = create_async_engine(url, connect_args=opts, hide_parameters=True)
    await initialize(engine)
    return engine


async def initialize(engine: AsyncEngine) -> None:
    async with engine.begin() as connection:
        await connection.exec_driver_sql("PRAGMA journal_mode=WAL")
        await connection.run_sync(Base.metadata.create_all)
