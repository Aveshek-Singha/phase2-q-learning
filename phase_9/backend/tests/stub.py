from collections.abc import Iterator

from app.schemas.item_schemas import ItemCreate


class Stub:
    def __init__(self, errors: list[Exception]) -> None:
        self.errors: Iterator[Exception] = iter(errors)

    async def upsert(self, item: ItemCreate) -> None:
        error = next(self.errors, None)
        if isinstance(error, Exception):
            raise error

    async def delete(self, key: str) -> None:
        return None
