"""Unit tests for the OLP licence server: /token, /introspect and /key."""

import time
from pathlib import Path

import jwt
import pytest

from dabgw.crypto.dpop import create_proof
from dabgw.crypto.keys import generate_key, jwk_thumbprint, public_jwk
from dabgw.gateway.application.licensing import (
    ClientCredentials,
    LicensingService,
    OlpError,
    Signer,
    TokenRequest,
)
from dabgw.gateway.application.registration import RegistrationRequest, RegistrationService
from dabgw.spec.rsl import license_xml
from dabgw.spec.tokens import NETWORK_AUDIENCE, verify_license_token
from dabgw.terms.registry import TermsRegistry, load_terms, terms_version
from support import ISSUER, JWKS_URL, FakeJwksFetcher

TERMS_DIR = Path(__file__).parents[3] / "fixtures" / "terms"
S5_TERMS = TERMS_DIR.parent / "terms-variants" / "toy-repo-s5.yaml"
TOKEN_URL = "http://gateway:8000/olp/toy-repo/token"


@pytest.fixture
def bot_key():
    return generate_key()


@pytest.fixture
def registry():
    return TermsRegistry.from_directory(TERMS_DIR)


@pytest.fixture
def registration(bot_key, ledger):
    return RegistrationService(FakeJwksFetcher([public_jwk(bot_key, kid="k1")]), ledger=ledger)


@pytest.fixture
def credentials(registration):
    result = registration.register(
        RegistrationRequest(
            name="Example crawler",
            operator_domain="crawler.example.org",
            contact="mailto:bots@crawler.example.org",
            jwks_url=JWKS_URL,
        )
    )
    return ClientCredentials(result.client_id, result.client_secret)


@pytest.fixture
def signer():
    return Signer(key=generate_key(), kid="issuer-1", issuer=ISSUER)


@pytest.fixture
def service(registry, registration, signer, ledger):
    return LicensingService(registry, registration, signer, ledger=ledger)


@pytest.fixture
def service_at(registry, registration, signer, ledger):
    """Build the service with another clock, sharing the other fixtures."""

    def _build(clock):
        return LicensingService(registry, registration, signer, ledger=ledger, clock=clock)

    return _build


@pytest.fixture
def token_request(registry, bot_key):
    """Build a /token request for a collection; keyword arguments override fields."""

    def _build(collection_id="open-data", **overrides):
        collection = registry.get("toy-repo").collection(collection_id)
        fields = {
            "grant_type": "client_credentials",
            "license": license_xml(collection.licences[0]),
            "resource": collection.url,
            "dpop_proof": create_proof(bot_key, "POST", TOKEN_URL),
            "htu": TOKEN_URL,
        }
        fields.update(overrides)
        return TokenRequest(**fields)

    return _build


def _claims(signer, token):
    return verify_license_token(token, signer.jwks(), issuer=ISSUER, audience=NETWORK_AUDIENCE)


def _jti(token):
    return jwt.decode(token, options={"verify_signature": False})["jti"]


def _olp_error(call) -> OlpError:
    with pytest.raises(OlpError) as info:
        call()
    return info.value


def test_issue_valid_request_returns_dpop_bound_token(
    service, credentials, token_request, signer, bot_key, registry
):
    # Act
    grant = service.issue("toy-repo", credentials, token_request())

    # Assert
    claims = _claims(signer, grant.access_token)
    assert grant.expires_in == 4 * 60 * 60
    assert claims.exp - claims.iat == 4 * 60 * 60
    assert claims.sub == credentials.client_id
    assert claims.aud == [NETWORK_AUDIENCE]
    assert claims.collections == ["toy-repo/open-data"]
    assert claims.usages == ["all"]
    assert claims.terms_version == terms_version(registry.get("toy-repo"))
    assert claims.cnf.jkt == jwk_thumbprint(public_jwk(bot_key, kid=""))


def test_token_lifetime_from_settings_sets_expires_in(
    registry, registration, signer, ledger, credentials, token_request
):
    # Arrange
    service = LicensingService(
        registry, registration, signer, ledger=ledger, token_lifetime_seconds=60
    )

    # Act
    grant = service.issue("toy-repo", credentials, token_request())

    # Assert
    claims = _claims(signer, grant.access_token)
    assert grant.expires_in == 60
    assert claims.exp - claims.iat == 60


def test_issue_records_acceptance_once_and_every_token(
    service, credentials, token_request, ledger, registry
):
    # Act: two tokens with the same licence and terms
    first = service.issue("toy-repo", credentials, token_request())
    service.issue("toy-repo", credentials, token_request())

    # Assert
    accepted = ledger.find("terms.accepted", provider="toy-repo", client_id=credentials.client_id)
    issued = ledger.find("token.issued", provider="toy-repo", client_id=credentials.client_id)
    assert len(accepted) == 1
    assert accepted[0].data["collection"] == "open-data"
    assert accepted[0].data["terms_version"] == terms_version(registry.get("toy-repo"))
    assert accepted[0].data["license_hash"].startswith("sha256:")
    assert accepted[0].data["usages"] == ["all"]
    assert issued[0].data["jti"] == _jti(first.access_token)
    assert len(issued) == 2


