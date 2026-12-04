"""Contract tests for check-in, and the gateway JWKS."""

from dabgw.crypto.keys import jwk_thumbprint, public_jwk


def test_register_valid_request_returns_201_with_credentials(registered, bot_key):
    # Assert
    assert registered["client_id"].startswith("bot-")
    assert registered["client_secret"]
    assert registered["key_thumbprints"] == [jwk_thumbprint(public_jwk(bot_key, kid=""))]


def test_register_off_domain_jwks_returns_400_invalid_client_metadata(client):
    # Arrange
    body = {
        "name": "x",
        "operator_domain": "crawler.example.org",
        "contact": "mailto:x@crawler.example.org",
        "jwks_url": "http://elsewhere.net/jwks.json",
    }

    # Act
    response = client.post("/register", json=body)

    # Assert
    assert response.status_code == 400
    assert response.json()["error"] == "invalid_client_metadata"


def test_register_missing_field_returns_422(client):
    # Act / Assert
    assert client.post("/register", json={"name": "x"}).status_code == 422


def test_jwks_publishes_the_signing_key(client, issuer_key):
    # Act
    response = client.get("/.well-known/jwks.json")

    # Assert
    assert response.json() == {"keys": [public_jwk(issuer_key, kid="issuer-1")]}
