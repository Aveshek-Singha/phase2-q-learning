import json
from secrets import token_urlsafe

import httpx
import pytest

from app.config.constants import PREFER
from app.config.settings import Settings
from app.domain.errors import MirrorPermanentError, MirrorRetryableError
from app.mirror.http_classifier import check_response
from app.mirror.supabase_client import SupabaseClient
from app.schemas.item_schemas import ItemCreate
from tests.fixtures import ITEM

TEST_KEY = token_urlsafe(32)


def respond(request: httpx.Request) -> httpx.Response:
    assert request.headers["apikey"] == TEST_KEY
    assert "authorization" not in request.headers
    assert request.method == "POST"
    if request.url.path == "/rest/v1/captured_items":
        return verify_post(request)
    return verify_delete(request)


def verify_delete(request: httpx.Request) -> httpx.Response:
    assert request.url.path == "/rest/v1/rpc/delete_capture"
    assert json.loads(request.content) == {"capture_id": ITEM["id"]}
    return httpx.Response(204)


def verify_post(request: httpx.Request) -> httpx.Response:
    assert request.url.params["on_conflict"] == "id"
    assert request.headers["prefer"] == PREFER
    assert ItemCreate.model_validate_json(request.content).text == ITEM["text"]
    return httpx.Response(201)


@pytest.mark.anyio
async def test_contract(config: Settings) -> None:
    transport = httpx.MockTransport(respond)
    async with httpx.AsyncClient(
        transport=transport, headers={"apikey": TEST_KEY}
    ) as client:
        mirror = SupabaseClient(config, client)
        await mirror.upsert(ItemCreate.model_validate(ITEM))
        await mirror.delete(ITEM["id"])


def timeout(request: httpx.Request) -> httpx.Response:
    raise httpx.ReadTimeout("test")


@pytest.mark.anyio
async def test_timeout(config: Settings) -> None:
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(timeout)
    ) as client:
        with pytest.raises(MirrorRetryableError, match="ReadTimeout"):
            await SupabaseClient(config, client).delete(ITEM["id"])


@pytest.mark.parametrize(
    "status", [408, 429, 500, 502, 503, 504, 520, 521, 522, 523, 524]
)
def test_retryable(status: int) -> None:
    with pytest.raises(MirrorRetryableError) as result:
        check_response(httpx.Response(status, headers={"Retry-After": "15"}))
    assert result.value.delay == 15


@pytest.mark.parametrize("status", [400, 401, 403, 404, 409, 422, 302])
def test_permanent(status: int) -> None:
    with pytest.raises(MirrorPermanentError):
        check_response(httpx.Response(status))