def test_issue_other_collection_records_another_acceptance(
    service, credentials, token_request, ledger
):
    # Act
    service.issue("toy-repo", credentials, token_request())
    service.issue("toy-repo", credentials, token_request("green-oa"))

    # Assert
    accepted = ledger.find("terms.accepted", client_id=credentials.client_id)
    assert [e.data["collection"] for e in accepted] == ["open-data", "green-oa"]


def test_issue_refused_request_records_nothing_new(service, token_request, ledger):
    # Arrange
    before = len(ledger.entries())

    # Act
    _olp_error(lambda: service.issue("toy-repo", None, token_request()))

    # Assert
    assert len(ledger.entries()) == before


def test_issue_green_oa_usages_leave_out_prohibited_ones(
    service, credentials, token_request, signer
):
    # Act
    grant = service.issue("toy-repo", credentials, token_request("green-oa"))

    # Assert
    assert _claims(signer, grant.access_token).usages == ["ai-index", "ai-input", "search"]


@pytest.mark.parametrize(
    ("overrides", "error", "status"),
    [
        ({"grant_type": "password"}, "unsupported_grant_type", 400),
        ({"license": None}, "invalid_request", 400),
        ({"resource": None}, "invalid_request", 400),
        ({"grant_type": None}, "invalid_request", 400),
        ({"dpop_proof": None}, "invalid_dpop_proof", 400),
        ({"resource": "/files/other/"}, "invalid_resource", 400),
        ({"license": "<license"}, "invalid_license", 400),
    ],
    ids=[
        "other_grant_type",
        "missing_license",
        "missing_resource",
        "missing_grant_type",
        "missing_dpop_proof",
        "unknown_resource",
        "malformed_license",
    ],
)
def test_issue_bad_request_field_raises_olp_error(
    service, credentials, token_request, overrides, error, status
):
    # Act
    raised = _olp_error(lambda: service.issue("toy-repo", credentials, token_request(**overrides)))

    # Assert
    assert (raised.error, raised.status) == (error, status)


@pytest.mark.parametrize("secret", ["wrong", None], ids=["wrong_secret", "no_credentials"])
def test_issue_bad_credentials_raises_invalid_client(service, credentials, token_request, secret):
    # Arrange
    given = None if secret is None else ClientCredentials(credentials.client_id, secret)

    # Act
    error = _olp_error(lambda: service.issue("toy-repo", given, token_request()))

    # Assert
    assert (error.error, error.status) == ("invalid_client", 401)


def test_issue_unknown_provider_raises_404(service, credentials, token_request):
    # Act
    error = _olp_error(lambda: service.issue("nope", credentials, token_request()))

    # Assert
    assert error.status == 404


def test_issue_proof_for_other_url_raises_invalid_dpop_proof(
    service, credentials, token_request, bot_key
):
    # Arrange
    proof = create_proof(bot_key, "POST", "http://elsewhere/token")

    # Act
    error = _olp_error(
        lambda: service.issue("toy-repo", credentials, token_request(dpop_proof=proof))
    )

    # Assert
    assert error.error == "invalid_dpop_proof"
    assert "htu" in error.description


def test_issue_proof_from_unregistered_key_raises_invalid_dpop_proof(
    service, credentials, token_request
):
    # Arrange: a thief with the client secret but not the bot's key
    proof = create_proof(generate_key(), "POST", TOKEN_URL)

    # Act
    error = _olp_error(
        lambda: service.issue("toy-repo", credentials, token_request(dpop_proof=proof))
    )

    # Assert
    assert error.error == "invalid_dpop_proof"
    assert "not registered" in error.description


def test_issue_licence_not_offered_raises_invalid_license(
    service, credentials, token_request, registry
):
    # Arrange: the green-oa licence, asked for on open-data
    green = license_xml(registry.get("toy-repo").collection("green-oa").licences[0])

    # Act
    error = _olp_error(lambda: service.issue("toy-repo", credentials, token_request(license=green)))

    # Assert
    assert error.error == "invalid_license"
    assert "not offered" in error.description


def test_issue_replayed_proof_raises_invalid_dpop_proof(service, credentials, token_request):
    # Arrange
    request = token_request()
    service.issue("toy-repo", credentials, request)

    # Act
    error = _olp_error(lambda: service.issue("toy-repo", credentials, request))

    # Assert
    assert error.error == "invalid_dpop_proof"


@pytest.fixture
def access_token(service, credentials, token_request):
    return service.issue("toy-repo", credentials, token_request()).access_token


