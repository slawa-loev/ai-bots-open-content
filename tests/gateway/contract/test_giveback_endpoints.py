"""Contract tests for give-back commitments and their fulfilment."""

import pytest

from support import basic_auth

COMMITMENTS = "/giveback/toy-repo/commitments"
OFFER = {"collection": "open-data", "offer": "curation-fund"}


@pytest.fixture
def bot_auth(registered):
    return {"Authorization": basic_auth(registered["client_id"], registered["client_secret"])}


def test_post_commitment_returns_201_and_records_it(client, bot_auth):
    # Act
    response = client.post(COMMITMENTS, json=OFFER, headers=bot_auth)

    # Assert
    assert response.status_code == 201
    body = response.json()
    assert (body["offer"], body["kind"], body["fulfilled"]) == (
        "curation-fund",
        "contribution",
        False,
    )


def test_post_same_commitment_again_returns_200_with_the_same_id(client, bot_auth):
    # Arrange
    first = client.post(COMMITMENTS, json=OFFER, headers=bot_auth).json()

    # Act
    again = client.post(COMMITMENTS, json=OFFER, headers=bot_auth)

    # Assert
    assert again.status_code == 200
    assert again.json()["id"] == first["id"]


def test_post_commitment_without_credentials_returns_401(client):
    # Act
    response = client.post(COMMITMENTS, json=OFFER)

    # Assert
    assert response.status_code == 401
    assert response.json()["error"] == "invalid_client"
    assert response.headers["WWW-Authenticate"] == 'Basic realm="giveback"'


def test_post_commitment_unknown_offer_returns_400(client, bot_auth):
    # Act
    response = client.post(
        COMMITMENTS, json={"collection": "green-oa", "offer": "curation-fund"}, headers=bot_auth
    )

    # Assert
    assert response.status_code == 400
    assert "no give-back offer" in response.json()["error_description"]


def test_put_fulfilment_marks_commitment_fulfilled_and_lists_it(client, bot_auth, admin_token):
    # Arrange
    commitment = client.post(COMMITMENTS, json=OFFER, headers=bot_auth).json()

    # Act
    response = client.put(
        f"/admin/giveback/{commitment['id']}/fulfilment",
        json={"note": "paid"},
        headers={"X-Admin-Token": admin_token},
    )

    # Assert
    assert response.status_code == 200
    assert response.json()["fulfilled"]
    [listed] = client.get(COMMITMENTS).json()["commitments"]
    assert (listed["id"], listed["fulfilled"]) == (commitment["id"], True)
    kinds = [e["kind"] for e in client.get("/ledger").json()["entries"]]
    assert kinds[-2:] == ["giveback.committed", "giveback.fulfilled"]


def test_put_fulfilment_without_admin_token_returns_403(client):
    # Act
    response = client.put("/admin/giveback/gb-x/fulfilment", json={})

    # Assert
    assert response.status_code == 403
