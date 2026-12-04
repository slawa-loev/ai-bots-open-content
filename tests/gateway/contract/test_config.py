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
