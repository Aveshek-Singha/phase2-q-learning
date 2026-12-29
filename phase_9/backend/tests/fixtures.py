from secrets import token_urlsafe
from uuid import uuid4

from app.config.constants import HEADER

PRIMARY = token_urlsafe(32)
SECONDARY = token_urlsafe(32)
AUTH = {HEADER: PRIMARY}
ITEM = {
    "id": str(uuid4()),
    "text": "Example",
    "page_title": "Test",
    "page_url": "https://example.org/",
    "source": "selection",
    "captured_at": "2026-10-01T12:00:00Z",
}
