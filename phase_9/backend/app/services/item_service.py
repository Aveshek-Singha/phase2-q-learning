import logging

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories import items, mirror_jobs
from app.schemas.item_schemas import ItemCreate, ItemRead

logger = logging.getLogger(__name__)


async def add_job(db: AsyncSession, data: ItemCreate) -> None:
    if await items.has_tombstone(db, str(data.id)):
        raise HTTPException(409, "Deleted ID. Capture again.")
    mirror_jobs.enqueue(db, data)


async def insert_and_queue(db: AsyncSession, data: ItemCreate) -> bool:
    is_new = await items.insert_item(db, data)
    if is_new:
        await add_job(db, data)
    return is_new


async def save(db: AsyncSession, data: ItemCreate) -> tuple[ItemRead, bool]:
    async with db.begin():
        is_new = await insert_and_queue(db, data)
        result = await items.read_item(db, str(data.id))
    event = "saved" if is_new else "replayed"
    logger.info("item.%s item_id=%s", event, data.id)
    return result, is_new


async def remove(db: AsyncSession, key: str) -> None:
    async with db.begin():
        is_deleted = await items.delete_item(db, key)
        if is_deleted is False:
            raise HTTPException(404, "Item not found")
        await mirror_jobs.queue_delete(db, key)
    logger.info("item.deleted item_id=%s", key)
