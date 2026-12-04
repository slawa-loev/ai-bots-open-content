"""Contract tests for gateway settings."""

import pytest

from dabgw.gateway.config import load_config


@pytest.mark.parametrize("name", ["DABGW_TERMS_DIR", "DABGW_ISSUER", "DABGW_SIGNING_KEY_FILE"])
def test_load_config_missing_variable_raises(monkeypatch, name):
    # Arrange
    monkeypatch.setenv("DABGW_TERMS_DIR", "x")
    monkeypatch.setenv("DABGW_ISSUER", "http://gateway:8000")
    monkeypatch.setenv("DABGW_SIGNING_KEY_FILE", "y")
    monkeypatch.delenv(name)

    # Act / Assert
    with pytest.raises(RuntimeError, match=name):
        load_config()


def test_load_config_jwks_hosts_default_is_demo_crawler_and_env_overrides(monkeypatch):
    # Arrange
    monkeypatch.setenv("DABGW_TERMS_DIR", "x")
    monkeypatch.setenv("DABGW_ISSUER", "http://gateway:8000")
    monkeypatch.setenv("DABGW_SIGNING_KEY_FILE", "y")
    monkeypatch.delenv("DABGW_JWKS_ALLOWED_HOSTS", raising=False)
    default = load_config().jwks_allowed_hosts
    monkeypatch.setenv("DABGW_JWKS_ALLOWED_HOSTS", "a.example.net, B.example.org")

    # Act / Assert
    assert default == frozenset({"crawler.example.org"})
    assert load_config().jwks_allowed_hosts == frozenset({"a.example.net", "b.example.org"})


def test_load_config_token_lifetime_defaults_to_four_hours(monkeypatch):
    # Arrange
    monkeypatch.setenv("DABGW_TERMS_DIR", "x")
    monkeypatch.setenv("DABGW_ISSUER", "http://gateway:8000")
    monkeypatch.setenv("DABGW_SIGNING_KEY_FILE", "y")
    monkeypatch.delenv("DABGW_TOKEN_LIFETIME_SECONDS", raising=False)

    # Act / Assert
    assert load_config().token_lifetime_seconds == 4 * 60 * 60


def test_load_config_token_lifetime_from_environment(monkeypatch):
    # Arrange
    monkeypatch.setenv("DABGW_TERMS_DIR", "x")
    monkeypatch.setenv("DABGW_ISSUER", "http://gateway:8000")
    monkeypatch.setenv("DABGW_SIGNING_KEY_FILE", "y")
    monkeypatch.setenv("DABGW_TOKEN_LIFETIME_SECONDS", "600")

    # Act / Assert
    assert load_config().token_lifetime_seconds == 600
