from datetime import UTC, datetime

from sqlalchemy import Select, delete, select
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Item, Job
from app.domain.enums import Operation
from app.schemas.item_schemas import ItemCreate, ItemRead, MirrorState


async def insert_item(db: AsyncSession, data: ItemCreate) -> bool:
    query = insert(Item).values(**data.model_dump(mode="json"))
    statement = query.on_conflict_do_nothing().returning(Item.id)
    return await db.scalar(statement) is not None


async def delete_item(db: AsyncSession, key: str) -> bool:
    query = delete(Item).where(Item.id == key).returning(Item.id)
    return await db.scalar(query) is not None


def build_read(item: Item, job: Job) -> ItemRead:
    created = datetime.fromtimestamp(item.created_at, UTC)
    state = MirrorState.model_validate(job, from_attributes=True)
    data = ItemCreate.model_validate(item, from_attributes=True)
    return ItemRead(**data.model_dump(), created_at=created, mirror=state)


def select_items() -> Select[tuple[Item, Job]]:
    latest = (
        select(Job.id).where(Job.item_id == Item.id).order_by(Job.id.desc())
    )
    value = latest.limit(1).correlate(Item).scalar_subquery()
    return select(Item, Job).join(Job, Job.id == value)


async def read_item(db: AsyncSession, key: str) -> ItemRead:
    result = await db.execute(select_items().where(Item.id == key))
    item, job = result.one()
    return build_read(item, job)


async def read_page(
    db: AsyncSession, limit: int, offset: int
) -> list[ItemRead]:
    ordered = select_items().order_by(Item.created_at.desc(), Item.id)
    rows = await db.execute(ordered.limit(limit).offset(offset))
    return [build_read(item, job) for item, job in rows]


async def has_tombstone(db: AsyncSession, key: str) -> bool:
    query = select(Job.id).where(
        Job.item_id == key, Job.operation == Operation.DELETE
    )
    return await db.scalar(query.limit(1)) is not None
