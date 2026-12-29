import logging
from collections.abc import AsyncIterator
from hmac import compare_digest
from typing import Annotated, cast

from fastapi import Depends, HTTPException, Request
from fastapi.security import APIKeyHeader
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.constants import HEADER
from app.retry.worker import Worker

logger = logging.getLogger(__name__)
header = APIKeyHeader(name=HEADER, auto_error=False)


def get_worker(request: Request) -> Worker:
    return cast(Worker, request.app.state.worker)


Runtime = Annotated[Worker, Depends(get_worker)]


async def get_session(worker: Runtime) -> AsyncIterator[AsyncSession]:
    async with worker.sessions() as db:
        yield db


Session = Annotated[AsyncSession, Depends(get_session)]


def find_key(keys: str, supplied: str) -> int | None:
    matches = [
        compare_digest(key.encode(), supplied.encode())
        for key in keys.split(",")
    ]
    if True in matches:
        return matches.index(True) + 1
    return None


def require_api_key(worker: Worker, key: str | None) -> None:
    keys = worker.config.api_keys.get_secret_value()
    index = find_key(keys, "" if key is None else key)
    if index is None:
        logger.warning("auth.rejected")
        raise HTTPException(401, "Invalid API key")
    logger.info("auth.accepted key_index=%s", index)
