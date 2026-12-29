from fastapi.testclient import TestClient

from app.config.constants import HEADER, ITEMS, ORIGIN
from app.config.settings import Settings
from app.main import create_app
from tests.stub import Stub

HEADERS = {"Origin": ORIGIN}
ALLOW = "access-control-allow-origin"
PREFLIGHT = {
    "Access-Control-Request-Method": "POST",
    "Access-Control-Request-Headers": HEADER,
}


def test_cors(client: TestClient) -> None:
    allowed = {**PREFLIGHT, "Origin": ORIGIN}
    denied = {**PREFLIGHT, "Origin": "https://evil.example"}
    headers = client.options(ITEMS, headers=allowed).headers
    assert headers[ALLOW] == ORIGIN
    assert HEADER in headers["access-control-allow-headers"]
    assert ALLOW not in client.options(ITEMS, headers=denied).headers


def crash() -> None:
    raise RuntimeError("test")


def test_error_headers(config: Settings) -> None:
    app = create_app(config, Stub([]))
    app.get("/crash")(crash)
    with TestClient(app, raise_server_exceptions=False) as session:
        assert session.get(ITEMS, headers=HEADERS).headers[ALLOW] == ORIGIN
        result = session.get("/crash", headers=HEADERS)
        assert result.status_code == 500
        assert ALLOW not in result.headers
