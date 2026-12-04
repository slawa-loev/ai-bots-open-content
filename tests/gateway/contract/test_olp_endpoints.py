"""Contract tests for the OLP endpoints: form fields, Basic auth, statuses, headers."""

import base64
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from dabgw.crypto.dpop import create_proof
from dabgw.spec.rsl import license_xml
from dabgw.terms.registry import load_terms
from support import basic_auth

TOKEN_URL = "http://testserver/olp/toy-repo/token"
TERMS_FILE = Path(__file__).parents[3] / "fixtures" / "terms" / "toy-repo.yaml"
OPEN_DATA = load_terms(TERMS_FILE).collection("open-data")


@pytest.fixture
def auth(registered):
    return basic_auth(registered["client_id"], registered["client_secret"])


@pytest.fixture
def form():
    return {
        "grant_type": "client_credentials",
        "license": license_xml(OPEN_DATA.licences[0]),
        "resource": OPEN_DATA.url,
    }


def _token(client: TestClient, auth: str, form: dict, bot_key) -> object:
    headers = {"Authorization": auth, "DPoP": create_proof(bot_key, "POST", TOKEN_URL)}
    return client.post("/olp/toy-repo/token", data=form, headers=headers)


def test_token_valid_request_returns_license_token_not_cached(client, auth, form, bot_key):
    # Act
    response = _token(client, auth, form, bot_key)

    # Assert
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "License"
    assert body["expires_in"] == 4 * 60 * 60
    assert body["access_token"]
    assert response.headers["Cache-Control"] == "no-store"


@pytest.mark.parametrize(
    "header",
    [None, "Bearer abc", "Basic !!!", "Basic " + base64.b64encode(b"no-colon").decode()],
)
def test_token_bad_basic_auth_returns_401_with_basic_challenge(client, form, bot_key, header):
    # Arrange
    headers = {"DPoP": create_proof(bot_key, "POST", TOKEN_URL)}
    if header is not None:
        headers["Authorization"] = header

    # Act
    response = client.post("/olp/toy-repo/token", data=form, headers=headers)

    # Assert
    assert response.status_code == 401
    assert response.json()["error"] == "invalid_client"
    assert response.headers["WWW-Authenticate"].startswith("Basic")


def test_token_client_id_is_form_url_decoded(client, registered, form, bot_key):
    # Arrange: OLP says the client_id is form-URL-encoded before Base64
    encoded = registered["client_id"].replace("-", "%2D")
    auth = basic_auth(encoded, registered["client_secret"])

    # Act / Assert
    assert _token(client, auth, form, bot_key).status_code == 200


def test_token_bad_licence_returns_400_json_error(client, auth, form, bot_key):
    # Arrange
    form["license"] = "<license"

    # Act
    response = _token(client, auth, form, bot_key)

    # Assert
    assert response.status_code == 400
    assert response.json()["error"] == "invalid_license"
    assert response.json()["error_description"]
    assert response.headers["Cache-Control"] == "no-store"


def test_token_unknown_provider_returns_404(client, auth, form, bot_key):
    # Arrange
    headers = {"Authorization": auth, "DPoP": create_proof(bot_key, "POST", TOKEN_URL)}

    # Act
    response = client.post("/olp/nope/token", data=form, headers=headers)

    # Assert
    assert response.status_code == 404


def test_introspect_issued_token_returns_active_and_permitted(client, auth, form, bot_key):
    # Arrange
    token = _token(client, auth, form, bot_key).json()["access_token"]

    # Act
    response = client.post(
        "/olp/toy-repo/introspect",
        data={"token": token, "resource": "http://origin:8080/files/open-data/a.csv"},
        headers={"Authorization": auth},
    )

    # Assert
    assert response.status_code == 200
    body = response.json()
    assert body["active"] is True
    assert body["permitted"] is True
    assert body["token_type"] == "License"
    assert body["license"] == form["license"]
    assert "reason" not in body


def test_introspect_garbage_token_returns_inactive_with_reason(client, auth):
    # Act
    response = client.post(
        "/olp/toy-repo/introspect",
        data={"token": "garbage", "resource": "/files/open-data/a.csv"},
        headers={"Authorization": auth},
    )

    # Assert
    body = response.json()
    assert body["active"] is False
    assert body["reason"]
    assert "license" not in body


def test_key_returns_400_invalid_request(client, auth):
    # Act
    response = client.post(
        "/olp/toy-repo/key",
        json={"token": "t", "resource": "/files/open-data/a.csv"},
        headers={"Authorization": auth},
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["error"] == "invalid_request"


def test_introspect_without_credentials_returns_401(client):
    # Act
    response = client.post(
        "/olp/toy-repo/introspect", data={"token": "t", "resource": "/files/open-data/a"}
    )

    # Assert
    assert response.status_code == 401
    assert response.json()["error"] == "invalid_client"
