"""Unit tests for the verifier's lane decision."""

import pytest

from dabgw.crypto.dpop import JtiCache, create_proof
from dabgw.crypto.keys import generate_key, public_jwk
from dabgw.spec.revocations import REVOKED
from dabgw.spec.tokens import NETWORK_AUDIENCE, issue_license_token
from dabgw.verifier.application import Decision, EdgeRequest, Verifier, VerifierConfig
from support import ISSUER, PROVIDER, bot_confirmation, license_claims

URL = "http://origin:8081/files/open-data/open-data-0001.csv"


@pytest.fixture
def issuer_key():
    return generate_key()


@pytest.fixture
def bot_key():
    return generate_key()


@pytest.fixture
def verifier(issuer_key):
    config = VerifierConfig(
        issuer=ISSUER,
        audience=NETWORK_AUDIENCE,
        jwks={"keys": [public_jwk(issuer_key, kid="issuer-1")]},
    )
    return Verifier(config, PROVIDER, replay_cache=JtiCache())


@pytest.fixture
def mint(issuer_key, bot_key):
    def _mint(**overrides) -> str:
        fields = {"cnf": bot_confirmation(bot_key), **overrides}
        return issue_license_token(license_claims(**fields), issuer_key, kid="issuer-1")

    return _mint


def _request(token=None, proof=None, url=URL, scheme="License"):
    return EdgeRequest(
        method="GET",
        url=url,
        authorization=None if token is None else f"{scheme} {token}",
        dpop=proof,
    )


def test_decide_no_authorization_goes_to_default_lane(verifier):
    # Act
    decision = verifier.decide(_request())

    # Assert
    assert decision.status == 200
    assert decision.lane == "default"
    assert decision.bot_id is None


@pytest.mark.parametrize("authorization", ["Bearer abc", "License", "License   "])
def test_decide_other_scheme_or_empty_token_goes_to_default_lane(verifier, authorization):
    # Arrange
    request = EdgeRequest(method="GET", url=URL, authorization=authorization, dpop=None)

    # Act
    decision = verifier.decide(request)

    # Assert
    assert decision.lane == "default"


def test_decide_valid_token_and_proof_goes_to_token_lane(verifier, mint, bot_key):
    # Arrange
    token = mint()
    proof = create_proof(bot_key, "GET", URL, access_token=token)

    # Act
    decision = verifier.decide(_request(token, proof))

    # Assert
    assert decision.status == 200
    assert decision.lane == "token"
    assert decision.bot_id == "bot-123"


def test_decide_scheme_is_case_insensitive(verifier, mint, bot_key):
    # Arrange
    token = mint()
    proof = create_proof(bot_key, "GET", URL, access_token=token)

    # Act
    decision = verifier.decide(_request(token, proof, scheme="license"))

    # Assert
    assert decision.lane == "token"


def test_decide_invalid_token_returns_401_invalid_token(verifier, bot_key):
    # Arrange
    proof = create_proof(bot_key, "GET", URL, access_token="garbage")

    # Act
    decision = verifier.decide(_request("garbage", proof))

    # Assert
    assert decision.status == 401
    assert decision.error == "invalid_token"
    assert decision.www_authenticate().startswith('License error="invalid_token"')


def test_decide_missing_proof_returns_401(verifier, mint):
    # Act
    decision = verifier.decide(_request(mint()))

    # Assert
    assert decision.status == 401
    assert "DPoP" in decision.description


def test_decide_proof_from_other_key_returns_401(verifier, mint):
    # Arrange: a copied token, sent with the copier's own key
    token = mint()
    proof = create_proof(generate_key(), "GET", URL, access_token=token)

    # Act
    decision = verifier.decide(_request(token, proof))

    # Assert
    assert decision.status == 401
    assert "key" in decision.description


def test_decide_bad_proof_returns_401(verifier, mint, bot_key):
    # Arrange: proof made for another URL
    token = mint()
    proof = create_proof(bot_key, "GET", "http://origin:8081/other", access_token=token)

    # Act
    decision = verifier.decide(_request(token, proof))

    # Assert
    assert decision.status == 401
    assert "htu" in decision.description


def test_decide_collection_not_in_token_returns_403(verifier, mint, bot_key):
    # Arrange
    token = mint(collections=["toy-repo/other"])
    proof = create_proof(bot_key, "GET", URL, access_token=token)

    # Act
    decision = verifier.decide(_request(token, proof))

    # Assert
    assert decision.status == 403
    assert decision.error == "insufficient_scope"


def test_decide_token_for_other_provider_returns_403(verifier, mint, bot_key):
    # Arrange: same collection name, another provider
    token = mint(collections=["other-repo/open-data"])
    proof = create_proof(bot_key, "GET", URL, access_token=token)

    # Act
    decision = verifier.decide(_request(token, proof))

    # Assert
    assert (decision.status, decision.error) == (403, "insufficient_scope")


def test_decide_path_outside_files_needs_no_collection(verifier, mint, bot_key):
    # Arrange
    url = "http://origin:8081/"
    token = mint(collections=[])
    proof = create_proof(bot_key, "GET", url, access_token=token)

    # Act
    decision = verifier.decide(_request(token, proof, url=url))

    # Assert
    assert decision.lane == "token"


def test_www_authenticate_escapes_quotes_in_description():
    # Arrange
    decision = Decision(status=401, lane=None, error="invalid_token", description='bad "x"')

    # Act
    header = decision.www_authenticate()

    # Assert
    assert header == 'License error="invalid_token", error_description="bad \\"x\\""'


def test_decide_token_of_revoked_bot_is_refused(issuer_key, mint, bot_key):
    # Arrange: F4, the revocation list names the token's bot
    config = VerifierConfig(
        issuer=ISSUER,
        audience=NETWORK_AUDIENCE,
        jwks={"keys": [public_jwk(issuer_key, kid="issuer-1")]},
    )
    verifier = Verifier(config, PROVIDER, replay_cache=JtiCache(), revoked={"bot-123"})
    token = mint()
    proof = create_proof(bot_key, "GET", URL, access_token=token)

    # Act
    decision = verifier.decide(_request(token, proof))

    # Assert
    assert (decision.status, decision.error) == (401, "invalid_token")
    assert decision.description == REVOKED
