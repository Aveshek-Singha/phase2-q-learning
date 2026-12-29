import logging

import httpx

from app.config import constants
from app.config.settings import Settings
from app.domain.errors import MirrorRetryableError
from app.mirror.http_classifier import check_response
from app.schemas.item_schemas import ItemCreate

logger = logging.getLogger(__name__)


def open_http(settings: Settings) -> httpx.AsyncClient:
    key = settings.supabase_secret_key.get_secret_value()
    timeout = httpx.Timeout(
        constants.READ_TIMEOUT, connect=constants.CONNECT_TIMEOUT
    )
    return httpx.AsyncClient(
        headers={"apikey": key}, timeout=timeout, trust_env=False
    )


class SupabaseClient:
    def __init__(self, settings: Settings, client: httpx.AsyncClient) -> None:
        self.client = client
        base = f"{settings.supabase_url}/rest/v1"
        self.url = f"{base}/{settings.supabase_table}"
        self.delete_url = f"{base}/rpc/delete_capture"

    async def send(self, request: httpx.Request) -> None:
        try:
            check_response(await self.client.send(request))
        except httpx.RequestError as error:
            name = type(error).__name__
            logger.warning("mirror.transport_error error=%s", name)
            raise MirrorRetryableError(name) from error

    async def upsert(self, item: ItemCreate) -> None:
        url = self.url + "?on_conflict=id"
        headers = {"Prefer": constants.PREFER}
        body = item.model_dump(mode="json")
        request = self.client.build_request(
            "POST", url, headers=headers, json=body
        )
        await self.send(request)

    async def delete(self, key: str) -> None:
        request = self.client.build_request(
            "POST", self.delete_url, json={"capture_id": key}
        )
        await self.send(request)
