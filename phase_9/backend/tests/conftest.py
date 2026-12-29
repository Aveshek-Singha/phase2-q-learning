import asyncio
from collections.abc import AsyncIterator, Iterator
from pathlib import Path
from secrets import token_urlsafe
from time import time

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.config.settings import Settings
from app.db.engine import open_database
from app.main import create_app
from app.retry.worker import Worker
from tests.fixtures import AUTH, PRIMARY, SECONDARY
from tests.stub import Stub


@pytest.fixture
def config(tmp_path: Path) -> Settings:
    return build_settings(tmp_path).model_copy(
        update={
            "retry_base_seconds": 0.02,
            "worker_poll_seconds": 0.01,
            "retry_max_attempts": 3,
        }
    )


def build_settings(tmp_path: Path) -> Settings:
    return Settings(
        api_keys=SecretStr(f"{PRIMARY},{SECONDARY}"),
        database_path=tmp_path / "test.db",
        supabase_url="https://example.supabase.co",
        supabase_secret_key=SecretStr(token_urlsafe(32)),
    )


@pytest.fixture
def client(config: Settings) -> Iterator[TestClient]:
    with TestClient(create_app(config, Stub([])), headers=AUTH) as session:
        yield session


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


def future() -> float:
    return time() + 60


@pytest.fixture
async def worker(config: Settings) -> AsyncIterator[Worker]:
    engine = await open_database(config.database_path)
    sessions = async_sessionmaker(engine)
    wake = asyncio.Event()
    try:
        yield Worker(config, sessions, Stub([]), wake, future)
    finally:
        await engine.dispose()
