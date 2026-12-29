from typing import Protocol

from app.schemas.item_schemas import ItemCreate


class MirrorClient(Protocol):
    async def upsert(self, item: ItemCreate) -> None: ...
    async def delete(self, key: str) -> None: ...
