from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.config.constants import HEADER, ITEMS
from tests.fixtures import ITEM, SECONDARY


def test_create_and_replay(client: TestClient) -> None:
    assert client.post(ITEMS, json=ITEM).status_code == 201
    changed = {**ITEM, "text": "changed"}
    replay = client.post(ITEMS, json=changed)
    assert replay.status_code == 200
    assert replay.json()["text"] == ITEM["text"]
    assert len(client.get(ITEMS).json()) == 1


def test_order(client: TestClient) -> None:
    client.post(ITEMS, json=ITEM)
    other = {**ITEM, "id": str(uuid4())}
    client.post(ITEMS, json=other)
    assert client.get("/items?limit=1").json()[0]["id"] == other["id"]
    assert client.get("/items?offset=1").json()[0]["id"] == ITEM["id"]
    assert client.get("/items?limit=101").status_code == 422


def test_delete_and_stale_replay(client: TestClient) -> None:
    client.post(ITEMS, json=ITEM)
    url = f"/items/{ITEM['id']}"
    assert client.delete(url).status_code == 204
    assert client.delete(url).status_code == 404
    assert client.post(ITEMS, json=ITEM).status_code == 409
    assert client.get(ITEMS).json() == []


@pytest.mark.parametrize(
    "field,value",
    [
        ("text", "  "),
        ("text", "x" * 5001),
        ("page_title", "x" * 301),
        ("extra", "x"),
        ("page_url", "javascript:void(0)"),
        ("source", "other"),
        ("captured_at", "2026-10-01T00:00:00"),
    ],
)
def test_invalid(client: TestClient, field: str, value: str) -> None:
    response = client.post(ITEMS, json={**ITEM, field: value})
    assert response.status_code == 422
    assert client.get(ITEMS).json() == []


def test_rotation(client: TestClient) -> None:
    assert client.get(ITEMS).status_code == 200
    assert client.get(ITEMS, headers={HEADER: SECONDARY}).status_code == 200


@pytest.mark.parametrize("key", ["", "wrong-key"])
def test_auth(client: TestClient, key: str) -> None:
    client.headers.pop(HEADER)
    if key:
        client.headers[HEADER] = key
    verify_denial(client)


def verify_denial(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get(ITEMS).status_code == 401
    assert client.delete(f"/items/{ITEM['id']}").status_code == 401
    assert client.post(ITEMS, json=ITEM).status_code == 401
    assert "wrong-key" not in client.get(ITEMS).text
