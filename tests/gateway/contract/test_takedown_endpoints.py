"""Contract tests for takedowns: request, feed and confirmations (failure demo F5)."""

import base64

import pytest

from dabgw.spec.takedowns import Takedown, TakedownConfirmation, TakedownFeed

ITEM = "/files/open-data/open-data-0001.csv"


def _take_down(client, token, path=ITEM, provider="toy-repo"):
    return client.post(
        f"/admin/providers/{provider}/takedowns",
        json={"collection": "open-data", "path": path, "reason": "consent withdrawn"},
        headers={"X-Admin-Token": token},
    )


def _confirm(client, takedown_id, secret):
    auth = "Basic " + base64.b64encode(f"surf:{secret}".encode()).decode()
    return client.post(f"/takedowns/{takedown_id}/confirmations", headers={"Authorization": auth})


def test_takedown_is_in_the_feed_and_the_ledger(client, admin_token):
    # Act
    response = _take_down(client, admin_token)

    # Assert
    assert response.status_code == 201
    takedown = Takedown.model_validate(response.json())
    feed = TakedownFeed.model_validate(client.get("/takedowns").json())
    assert (feed.last_seq, feed.takedowns) == (1, [takedown])
    assert client.get("/ledger").json()["entries"][-1]["kind"] == "takedown.requested"


def test_takedown_same_item_again_returns_200(client, admin_token):
    # Arrange
    first = _take_down(client, admin_token).json()

    # Act
    response = _take_down(client, admin_token)

    # Assert
    assert (response.status_code, response.json()) == (200, first)


def test_feed_since_last_seq_is_empty_and_keeps_last_seq(client, admin_token):
    # Arrange
    _take_down(client, admin_token)

    # Act
    feed = TakedownFeed.model_validate(client.get("/takedowns?since=1").json())

    # Assert
    assert (feed.last_seq, feed.takedowns) == (1, [])


def test_confirmation_is_listed_with_the_takedown(client, admin_token, channel_secret):
    # Arrange
    takedown_id = _take_down(client, admin_token).json()["id"]

    # Act
    response = _confirm(client, takedown_id, channel_secret)
    again = _confirm(client, takedown_id, channel_secret)

    # Assert
    assert (response.status_code, again.status_code) == (201, 200)
    confirmation = TakedownConfirmation.model_validate(response.json())
    [listed] = TakedownFeed.model_validate(client.get("/takedowns").json()).takedowns
    assert listed.confirmations == [confirmation]


def test_confirmation_with_wrong_secret_returns_401(client, admin_token):
    # Arrange
    takedown_id = _take_down(client, admin_token).json()["id"]

    # Act
    response = _confirm(client, takedown_id, "wrong")

    # Assert
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == 'Basic realm="takedowns"'


def test_confirmation_of_unknown_takedown_returns_404(client, channel_secret):
    # Act / Assert
    assert _confirm(client, "td-nothing", channel_secret).status_code == 404


@pytest.mark.parametrize(
    ("provider", "path", "status"),
    [("nobody", ITEM, 404), ("toy-repo", "/files/green-oa/green-oa-0001.pdf", 400)],
)
def test_takedown_refused_for_bad_provider_or_path(client, admin_token, provider, path, status):
    # Act / Assert
    assert _take_down(client, admin_token, path, provider).status_code == status


def test_takedown_with_wrong_admin_token_returns_403(client):
    # Act / Assert
    assert _take_down(client, "wrong").status_code == 403
