"""Contract tests for error bodies: one shape outside OLP, OLP's own on ``/token``."""

import base64

import pytest
from fastapi.testclient import TestClient

from dabgw.gateway.api import create_app

TERMS_URL = "/admin/providers/toy-repo/terms"


def _basic(client_id, secret):
    return {"Authorization": "Basic " + base64.b64encode(f"{client_id}:{secret}".encode()).decode()}


def _error(response):
    body = response.json()
    return response.status_code, body["error"], set(body)


@pytest.mark.parametrize(
    ("call", "status", "code"),
    [
        (lambda c, t: c.get("/nowhere"), 404, "not_found"),
        (lambda c, t: c.get("/rsl/nobody.xml"), 404, "invalid_request"),
        (lambda c, t: c.get("/statements/nobody"), 404, "invalid_request"),
        (lambda c, t: c.get("/ledger", params={"since": -1}), 422, "invalid_request"),
        (lambda c, t: c.post("/register", json={"name": "x"}), 422, "invalid_request"),
        (lambda c, t: c.put(TERMS_URL, content="x"), 403, "forbidden"),
        (
            lambda c, t: c.put(TERMS_URL, content="[", headers={"X-Admin-Token": t}),
            400,
            "invalid_request",
        ),
        (
            lambda c, t: c.put(
                "/admin/bots/nobody/revocation", json={}, headers={"X-Admin-Token": t}
            ),
            404,
            "invalid_request",
        ),
        (
            lambda c, t: c.post(
                "/admin/providers/nobody/takedowns",
                json={"collection": "open-data", "path": "/x"},
                headers={"X-Admin-Token": t},
            ),
            404,
            "invalid_request",
        ),
        (lambda c, t: c.post("/takedowns/td-1/confirmations"), 401, "invalid_client"),
        (lambda c, t: c.post("/reports", json={"receipts": []}), 401, "invalid_client"),
        (
            lambda c, t: c.post(
                "/giveback/toy-repo/commitments", json={"collection": "a", "offer": "b"}
            ),
            401,
            "invalid_client",
        ),
    ],
)
def test_error_outside_olp_has_error_and_description_only(client, admin_token, call, status, code):
    # Act
    response = call(client, admin_token)

    # Assert
    assert _error(response) == (status, code, {"error", "error_description"})


def test_admin_endpoint_without_admin_configured_returns_404(issuer_key, fetcher, monkeypatch):
    # Arrange
    monkeypatch.delenv("DABGW_ADMIN_TOKEN")
    client = TestClient(create_app(jwks_fetcher=fetcher))

    # Act
    response = client.put(TERMS_URL, content="x", headers={"X-Admin-Token": "anything"})

    # Assert
    assert _error(response) == (404, "not_found", {"error", "error_description"})


def test_token_with_bad_credentials_returns_olp_body_and_headers(client):
    # Act
    response = client.post("/olp/toy-repo/token", headers=_basic("bot", "wrong"))

    # Assert
    assert response.status_code == 401
    assert response.json() == {
        "error": "invalid_client",
        "error_description": "client authentication failed",
    }
    assert response.headers["WWW-Authenticate"] == 'Basic realm="olp"'
    assert response.headers["Cache-Control"] == "no-store"
