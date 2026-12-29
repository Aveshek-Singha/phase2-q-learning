import argparse
import asyncio
from time import time

from sqlalchemy import Update, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.config.settings import Settings
from app.db.engine import open_database
from app.db.models import Job
from app.domain.enums import Operation, Status
from app.retry.outcome import Outcome


def reset_job(job_id: int) -> Update:
    query = update(Job).where(Job.id == job_id, Job.status == Status.DEAD)
    valid = (Job.operation == Operation.DELETE) | Job.payload_json.is_not(None)
    state = Outcome(status=Status.PENDING, attempts=0, next_attempt_at=time())
    return query.where(valid).values(**state.model_dump())


async def requeue(db: AsyncSession, job_id: int) -> bool:
    query = reset_job(job_id).returning(Job.id)
    return await db.scalar(query) is not None


async def restart(job_id: int) -> bool:
    engine = await open_database(Settings().database_path)
    try:
        async with async_sessionmaker(engine).begin() as db:
            return await requeue(db, job_id)
    finally:
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(description="Retry one dead mirror job")
    parser.add_argument("job_id", type=int)
    job_id = parser.parse_args().job_id
    if asyncio.run(restart(job_id)):
        print(f"Requeued job {job_id}")
        return
    parser.error("No eligible dead job with this ID")


if __name__ == "__main__":
    main()
