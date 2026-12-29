from dataclasses import dataclass
from time import monotonic, sleep

import pytest
from fastapi.testclient import TestClient

from app.config.constants import ITEMS
from app.config.settings import Settings
from app.domain.errors import MirrorPermanentError, MirrorRetryableError
from app.main import create_app
from app.retry.backoff import next_delay
from app.schemas.item_schemas import MirrorState
from tests.fixtures import AUTH, ITEM
from tests.stub import Stub

DOWN = MirrorRetryableError("ConnectError")
BAD = MirrorPermanentError("HTTP 401")


def read_state(session: TestClient) -> MirrorState:
    return MirrorState.model_validate(session.get(ITEMS).json()[0]["mirror"])


def wait_state(session: TestClient, count: int) -> MirrorState:
    deadline = monotonic() + 4
    while monotonic() < deadline:
        state = read_state(session)
        if state.attempts >= count:
            return state
        sleep(0.01)
    raise AssertionError("Worker missed deadline")


@dataclass(frozen=True)
class DeliveryCase:
    errors: tuple[Exception, ...]
    expected: str
    count: int


@pytest.mark.parametrize(
    "case",
    [
        DeliveryCase((DOWN, DOWN), "succeeded", 3),
        DeliveryCase((BAD,), "dead", 1),
        DeliveryCase((DOWN,) * 3, "dead", 3),
    ],
)
def test_delivery(config: Settings, case: DeliveryCase) -> None:
    app = create_app(config, Stub(list(case.errors)))
    with TestClient(app, headers=AUTH) as session:
        assert session.post(ITEMS, json=ITEM).status_code == 201
        state = wait_state(session, case.count)
        assert state.status == case.expected
        assert state.attempts == case.count
        assert state.next_attempt_at is None


def test_restart(config: Settings) -> None:
    settings = config.model_copy(update={"retry_base_seconds": 0.6})
    verify_pending(settings)
    with TestClient(create_app(settings, Stub([])), headers=AUTH) as after:
        assert wait_state(after, 2).status == "succeeded"


def verify_pending(settings: Settings) -> None:
    app = create_app(settings, Stub([DOWN]))
    with TestClient(app, headers=AUTH) as session:
        assert session.post(ITEMS, json=ITEM).status_code == 201
        state = wait_state(session, 1)
        assert state.status == "pending"
        assert state.last_error == "ConnectError"


@pytest.mark.parametrize(
    "attempt,cap", [(1, 2), (2, 4), (3, 8), (6, 60), (10, 60)]
)
def test_delay(config: Settings, attempt: int, cap: int) -> None:
    settings = config.model_copy(update={"retry_base_seconds": 2})
    assert cap / 2 <= next_delay(attempt, settings) <= cap
