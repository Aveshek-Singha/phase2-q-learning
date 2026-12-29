import httpx
import pytest
from fastapi.testclient import TestClient

from app.config.constants import HEADER, ITEMS
from app.config.settings import Settings
from app.domain.enums import Status
from app.domain.errors import MirrorRetryableError
from app.mirror.supabase_client import SupabaseClient
from app.repositories.mirror_jobs import record
from app.retry.outcome import Outcome
from app.retry.requeue import main, requeue
from app.retry.worker import Worker
from tests.fixtures import ITEM, PRIMARY
from tests.test_queue import delete_item, get_pending


def test_auth_before_body(client: TestClient) -> None:
    request = {"Content-Type": "application/json"}
    client.headers.pop(HEADER)
    assert client.post(ITEMS, content=b"{", headers=request).status_code == 401
    valid = {**request, HEADER: PRIMARY}
    assert client.post(ITEMS, content=b"{", headers=valid).status_code == 422


def test_duplicate_key(client: TestClient) -> None:
    headers = [(HEADER, PRIMARY), (HEADER, PRIMARY)]
    assert client.get(ITEMS, headers=headers).status_code == 401


def corrupt_response(request: httpx.Request) -> httpx.Response:
    raise httpx.DecodingError("Corrupt response")


@pytest.mark.anyio
async def test_decoding(config: Settings) -> None:
    transport = httpx.MockTransport(corrupt_response)
    async with httpx.AsyncClient(transport=transport) as client:
        with pytest.raises(MirrorRetryableError, match="DecodingError"):
            await SupabaseClient(config, client).delete(ITEM["id"])


async def mark_dead(worker: Worker) -> int:
    job = await get_pending(worker)
    result = Outcome(status=Status.DEAD, attempts=3)
    async with worker.sessions.begin() as db:
        assert await record(db, job, result)
    return job.id


@pytest.mark.anyio
async def test_manual_retry(worker: Worker) -> None:
    job_id = await mark_dead(worker)
    async with worker.sessions.begin() as db:
        assert await requeue(db, job_id)
        assert await requeue(db, job_id) is False
    assert await worker.step()
    assert await worker.step() is False


@pytest.mark.anyio
async def test_deleted_snapshot(worker: Worker) -> None:
    job_id = await mark_dead(worker)
    await delete_item(worker)
    async with worker.sessions.begin() as db:
        assert await requeue(db, job_id) is False


def set_environment(config: Settings, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_PATH", str(config.database_path))
    monkeypatch.setenv("API_KEYS", PRIMARY)
    monkeypatch.setenv("SUPABASE_URL", config.supabase_url)
    monkeypatch.setenv("SUPABASE_SECRET_KEY", PRIMARY)


def test_requeue_cli(
    config: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    set_environment(config, monkeypatch)
    monkeypatch.setattr("sys.argv", ["requeue", "1"])
    with pytest.raises(SystemExit, match="2"):
        main()
