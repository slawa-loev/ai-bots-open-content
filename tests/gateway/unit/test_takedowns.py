"""Unit tests for takedowns and their confirmations (failure demo F5)."""

from pathlib import Path

import pytest

from dabgw.gateway.application.channels import ChannelAuthenticator
from dabgw.gateway.application.licensing import ClientCredentials
from dabgw.gateway.application.takedowns import TakedownError, TakedownRequest, TakedownService
from dabgw.terms.registry import TermsRegistry

TERMS_DIR = Path(__file__).parents[3] / "fixtures" / "terms"
ITEM = "/files/open-data/open-data-0001.csv"
SURF = ClientCredentials("surf", "surf-secret")


@pytest.fixture
def service(ledger):
    channels = ChannelAuthenticator({"surf": "surf-secret", "other": "other-secret"})
    return TakedownService(TermsRegistry.from_directory(TERMS_DIR), channels, ledger)


def _refusal(call) -> TakedownError:
    with pytest.raises(TakedownError) as info:
        call()
    return info.value


def test_request_lists_the_takedown_and_records_it(service, ledger):
    # Act
    takedown, created = service.request(
        "toy-repo", TakedownRequest("open-data", ITEM, reason="consent withdrawn")
    )

    # Assert
    assert created
    assert (takedown.seq, takedown.provider, takedown.path) == (1, "toy-repo", ITEM)
    assert takedown.reason == "consent withdrawn"
    assert service.feed() == [takedown]
    [entry] = ledger.find("takedown.requested", provider="toy-repo")
    assert entry.data["takedown"] == takedown.id


def test_request_same_item_again_returns_the_first_takedown(service, ledger):
    # Arrange
    first, _ = service.request("toy-repo", TakedownRequest("open-data", ITEM))

    # Act
    again, created = service.request("toy-repo", TakedownRequest("open-data", ITEM, "again"))

    # Assert
    assert (again, created) == (first, False)
    assert len(ledger.find("takedown.requested")) == 1


@pytest.mark.parametrize(
    ("provider", "collection", "status"),
    [("nobody", "open-data", 404), ("toy-repo", "nothing", 404)],
)
def test_request_unknown_provider_or_collection_is_refused(service, provider, collection, status):
    # Act
    refusal = _refusal(lambda: service.request(provider, TakedownRequest(collection, ITEM)))

    # Assert
    assert refusal.status == status


@pytest.mark.parametrize(
    "path",
    [
        "/files/green-oa/green-oa-0001.pdf",
        "/files/open-data/",
        "/files/open-data/../green-oa/green-oa-0001.pdf",
    ],
)
def test_request_path_outside_the_collection_is_refused(service, path):
    # Act
    refusal = _refusal(lambda: service.request("toy-repo", TakedownRequest("open-data", path)))

    # Assert
    assert refusal.status == 400


def test_confirm_records_the_channel_and_the_delay(service, ledger):
    # Arrange
    takedown, _ = service.request("toy-repo", TakedownRequest("open-data", ITEM))

    # Act
    confirmation, created = service.confirm(takedown.id, SURF)

    # Assert
    assert created
    assert confirmation.channel == "surf"
    assert confirmation.seconds >= 0
    assert service.feed()[0].confirmations == [confirmation]
    [entry] = ledger.find("takedown.confirmed", provider="toy-repo", channel="surf")
    assert entry.data["takedown"] == takedown.id


def test_confirm_twice_by_one_channel_is_recorded_once(service, ledger):
    # Arrange
    takedown, _ = service.request("toy-repo", TakedownRequest("open-data", ITEM))
    first, _ = service.confirm(takedown.id, SURF)

    # Act
    again, created = service.confirm(takedown.id, SURF)
    service.confirm(takedown.id, ClientCredentials("other", "other-secret"))

    # Assert
    assert (again, created) == (first, False)
    assert [c.channel for c in service.feed()[0].confirmations] == ["surf", "other"]


@pytest.mark.parametrize(
    "credentials", [None, ClientCredentials("surf", "wrong"), ClientCredentials("bot", "x")]
)
def test_confirm_without_channel_credentials_is_refused(service, credentials):
    # Arrange
    takedown, _ = service.request("toy-repo", TakedownRequest("open-data", ITEM))

    # Act
    refusal = _refusal(lambda: service.confirm(takedown.id, credentials))

    # Assert
    assert refusal.status == 401


def test_confirm_unknown_takedown_is_refused(service):
    # Act
    refusal = _refusal(lambda: service.confirm("td-nothing", SURF))

    # Assert
    assert refusal.status == 404


def test_feed_since_lists_only_newer_takedowns(service):
    # Arrange
    service.request("toy-repo", TakedownRequest("open-data", ITEM))
    second, _ = service.request(
        "toy-repo", TakedownRequest("open-data", "/files/open-data/open-data-0002.csv")
    )

    # Act / Assert
    assert service.feed(1) == [second]
    assert service.feed(2) == []
