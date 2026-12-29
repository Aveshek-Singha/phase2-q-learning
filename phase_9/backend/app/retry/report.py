import logging

from app.config.constants import EVENT
from app.db.models import Job
from app.domain.enums import Status
from app.retry.outcome import Outcome

logger = logging.getLogger(__name__)


def report(job: Job, result: Outcome, now: float) -> None:
    is_pending = result.status == Status.PENDING
    event = "attempt_failed" if is_pending else result.status
    due = result.next_attempt_at
    delay = 0.0 if due is None else due - now
    log = logger.info if result.status == Status.SUCCEEDED else logger.warning
    args = (event, job.item_id, job.id, result.attempts, delay)
    log(EVENT, *args, result.last_error)
