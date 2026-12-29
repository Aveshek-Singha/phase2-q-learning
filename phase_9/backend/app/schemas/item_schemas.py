from datetime import datetime
from uuid import UUID

from pydantic import AnyHttpUrl, AwareDatetime, BaseModel, ConfigDict, Field

from app.config.constants import TEXT_MAX, TITLE_MAX
from app.domain.enums import CaptureSource, Status


class Schema(BaseModel):
    model_config = ConfigDict(
        extra="forbid", frozen=True, str_strip_whitespace=True
    )


class ItemCreate(Schema):
    id: UUID
    text: str = Field(min_length=1, max_length=TEXT_MAX)
    page_title: str = Field(max_length=TITLE_MAX)
    page_url: AnyHttpUrl
    source: CaptureSource
    captured_at: AwareDatetime


class MirrorState(Schema):
    status: Status
    attempts: int
    last_error: str | None
    next_attempt_at: datetime | None


class ItemRead(ItemCreate):
    created_at: datetime
    mirror: MirrorState
