"""Contract tests for the verifier's HTTP interface, as nginx's auth_request uses it."""

import json

import httpx
import pytest
from fastapi.testclient import TestClient

from dabgw.crypto.dpop import create_proof
from dabgw.crypto.keys import generate_key, public_jwk
from dabgw.spec.revocations import REVOKED, RevocationList, Revocations, RevokedBot
from dabgw.spec.tokens import NETWORK_AUDIENCE, issue_license_token
from dabgw.verifier.api import create_app
from support import ISSUER, PROVIDER, bot_confirmation, license_claims

URL = "http://origin:8081/files/open-data/open-data-0001.csv"
REVOCATIONS_URL = "http://gateway:8000/revocations"


@pytest.fixture
def issuer_key():
    return generate_key()


@pytest.fixture
def client(issuer_key, tmp_path, monkeypatch):
    jwks_file = tmp_path / "issuer.jwks.json"
    jwks_file.write_text(json.dumps({"keys": [public_jwk(issuer_key, kid="issuer-1")]}))
    monkeypatch.setenv("DABGW_ISSUER", ISSUER)
    monkeypatch.setenv("DABGW_AUDIENCE", NETWORK_AUDIENCE)
    monkeypatch.setenv("DABGW_PROVIDER", PROVIDER)
    monkeypatch.setenv("DABGW_ISSUER_JWKS_FILE", str(jwks_file))
    return TestClient(create_app())


def _token(issuer_key, bot_key, collections=("toy-repo/open-data",)):
    claims = license_claims(collections=list(collections), cnf=bot_confirmation(bot_key))
    return issue_license_token(claims, issuer_key, kid="issuer-1")


def _get(client, **headers):
    base = {"X-Original-URL": URL, "X-Original-Method": "GET"}
    return client.get("/verify", headers={**base, **headers})


def test_verify_without_token_returns_200_default_lane(client):
    # Act
    response = _get(client)

    # Assert
    assert response.status_code == 200
    assert response.headers["X-Lane"] == "default"
    assert "X-Bot-Id" not in response.headers


def test_verify_valid_token_returns_200_token_lane_with_bot_headers(client, issuer_key):
    # Arrange
    bot_key = generate_key()
    token = _token(issuer_key, bot_key)
    proof = create_proof(bot_key, "GET", URL, access_token=token)

    # Act
    response = _get(client, Authorization=f"License {token}", DPoP=proof)

    # Assert
    assert response.status_code == 200
    assert response.headers["X-Lane"] == "token"
    assert response.headers["X-Bot-Id"] == "bot-123"


def test_verify_invalid_token_returns_401_with_license_challenge(client):
    # Act
    response = _get(client, Authorization="License garbage")

    # Assert
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"].startswith('License error="invalid_token"')
    assert response.json()["error"] == "invalid_token"


def test_verify_uncovered_collection_returns_403_insufficient_scope(client, issuer_key):
    # Arrange
    bot_key = generate_key()
    token = _token(issuer_key, bot_key, collections=["toy-repo/green-oa"])
    proof = create_proof(bot_key, "GET", URL, access_token=token)

    # Act
    response = _get(client, Authorization=f"License {token}", DPoP=proof)

    # Assert
    assert response.status_code == 403
    assert 'error="insufficient_scope"' in response.headers["WWW-Authenticate"]


def test_verify_without_original_url_returns_400(client):
    # Act
    response = client.get("/verify")

    # Assert
    assert response.status_code == 400


def test_healthz_returns_ok(client):
    # Act / Assert
    assert client.get("/healthz").json() == {"status": "ok"}


def test_verify_token_of_bot_on_the_revocation_list_returns_401(
    client, issuer_key, tmp_path, monkeypatch
):
    # Arrange: F4, the gateway's revocation list names the bot
    body = RevocationList(revoked=[RevokedBot(client_id="bot-123", at="2026-01-01T00:00:00Z")])
    gateway = httpx.MockTransport(
        lambda request: httpx.Response(200, content=body.model_dump_json())
    )
    revocations = Revocations(REVOCATIONS_URL, client=httpx.Client(transport=gateway))
    revocations.refresh()
    bot_key = generate_key()
    token = _token(issuer_key, bot_key)
    proof = create_proof(bot_key, "GET", URL, access_token=token)

    # Act
    with TestClient(create_app(revocations=revocations)) as verifier:
        response = _get(verifier, Authorization=f"License {token}", DPoP=proof)

    # Assert
    assert response.status_code == 401
    assert response.json()["error_description"] == REVOKED


def test_create_app_without_provider_raises(client, monkeypatch):
    # Arrange
    monkeypatch.delenv("DABGW_PROVIDER")

    # Act / Assert
    with pytest.raises(RuntimeError, match="DABGW_PROVIDER"):
        create_app()
