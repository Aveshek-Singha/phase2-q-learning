import asyncio
import logging
from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass
from time import time

from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.config.settings import Settings
from app.db.models import Job
from app.domain.enums import Operation, Status
from app.domain.errors import (
    MirrorPermanentError,
    MirrorRetryableError,
    QueueUnavailableError,
)
from app.mirror.protocol import MirrorClient
from app.repositories.mirror_jobs import fetch_due, record
from app.retry.backoff import failed
from app.retry.outcome import Attempt, Outcome
from app.retry.report import report
from app.schemas.item_schemas import ItemCreate

logger = logging.getLogger(__name__)


async def deliver(client: MirrorClient, job: Job) -> None:
    if job.operation == Operation.DELETE:
        return await client.delete(job.item_id)
    if job.payload_json is None:
        raise MirrorPermanentError("MissingSnapshot")
    await client.upsert(parse_snapshot(job.payload_json))


def parse_snapshot(payload: str) -> ItemCreate:
    try:
        return ItemCreate.model_validate_json(payload)
    except ValidationError as error:
        logger.error("mirror.invalid_snapshot")
        raise MirrorPermanentError("InvalidSnapshot") from error


@dataclass(frozen=True)
class Worker:
    config: Settings
    sessions: async_sessionmaker[AsyncSession]
    client: MirrorClient
    wake: asyncio.Event
    clock: Callable[[], float] = time

    async def attempt(self, job: Job) -> Outcome:
        number = job.attempts + 1
        try:
            await deliver(self.client, job)
            return Outcome(status=Status.SUCCEEDED, attempts=number)
        except (MirrorRetryableError, MirrorPermanentError) as error:
            logger.warning("mirror.failure job_id=%d error=%s", job.id, error)
            return failed(error, Attempt(number, self.clock()), self.config)

    async def process(self, job: Job) -> None:
        result = await self.attempt(job)
        async with self.sessions.begin() as db:
            is_current = await record(db, job, result)
        if is_current:
            report(job, result, self.clock())

    async def step(self) -> bool:
        async with self.sessions() as db:
            job = await fetch_due(db, self.clock())
        if job is None:
            return False
        await self.process(job)
        return True

    async def drain(self) -> None:
        while await self.step():
            await asyncio.sleep(0)

    async def cycle(self) -> None:
        self.wake.clear()
        try:
            await self.drain()
        except SQLAlchemyError as error:
            logger.error("worker.cycle_failed error=%s", type(error).__name__)
            raise QueueUnavailableError("Unable to process queue") from error

    async def wait_for_work(self) -> None:
        with suppress(TimeoutError):
            await asyncio.wait_for(
                self.wake.wait(), self.config.worker_poll_seconds
            )

    async def run(self) -> None:
        while True:
            try:
                await self.cycle()
                await self.wait_for_work()
            except QueueUnavailableError:
                await asyncio.sleep(self.config.worker_poll_seconds)
