import pytest

from app.db.models import Job
from app.domain.enums import Operation, Status
from app.repositories import mirror_jobs
from app.retry.outcome import Outcome
from app.retry.worker import Worker
from app.schemas.item_schemas import ItemCreate
from app.services.item_service import remove, save
from tests.fixtures import ITEM


async def insert(worker: Worker) -> None:
    async with worker.sessions() as db:
        await save(db, ItemCreate.model_validate(ITEM))


@pytest.mark.anyio
async def test_cancelled_upsert(worker: Worker) -> None:
    await insert(worker)
    async with worker.sessions() as db:
        await remove(db, ITEM["id"])
        job = await mirror_jobs.fetch_due(db, worker.clock())
        assert job is not None
        assert job.operation == Operation.DELETE
    assert await worker.step()


async def get_pending(worker: Worker) -> Job:
    await insert(worker)
    async with worker.sessions() as db:
        job = await mirror_jobs.fetch_due(db, worker.clock())
    assert job is not None
    return job


async def delete_item(worker: Worker) -> None:
    async with worker.sessions() as db:
        await remove(db, ITEM["id"])


@pytest.mark.anyio
async def test_late_ack(worker: Worker) -> None:
    job = await get_pending(worker)
    await delete_item(worker)
    result = Outcome(status=Status.SUCCEEDED, attempts=1)
    async with worker.sessions.begin() as db:
        assert await mirror_jobs.record(db, job, result) is False