def test_introspect_covered_resource_is_active_and_permitted(
    service, credentials, access_token, registry
):
    # Act
    result = service.introspect(
        "toy-repo", credentials, access_token, "http://origin:8080/files/open-data/a.csv"
    )

    # Assert
    assert result.active
    assert result.permitted
    assert result.reason is None
    assert result.license == license_xml(
        registry.get("toy-repo").collection("open-data").licences[0]
    )


def test_introspect_other_collection_is_active_but_not_permitted(
    service, credentials, access_token
):
    # Act
    result = service.introspect("toy-repo", credentials, access_token, "/files/green-oa/a.txt")

    # Assert
    assert result.active
    assert not result.permitted
    assert "not covered" in result.reason


def test_introspect_garbage_token_is_inactive(service, credentials):
    # Act
    result = service.introspect("toy-repo", credentials, "garbage", "/files/open-data/a.csv")

    # Assert
    assert not result.active
    assert not result.permitted
    assert result.license is None


def test_introspect_issued_token_after_expiry_is_inactive(
    service_at, credentials, token_request, bot_key
):
    # Arrange: one service issues the token five hours in the past, then its clock catches up
    now = [time.time() - 5 * 60 * 60]
    service = service_at(lambda: now[0])
    proof = create_proof(bot_key, "POST", TOKEN_URL, iat=int(now[0]))
    token = service.issue("toy-repo", credentials, token_request(dpop_proof=proof)).access_token
    now[0] = time.time()

    # Act
    result = service.introspect("toy-repo", credentials, token, "/files/open-data/a.csv")

    # Assert
    assert not result.active
    assert "expired" in result.reason


def test_introspect_unknown_token_is_inactive(
    registry, registration, signer, credentials, access_token, ledger
):
    # Arrange: same key, but a server that did not issue the token (e.g. after a restart)
    other = LicensingService(registry, registration, signer, ledger=ledger)

    # Act
    result = other.introspect("toy-repo", credentials, access_token, "/files/open-data/a.csv")

    # Assert
    assert not result.active
    assert "unknown" in result.reason


def test_introspect_after_terms_change_is_not_permitted(
    registry, credentials, access_token, service
):
    # Arrange: the provider changed its terms after the token was issued
    registry.replace(registry.get("toy-repo").model_copy(update={"name": "Renamed Repository"}))

    # Act
    result = service.introspect("toy-repo", credentials, access_token, "/files/open-data/a.csv")

    # Assert
    assert result.active
    assert not result.permitted
    assert "terms changed" in result.reason


def test_introspect_missing_token_raises_invalid_request(service, credentials):
    # Act
    error = _olp_error(lambda: service.introspect("toy-repo", credentials, None, "/files/x"))

    # Assert
    assert (error.error, error.status) == ("invalid_request", 400)


def test_introspect_bad_credentials_raises_invalid_client(service, access_token):
    # Act
    error = _olp_error(
        lambda: service.introspect("toy-repo", None, access_token, "/files/open-data/a")
    )

    # Assert
    assert error.error == "invalid_client"


def test_key_is_refused_because_nothing_is_encrypted(service, credentials):
    # Act
    error = _olp_error(lambda: service.key("toy-repo", credentials))

    # Assert
    assert (error.error, error.status) == ("invalid_request", 400)
    assert "encrypted" in error.description


def test_issue_after_terms_change_refuses_the_withdrawn_licence(
    service, credentials, token_request, registry
):
    # Arrange: S5, the bot built its request from the old terms
    old_request = token_request()
    registry.replace(load_terms(S5_TERMS))

    # Act
    error = _olp_error(lambda: service.issue("toy-repo", credentials, old_request))

    # Assert
    assert error.error == "invalid_license"
    assert "terms changed" in error.description
    assert "read the RSL document again" in error.description


def test_issue_after_terms_change_with_new_licence_records_a_new_acceptance(
    service, credentials, token_request, registry, signer, ledger
):
    # Arrange: one token under the old terms, then the change
    service.issue("toy-repo", credentials, token_request())
    registry.replace(load_terms(S5_TERMS))

    # Act: the bot read the RSL document again and offers its first licence
    grant = service.issue("toy-repo", credentials, token_request())

    # Assert
    claims = _claims(signer, grant.access_token)
    assert claims.terms_version == terms_version(registry.get("toy-repo"))
    assert claims.usages == ["ai-index", "ai-input", "search"]
    accepted = ledger.find("terms.accepted", client_id=credentials.client_id)
    assert [e.data["terms_version"] for e in accepted][-1] == claims.terms_version
    assert len(accepted) == 2


def test_issue_after_terms_change_never_offered_licence_is_not_called_withdrawn(
    service, credentials, token_request, registry
):
    # Arrange: S5, then a licence no version ever offered for open-data
    green = license_xml(registry.get("toy-repo").collection("green-oa").licences[0])
    registry.replace(load_terms(S5_TERMS))

    # Act
    error = _olp_error(lambda: service.issue("toy-repo", credentials, token_request(license=green)))

    # Assert
    assert error.error == "invalid_license"
    assert "not offered" in error.description
    assert "terms changed" not in error.description
