"""Unit tests for licence tokens: issue and verify."""

import time

import jwt
import pytest

from dabgw.crypto.dpop import JtiCache, create_proof
from dabgw.crypto.keys import generate_key, public_jwk
from dabgw.spec.tokens import (
    NETWORK_AUDIENCE,
    TokenError,
    TokenTrust,
    issue_license_token,
    verify_bound_token,
    verify_license_token,
)
from support import ISSUER, bot_confirmation, license_claims


@pytest.fixture
def issuer_key():
    return generate_key()


@pytest.fixture
def jwks(issuer_key):
    return {"keys": [public_jwk(issuer_key, kid="issuer-1")]}


def _verify(token, jwks):
    return verify_license_token(token, jwks, issuer=ISSUER, audience=NETWORK_AUDIENCE)


def test_verify_license_token_valid_token_returns_claims(issuer_key, jwks):
    # Arrange
    claims = license_claims()
    token = issue_license_token(claims, issuer_key, kid="issuer-1")

    # Act
    verified = _verify(token, jwks)

    # Assert
    assert verified == claims


def test_verify_license_token_expired_raises(issuer_key, jwks):
    # Arrange
    past = int(time.time()) - 600
    token = issue_license_token(license_claims(iat=past, exp=past + 60), issuer_key, kid="issuer-1")

    # Act / Assert
    with pytest.raises(TokenError, match="expired"):
        _verify(token, jwks)


def test_verify_license_token_other_audience_raises(issuer_key, jwks):
    # Arrange
    token = issue_license_token(
        license_claims(aud=["urn:dabgw:network:other"]), issuer_key, kid="issuer-1"
    )

    # Act / Assert
    with pytest.raises(TokenError, match="audience"):
        _verify(token, jwks)


def test_verify_license_token_other_issuer_raises(issuer_key, jwks):
    # Arrange
    token = issue_license_token(license_claims(iss="http://evil"), issuer_key, kid="issuer-1")

    # Act / Assert
    with pytest.raises(TokenError, match="issuer"):
        _verify(token, jwks)


def test_verify_license_token_unknown_kid_raises(issuer_key, jwks):
    # Arrange
    token = issue_license_token(license_claims(), issuer_key, kid="issuer-2")

    # Act / Assert
    with pytest.raises(TokenError, match="unknown signing key"):
        _verify(token, jwks)


def test_verify_license_token_forged_signature_raises(jwks):
    # Arrange: right kid, wrong key
    token = issue_license_token(license_claims(), generate_key(), kid="issuer-1")

    # Act / Assert
    with pytest.raises(TokenError, match="signature"):
        _verify(token, jwks)


def test_verify_license_token_dpop_proof_is_not_accepted_as_token(issuer_key, jwks):
    # Arrange: a DPoP proof is also an ES256 JWT; its typ must keep it out
    proof = create_proof(issuer_key, "GET", "http://origin/files/x")

    # Act / Assert
    with pytest.raises(TokenError, match="typ"):
        _verify(proof, jwks)


def test_verify_license_token_without_cnf_raises(issuer_key, jwks):
    # Arrange
    payload = license_claims().model_dump(exclude={"cnf"})
    token = jwt.encode(
        payload, issuer_key, algorithm="ES256", headers={"typ": "at+jwt", "kid": "issuer-1"}
    )

    # Act / Assert
    with pytest.raises(TokenError, match="cnf"):
        _verify(token, jwks)


def test_verify_license_token_garbage_raises(jwks):
    # Act / Assert
    with pytest.raises(TokenError, match="malformed"):
        _verify("garbage", jwks)


URL = "http://bulk:8000/toy-repo/files/open-data/a.csv"


@pytest.fixture
def bot_key():
    return generate_key()


@pytest.fixture
def bound(issuer_key, bot_key):
    """A token bound to ``bot_key`` and a matching DPoP proof for a GET of URL."""
    claims = license_claims(cnf=bot_confirmation(bot_key))
    token = issue_license_token(claims, issuer_key, kid="issuer-1")
    return claims, token, create_proof(bot_key, "GET", URL, access_token=token)


def _verify_bound(token, proof, jwks, **overrides):
    args = {"method": "GET", "url": URL, "replay_cache": JtiCache()}
    args.update(overrides)
    trust = TokenTrust(issuer=ISSUER, audience=NETWORK_AUDIENCE, jwks=jwks)
    return verify_bound_token(token, proof, trust, **args)


def test_verify_bound_token_proof_from_bound_key_returns_claims(jwks, bound):
    # Arrange
    claims, token, proof = bound

    # Act / Assert
    assert _verify_bound(token, proof, jwks) == claims


def test_verify_bound_token_without_proof_raises(jwks, bound):
    # Arrange
    _, token, _ = bound

    # Act / Assert
    with pytest.raises(TokenError, match="DPoP proof missing"):
        _verify_bound(token, None, jwks)


def test_verify_bound_token_proof_for_other_url_raises(jwks, bound):
    # Arrange
    _, token, proof = bound

    # Act / Assert
    with pytest.raises(TokenError, match="DPoP proof: .*htu"):
        _verify_bound(token, proof, jwks, url=URL + ".bak")


def test_verify_bound_token_proof_from_other_key_raises(jwks, bound):
    # Arrange
    _, token, _ = bound
    proof = create_proof(generate_key(), "GET", URL, access_token=token)

    # Act / Assert
    with pytest.raises(TokenError, match="not from the token's key"):
        _verify_bound(token, proof, jwks)


def test_verify_bound_token_bad_token_raises_before_proof_is_used(jwks, bound):
    # Arrange: a replay cache that would reject the proof if it were checked
    _, token, proof = bound
    cache = JtiCache()

    # Act / Assert
    with pytest.raises(TokenError, match="signature"):
        _verify_bound(token[:-4] + "AAAA", proof, jwks, replay_cache=cache)
    assert _verify_bound(token, proof, jwks, replay_cache=cache)
