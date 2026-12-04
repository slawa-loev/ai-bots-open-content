"""Unit tests for the revocation list and its poller."""

import threading
from datetime import UTC, datetime

import httpx
import pytest

from dabgw.spec.revocations import RevocationList, Revocations, RevokedBot

URL = "http://gateway:8000/revocations"


class FakeGateway:
    """The gateway's ``GET /revocations`` at the HTTP boundary."""

    def __init__(self, *revoked: str) -> None:
        self.revoked = list(revoked)
        self.status = 200
        self.body: bytes | None = None
        self.calls = 0
        self.called = threading.Event()

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.calls += 1
        self.called.set()
        if self.status != 200 or self.body is not None:
            return httpx.Response(self.status, content=self.body or b"")
        bots = [RevokedBot(client_id=c, at=datetime(2026, 1, 1, tzinfo=UTC)) for c in self.revoked]
        return httpx.Response(200, content=RevocationList(revoked=bots).model_dump_json())

    def client(self) -> httpx.Client:
        return httpx.Client(transport=httpx.MockTransport(self.handle))


def test_refresh_takes_the_gateways_list():
    # Arrange
    gateway = FakeGateway("bot-1")
    revocations = Revocations(URL, client=gateway.client())

    # Act
    ok = revocations.refresh()

    # Assert
    assert ok
    assert "bot-1" in revocations
    assert "bot-2" not in revocations


@pytest.mark.parametrize(("status", "body"), [(500, None), (200, b"[]")])
def test_refresh_failure_keeps_the_last_list(status, body):
    # Arrange: a gateway error, or a body that is not a revocation list
    gateway = FakeGateway("bot-1")
    revocations = Revocations(URL, client=gateway.client())
    revocations.refresh()
    gateway.status, gateway.body = status, body

    # Act
    ok = revocations.refresh()

    # Assert
    assert not ok
    assert "bot-1" in revocations


def test_without_url_nothing_is_revoked_or_fetched():
    # Arrange
    revocations = Revocations()

    # Act
    with revocations.polling():
        ok = revocations.refresh()

    # Assert
    assert not ok
    assert "bot-1" not in revocations


def test_from_environment_reads_settings_and_fetches_once(monkeypatch):
    # Arrange
    gateway = FakeGateway("bot-1")
    monkeypatch.setenv("DABGW_REVOCATIONS_URL", URL)
    monkeypatch.setenv("DABGW_REVOCATIONS_INTERVAL_SECONDS", "2.5")

    # Act
    revocations = Revocations.from_environment(client=gateway.client())

    # Assert
    assert (revocations.url, revocations.interval, gateway.calls) == (URL, 2.5, 1)
    assert "bot-1" in revocations


def test_from_environment_without_url_never_polls(monkeypatch):
    # Arrange
    monkeypatch.delenv("DABGW_REVOCATIONS_URL", raising=False)

    # Act
    revocations = Revocations.from_environment()

    # Assert
    assert (revocations.url, revocations.interval) == (None, 30.0)


def test_polling_picks_up_a_revocation_and_stops_with_the_block():
    # Arrange: nothing revoked at first
    gateway = FakeGateway()
    revocations = Revocations(URL, client=gateway.client(), interval=0.01)

    # Act: the bot is revoked while the poller runs
    with revocations.polling():
        gateway.revoked.append("bot-1")
        gateway.called.clear()
        assert gateway.called.wait(5)
        gateway.called.clear()
        assert gateway.called.wait(5)
    calls_after_stop = gateway.calls

    # Assert
    assert "bot-1" in revocations
    assert gateway.calls == calls_after_stop
