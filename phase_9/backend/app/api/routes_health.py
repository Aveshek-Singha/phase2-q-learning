from fastapi import APIRouter
from sqlalchemy import select

from app.api.dependencies import Session
from app.config.constants import HEALTH

router = APIRouter()


@router.get(HEALTH)
async def get_health(db: Session) -> dict[str, str]:
    await db.scalar(select(1))
    return {"status": "ok"}
