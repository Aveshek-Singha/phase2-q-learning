from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from email.utils import format_datetime

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr, ValidationError

from app.config.constants import ITEMS
from app.config.settings import Settings
from app.domain.errors import MirrorRetryableError
from app.mirror.http_classifier import parse_delay
from tests.fixtures import ITEM


def test_date_hint() -> None:
    future = datetime.now(UTC) + timedelta(seconds=45)
    assert 40 <= parse_delay(format_datetime(future)) <= 45
    with pytest.raises(MirrorRetryableError):
        parse_delay("not a date")


def test_concurrent_replay(client: TestClient) -> None:
    with ThreadPoolExecutor(max_workers=3) as pool:
        requests = [
            pool.submit(client.post, ITEMS, json=ITEM) for _ in range(3)
        ]
    codes = sorted(req.result().status_code for req in requests)
    assert codes == [200, 200, 201]
    assert len(client.get(ITEMS).json()) == 1


def test_openapi(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()
    assert schema["paths"][ITEMS]["post"]["security"]


def test_reject_empty_rotation_slot(config: Settings) -> None:
    with pytest.raises(ValidationError):
        Settings(
            api_keys=SecretStr(config.api_keys.get_secret_value() + ","),
            supabase_secret_key=config.supabase_secret_key,
            supabase_url=config.supabase_url,
        )
