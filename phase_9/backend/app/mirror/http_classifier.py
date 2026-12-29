import logging
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime

from httpx import Response

from app.config.constants import MAX_RETRY_AFTER, RETRYABLE
from app.domain.errors import MirrorPermanentError, MirrorRetryableError

logger = logging.getLogger(__name__)


def parse_delay(value: str) -> float:
    if value.isdecimal():
        return min(float(value), MAX_RETRY_AFTER)
    return parse_date(value)


def parse_date(value: str) -> float:
    try:
        date = parsedate_to_datetime(value)
        seconds = (date - datetime.now(UTC)).total_seconds()
        return min(seconds, MAX_RETRY_AFTER)
    except (ValueError, TypeError, OverflowError) as error:
        logger.warning("mirror.invalid_retry_after")
        raise MirrorRetryableError("InvalidRetryAfter") from error


def check_response(response: Response) -> None:
    if response.is_success:
        return
    reason = f"HTTP {response.status_code}"
    if response.status_code in RETRYABLE:
        delay = parse_delay(response.headers.get("retry-after", "0"))
        raise MirrorRetryableError(reason, delay)
    raise MirrorPermanentError(reason)
