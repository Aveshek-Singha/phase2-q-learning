from random import uniform

from app.config.settings import Settings
from app.domain.enums import Status
from app.domain.errors import MirrorRetryableError
from app.retry.outcome import Attempt, Outcome


def next_delay(attempt: int, config: Settings) -> float:
    ceiling = config.retry_base_seconds * 2 ** (attempt - 1)
    delay = min(config.retry_max_delay_seconds, ceiling)
    return uniform(delay / 2, delay)


def failed(error: Exception, attempt: Attempt, config: Settings) -> Outcome:
    number = attempt.number
    if number >= config.retry_max_attempts:
        return exhausted(error, number)
    if isinstance(error, MirrorRetryableError):
        due = attempt.now + max(error.delay, next_delay(number, config))
        return reschedule(number, due, str(error))
    return exhausted(error, number)


def exhausted(error: Exception, number: int) -> Outcome:
    return Outcome(status=Status.DEAD, attempts=number, last_error=str(error))


def reschedule(attempt: int, due: float, reason: str) -> Outcome:
    return Outcome(
        status=Status.PENDING,
        attempts=attempt,
        last_error=reason,
        next_attempt_at=due,
    )
