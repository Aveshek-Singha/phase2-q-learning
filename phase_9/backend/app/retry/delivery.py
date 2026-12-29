import logging

from pydantic import ValidationError

from app.db.models import Job
from app.domain.enums import Operation
from app.domain.errors import MirrorPermanentError
from app.mirror.protocol import MirrorClient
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
