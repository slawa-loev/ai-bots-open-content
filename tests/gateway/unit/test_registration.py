"""Unit tests for bot check-in, client authentication and key lookup."""

import pytest

from dabgw.crypto.keys import generate_key, jwk_thumbprint, public_jwk
from dabgw.gateway.application.registration import (
    RegistrationError,
    RegistrationRequest,
    RegistrationService,
)
from support import JWKS_URL, FakeJwksFetcher


@pytest.fixture
def bot_key():
    return generate_key()


@pytest.fixture
def fetcher(bot_key):
    return FakeJwksFetcher([public_jwk(bot_key, kid="k1")])


@pytest.fixture
def service(fetcher, ledger):
    return RegistrationService(fetcher, ledger=ledger)


def _request(**overrides) -> RegistrationRequest:
    fields = {
        "name": "Example crawler",
        "operator_domain": "crawler.example.org",
        "contact": "mailto:bots@crawler.example.org",
        "jwks_url": JWKS_URL,
    }
    fields.update(overrides)
    return RegistrationRequest(**fields)


def test_register_valid_request_returns_credentials(service, bot_key):
    # Act
    registration = service.register(_request())

    # Assert
    assert registration.client_id.startswith("bot-")
    assert len(registration.client_secret) >= 40
    assert registration.key_thumbprints == [jwk_thumbprint(public_jwk(bot_key, kid=""))]


def test_register_jwks_url_off_domain_raises(service):
    # Act / Assert
    with pytest.raises(RegistrationError, match="domain"):
        service.register(_request(operator_domain="other.org"))


@pytest.mark.parametrize("host", ["169.254.169.254", "127.0.0.1", "localhost", "gateway", "origin"])
def test_register_internal_host_never_fetched_raises(service, fetcher, host):
    # Arrange: the operator domain matches the URL, so only the allowlist can refuse
    request = _request(operator_domain=host, jwks_url=f"http://{host}/latest/meta-data/")

    # Act / Assert
    with pytest.raises(RegistrationError, match="not allowed"):
        service.register(request)
    assert fetcher.calls == 0


def test_register_host_on_configured_allowlist_succeeds(fetcher, ledger):
    # Arrange
    service = RegistrationService(
        fetcher, ledger=ledger, allowed_jwks_hosts=frozenset({"bots.example.net"})
    )
    request = _request(
        operator_domain="bots.example.net", jwks_url="https://bots.example.net/jwks.json"
    )

    # Act / Assert
    assert service.register(request).client_id.startswith("bot-")


def test_register_unreachable_jwks_raises(service, fetcher):
    # Arrange
    fetcher.keys = None

    # Act / Assert
    with pytest.raises(RegistrationError, match="cannot fetch"):
        service.register(_request())


def test_register_jwks_without_usable_key_raises(service, fetcher):
    # Arrange
    fetcher.keys = [{"kty": "RSA", "n": "x", "e": "AQAB"}, {"kty": "EC", "crv": "P-384"}]

    # Act / Assert
    with pytest.raises(RegistrationError, match="P-256"):
        service.register(_request())


@pytest.mark.parametrize("field", ["name", "contact"])
def test_register_blank_field_raises(service, field):
    # Act / Assert
    with pytest.raises(RegistrationError, match=field):
        service.register(_request(**{field: " "}))


def test_authenticate_right_secret_returns_bot(service):
    # Arrange
    registration = service.register(_request())

    # Act
    bot = service.authenticate(registration.client_id, registration.client_secret)

    # Assert
    assert bot is not None
    assert bot.name == "Example crawler"


@pytest.mark.parametrize(("client_id", "secret"), [("bot-unknown", "x"), (None, "wrong")])
def test_authenticate_unknown_bot_or_wrong_secret_returns_none(service, client_id, secret):
    # Arrange
    registration = service.register(_request())

    # Act / Assert
    assert service.authenticate(client_id or registration.client_id, secret) is None


def test_has_key_known_thumbprint_needs_no_fetch(service, fetcher, bot_key):
    # Arrange
    registration = service.register(_request())
    calls = fetcher.calls

    # Act / Assert
    assert service.has_key(registration.client_id, jwk_thumbprint(public_jwk(bot_key, kid="")))
    assert fetcher.calls == calls


def test_has_key_rotated_key_is_found_after_one_refetch(service, fetcher):
    # Arrange: the operator publishes a new key after check-in
    registration = service.register(_request())
    new_key = generate_key()
    fetcher.keys = [public_jwk(new_key, kid="k2")]

    # Act / Assert
    assert service.has_key(registration.client_id, jwk_thumbprint(public_jwk(new_key, kid="")))
    assert fetcher.calls == 2


def test_has_key_unknown_key_returns_false(service, fetcher):
    # Arrange
    registration = service.register(_request())
    fetcher.keys = None

    # Act / Assert
    assert not service.has_key(registration.client_id, "not-a-registered-thumbprint")
    assert not service.has_key("bot-unknown", "x")


def test_register_records_the_bot_in_the_ledger(service, ledger):
    # Act
    registration = service.register(_request())

    # Assert
    [entry] = ledger.find("bot.registered", client_id=registration.client_id)
    assert entry.data == {
        "name": "Example crawler",
        "operator_domain": "crawler.example.org",
        "jwks_url": JWKS_URL,
    }


def test_revoke_records_it_once_and_stops_authentication(service, ledger):
    # Arrange
    registration = service.register(_request())

    # Act
    first = service.revoke(registration.client_id, reason="ignored the terms")
    again = service.revoke(registration.client_id, reason="twice")

    # Assert
    assert first == again
    assert (first.client_id, first.reason) == (registration.client_id, "ignored the terms")
    assert len(ledger.find("bot.revoked", client_id=registration.client_id)) == 1
    assert service.authenticate(registration.client_id, registration.client_secret) is None
    assert service.revocations() == [first]


def test_revoke_unknown_bot_raises(service):
    # Act / Assert
    with pytest.raises(RegistrationError):
        service.revoke("bot-unknown")
