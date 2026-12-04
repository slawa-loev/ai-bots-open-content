"""Shared setup for gateway contract tests: the app with fixture terms and a test key."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from dabgw.crypto.keys import generate_key, public_jwk, write_keypair
from dabgw.gateway.api import create_app
from support import FakeJwksFetcher

FIXTURES = Path(__file__).parents[3] / "fixtures"
FIXTURE_TERMS = FIXTURES / "terms"
ADMIN_TOKEN = "test-admin-token"
CHANNEL_SECRET = "test-channel-secret"


@pytest.fixture
def issuer_key(tmp_path, monkeypatch):
    key = write_keypair(tmp_path / "issuer", kid="issuer-1")
    monkeypatch.setenv("DABGW_TERMS_DIR", str(FIXTURE_TERMS))
    monkeypatch.setenv("DABGW_ISSUER", "http://gateway:8000")
    monkeypatch.setenv("DABGW_SIGNING_KEY_FILE", str(tmp_path / "issuer.key.pem"))
    monkeypatch.setenv("DABGW_ADMIN_TOKEN", ADMIN_TOKEN)
    monkeypatch.setenv("DABGW_CHANNELS_FILE", str(FIXTURES / "channels.yaml"))
    monkeypatch.setenv("DABGW_CHANNEL_SECRET_SURF", CHANNEL_SECRET)
    return key


@pytest.fixture
def admin_token():
    return ADMIN_TOKEN


@pytest.fixture
def channel_secret():
    return CHANNEL_SECRET


@pytest.fixture
def fetcher():
    return FakeJwksFetcher()


@pytest.fixture
def client(issuer_key, fetcher):
    return TestClient(create_app(jwks_fetcher=fetcher))


@pytest.fixture
def client_without_channels(issuer_key, fetcher, monkeypatch):
    monkeypatch.delenv("DABGW_CHANNELS_FILE")
    return TestClient(create_app(jwks_fetcher=fetcher))


@pytest.fixture
def bot_key():
    return generate_key()


@pytest.fixture
def registered(client, fetcher, bot_key):
    """A checked-in bot: its key, client ID and secret."""
    url = "http://crawler.example.org/jwks.json"
    fetcher.key_sets[url] = {"keys": [public_jwk(bot_key, kid="k1")]}
    body = {
        "name": "Example crawler",
        "operator_domain": "crawler.example.org",
        "contact": "mailto:bots@crawler.example.org",
        "jwks_url": url,
    }
    return client.post("/register", json=body).json()
