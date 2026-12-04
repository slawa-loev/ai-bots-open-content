"""Integration tests: edges and channels load the gateway's JWKS over HTTP."""

import httpx
import pytest

from dabgw.spec.trust import load_trust

JWKS_URL = "http://gateway:8000/.well-known/jwks.json"
JWKS = {"keys": [{"kty": "EC", "crv": "P-256", "x": "a", "y": "b", "kid": "issuer-1"}]}


@pytest.fixture(autouse=True)
def env(monkeypatch):
    monkeypatch.setenv("DABGW_ISSUER", "http://gateway:8000")
    monkeypatch.setenv("DABGW_AUDIENCE", "urn:dabgw:network:surf")
    monkeypatch.setenv("DABGW_ISSUER_JWKS_URL", JWKS_URL)
    monkeypatch.delenv("DABGW_ISSUER_JWKS_FILE", raising=False)


def _client(*responses):
    """A client whose server (a system boundary) gives these answers in turn."""
    answers = iter(responses)

    def handler(request):
        answer = next(answers)
        if isinstance(answer, Exception):
            raise answer
        return answer

    return httpx.Client(transport=httpx.MockTransport(handler))


def test_load_trust_jwks_url_fetches_key_set():
    # Act
    config = load_trust(client=_client(httpx.Response(200, json=JWKS)), sleep=lambda _: None)

    # Assert
    assert config.jwks == JWKS


def test_load_trust_jwks_url_retries_while_gateway_starts():
    # Arrange
    client = _client(
        httpx.ConnectError("refused"), httpx.Response(503), httpx.Response(200, json=JWKS)
    )

    # Act
    config = load_trust(client=client, sleep=lambda _: None)

    # Assert
    assert config.jwks == JWKS


def test_load_trust_jwks_url_gives_up_after_attempts():
    # Arrange
    client = _client(*[httpx.Response(503)] * 5)

    # Act / Assert
    with pytest.raises(RuntimeError, match="cannot load"):
        load_trust(client=client, sleep=lambda _: None)


def test_load_trust_jwks_url_not_a_key_set_raises():
    # Arrange
    client = _client(httpx.Response(200, json={"nope": 1}))

    # Act / Assert
    with pytest.raises(RuntimeError, match="not a JWKS"):
        load_trust(client=client, sleep=lambda _: None)


def test_load_trust_without_url_or_file_names_both(monkeypatch):
    # Arrange
    monkeypatch.delenv("DABGW_ISSUER_JWKS_URL")

    # Act / Assert
    with pytest.raises(RuntimeError, match="DABGW_ISSUER_JWKS_URL or DABGW_ISSUER_JWKS_FILE"):
        load_trust()


def test_load_trust_missing_variable_raises(monkeypatch):
    # Arrange
    monkeypatch.delenv("DABGW_ISSUER", raising=False)

    # Act / Assert
    with pytest.raises(RuntimeError, match="DABGW_ISSUER"):
        load_trust()
