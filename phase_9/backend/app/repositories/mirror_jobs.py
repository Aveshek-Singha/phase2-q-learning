from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Job
from app.domain.enums import Operation, Status
from app.retry.outcome import Outcome
from app.schemas.item_schemas import ItemCreate


def enqueue(db: AsyncSession, data: ItemCreate) -> None:
    payload = data.model_dump_json()
    job = Job(
        item_id=str(data.id), operation=Operation.UPSERT, payload_json=payload
    )
    db.add(job)


async def queue_delete(db: AsyncSession, key: str) -> None:
    query = update(Job).where(Job.item_id == key)
    pending = query.where(Job.status == Status.PENDING)
    await db.execute(
        pending.values(status=Status.CANCELLED, next_attempt_at=None)
    )
    await db.execute(query.values(payload_json=None))
    db.add(Job(item_id=key, operation=Operation.DELETE))


async def fetch_due(db: AsyncSession, now: float) -> Job | None:
    query = select(Job).where(
        Job.status == Status.PENDING, Job.next_attempt_at <= now
    )
    return await db.scalar(query.order_by(Job.id).limit(1))


async def record(db: AsyncSession, job: Job, result: Outcome) -> bool:
    query = update(Job).where(Job.id == job.id, Job.status == Status.PENDING)
    statement = query.values(**result.model_dump()).returning(Job.id)
    return await db.scalar(statement) is not None
