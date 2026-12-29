class MirrorPermanentError(Exception):
    """Stop delivery until the operator fixes the cause."""


class MirrorRetryableError(Exception):
    """Retry after the service recovers."""

    def __init__(self, reason: str, delay: float = 0) -> None:
        super().__init__(reason)
        self.delay = delay


class QueueUnavailableError(Exception):
    """Pause delivery while the local queue is unavailable."""
