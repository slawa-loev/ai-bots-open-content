"""Contract tests for usage reports: ``POST /reports`` from channels, ``GET /reports``."""

from pathlib import Path

import jwt
import pytest

from dabgw.crypto.dpop import create_proof
from dabgw.spec.rsl import license_xml
from dabgw.terms.registry import load_terms
from support import basic_auth

TERMS_FILE = Path(__file__).parents[3] / "fixtures" / "terms" / "toy-repo.yaml"
OPEN_DATA = load_terms(TERMS_FILE).collection("open-data")


@pytest.fixture
def issued(client, registered, bot_key):
    """The claims of a token the gateway issued to the registered bot."""
    url = "http://testserver/olp/toy-repo/token"
    form = {
        "grant_type": "client_credentials",
        "license": license_xml(OPEN_DATA.licences[0]),
        "resource": OPEN_DATA.url,
    }
    headers = {
        "Authorization": basic_auth(registered["client_id"], registered["client_secret"]),
        "DPoP": create_proof(bot_key, "POST", url),
    }
    token = client.post("/olp/toy-repo/token", data=form, headers=headers).json()["access_token"]
    return jwt.decode(token, options={"verify_signature": False})


@pytest.fixture
def report(issued):
    receipt = {
        "id": "r1",
        "channel": "surf",
        "provider": "toy-repo",
        "collection": "open-data",
        "client_id": issued["client_id"],
        "token_jti": issued["jti"],
        "files_served": 3,
        "bytes_served": 3072,
        "period_start": "2026-01-01T12:00:00Z",
        "period_end": "2026-01-01T12:01:00Z",
    }
    return {"receipts": [receipt]}


def test_post_reports_from_channel_is_accepted_and_totalled(client, channel_secret, report):
    # Act
    response = client.post(
        "/reports", json=report, headers={"Authorization": basic_auth("surf", channel_secret)}
    )

    # Assert
    assert response.status_code == 202
    assert response.json() == {"accepted": 1, "duplicates": 0}
    [total] = client.get("/reports").json()["totals"]
    assert (total["files_served"], total["bytes_served"]) == (3, 3072)


def test_post_reports_without_token_is_listed_under_without_token_not_totals(
    client, channel_secret, report
):
    # Arrange
    report["receipts"][0].update(
        {"client_id": None, "token_jti": None, "declared_agent": "GPTBot", "id": "r9"}
    )

    # Act
    response = client.post(
        "/reports", json=report, headers={"Authorization": basic_auth("surf", channel_secret)}
    )

    # Assert
    assert response.status_code == 202
    body = client.get("/reports").json()
    assert body["totals"] == []
    [line] = body["without_token"]
    assert (line["declared_agent"], line["files_served"]) == ("GPTBot", 3)


def test_post_reports_with_wrong_secret_is_401_with_basic_challenge(client, report):
    # Act
    response = client.post(
        "/reports", json=report, headers={"Authorization": basic_auth("surf", "x")}
    )

    # Assert
    assert response.status_code == 401
    assert response.json()["error"] == "invalid_client"
    assert response.headers["www-authenticate"] == 'Basic realm="reports"'


def test_post_reports_with_receipt_for_unknown_token_is_400(client, channel_secret, report):
    # Arrange
    report["receipts"][0]["token_jti"] = "not-issued"

    # Act
    response = client.post(
        "/reports", json=report, headers={"Authorization": basic_auth("surf", channel_secret)}
    )

    # Assert
    assert response.status_code == 400
    assert "unknown token" in response.json()["error_description"]
    assert client.get("/reports").json() == {"totals": [], "without_token": []}


def test_post_reports_without_channel_secret_setting_is_401(
    client_without_channels, channel_secret, report
):
    # Arrange: report names a token this gateway never issued, but auth fails first
    headers = {"Authorization": basic_auth("surf", channel_secret)}

    # Act
    response = client_without_channels.post("/reports", json=report, headers=headers)

    # Assert
    assert response.status_code == 401
