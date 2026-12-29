from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict

from app.domain.enums import Status


class Outcome(BaseModel):
    model_config = ConfigDict(frozen=True)
    status: Status
    attempts: int
    last_error: str | None = None
    next_attempt_at: float | None = None


@dataclass(frozen=True)
class Attempt:
    number: int
    now: float
