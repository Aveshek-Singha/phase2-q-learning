from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response

from app.api.dependencies import Runtime, Session, header
from app.api.protected_route import ProtectedRoute
from app.config.constants import ITEMS, PAGE_MAX, PAGE_SIZE
from app.repositories.items import read_page
from app.schemas.item_schemas import ItemCreate, ItemRead
from app.services import item_service

router = APIRouter(
    prefix=ITEMS, route_class=ProtectedRoute, dependencies=[Depends(header)]
)
Limit = Annotated[int, Query(ge=1, le=PAGE_MAX)]
Offset = Annotated[int, Query(ge=0)]


@router.post("", status_code=201, responses={200: {"model": ItemRead}})
async def create_item(
    data: ItemCreate, response: Response, worker: Runtime
) -> ItemRead:
    async with worker.sessions() as db:
        item, is_new = await item_service.save(db, data)
    response.status_code = 201 if is_new else 200
    worker.wake.set()
    return item


@router.get("")
async def list_items(
    db: Session, limit: Limit = PAGE_SIZE, offset: Offset = 0
) -> list[ItemRead]:
    return await read_page(db, limit, offset)


@router.delete("/{id}", status_code=204)
async def delete_item(id: UUID, db: Session, worker: Runtime) -> None:
    await item_service.remove(db, str(id))
    worker.wake.set()
