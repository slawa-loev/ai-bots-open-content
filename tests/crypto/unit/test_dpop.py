"""Unit tests for DPoP proofs (RFC 9449)."""

import time

import jwt
import pytest

from dabgw.crypto.dpop import (
    DPoPError,
    JtiCache,
    access_token_hash,
    create_proof,
    normalise_htu,
    verify_proof,
)
from dabgw.crypto.keys import generate_key, jwk_thumbprint, public_jwk

URL = "http://origin:8081/files/open-data/open-data-0001.csv"


@pytest.fixture
def key():
    return generate_key()


@pytest.fixture
def verify():
    """Verify with a fresh replay cache; keyword arguments override the defaults."""

    def _verify(proof: str, **overrides):
        args = {"htm": "GET", "htu": URL, "replay_cache": JtiCache(), "now": time.time()}
        args.update(overrides)
        return verify_proof(proof, **args)

    return _verify


def test_verify_proof_valid_proof_returns_key_thumbprint(key, verify):
    # Arrange
    proof = create_proof(key, "GET", URL)

    # Act
    jkt = verify(proof)

    # Assert
    assert jkt == jwk_thumbprint(public_jwk(key, kid="ignored"))


def test_verify_proof_with_access_token_checks_ath(key, verify):
    # Arrange
    proof = create_proof(key, "GET", URL, access_token="token-a")

    # Act / Assert
    assert verify(proof, access_token="token-a")
    with pytest.raises(DPoPError, match="ath"):
        verify(proof, access_token="token-b")


def test_verify_proof_missing_ath_when_token_presented_raises(key, verify):
    # Arrange
    proof = create_proof(key, "GET", URL)

    # Act / Assert
    with pytest.raises(DPoPError, match="ath"):
        verify(proof, access_token="token-a")


def test_verify_proof_wrong_method_raises(key, verify):
    # Arrange
    proof = create_proof(key, "POST", URL)

    # Act / Assert
    with pytest.raises(DPoPError, match="htm"):
        verify(proof)


def test_verify_proof_wrong_url_raises(key, verify):
    # Arrange
    proof = create_proof(key, "GET", "http://origin:8081/files/open-data/other.csv")

    # Act / Assert
    with pytest.raises(DPoPError, match="htu"):
        verify(proof)


def test_verify_proof_query_string_is_ignored(key, verify):
    # Arrange
    proof = create_proof(key, "GET", URL)

    # Act / Assert
    assert verify(proof, htu=URL + "?page=2")


@pytest.mark.parametrize("age", [-120, 120])
def test_verify_proof_iat_outside_window_raises(key, verify, age):
    # Arrange
    now = time.time()
    proof = create_proof(key, "GET", URL, iat=int(now) - age)

    # Act / Assert
    with pytest.raises(DPoPError, match="iat"):
        verify(proof, now=now)


def test_verify_proof_replayed_jti_raises(key, verify):
    # Arrange
    cache = JtiCache()
    proof = create_proof(key, "GET", URL)
    verify(proof, replay_cache=cache)

    # Act / Assert
    with pytest.raises(DPoPError, match="replay"):
        verify(proof, replay_cache=cache)


def test_verify_proof_signed_by_other_key_raises(key, verify):
    # Arrange: header carries one key, signature made with another
    other = generate_key()
    claims = {"jti": "j1", "htm": "GET", "htu": URL, "iat": int(time.time())}
    headers = {"typ": "dpop+jwt", "jwk": public_jwk(key, kid="k")}
    proof = jwt.encode(claims, other, algorithm="ES256", headers=headers)

    # Act / Assert
    with pytest.raises(DPoPError, match="signature"):
        verify(proof)


def test_verify_proof_wrong_typ_raises(key, verify):
    # Arrange
    claims = {"jti": "j1", "htm": "GET", "htu": URL, "iat": int(time.time())}
    headers = {"typ": "at+jwt", "jwk": public_jwk(key, kid="k")}
    proof = jwt.encode(claims, key, algorithm="ES256", headers=headers)

    # Act / Assert
    with pytest.raises(DPoPError, match="typ"):
        verify(proof)


def test_verify_proof_private_key_in_header_raises(key, verify):
    # Arrange
    private_jwk = {**public_jwk(key, kid="k"), "d": "secret"}
    claims = {"jti": "j1", "htm": "GET", "htu": URL, "iat": int(time.time())}
    proof = jwt.encode(
        claims, key, algorithm="ES256", headers={"typ": "dpop+jwt", "jwk": private_jwk}
    )

    # Act / Assert
    with pytest.raises(DPoPError, match="private"):
        verify(proof)


def test_verify_proof_garbage_raises(verify):
    # Act / Assert
    with pytest.raises(DPoPError, match="malformed"):
        verify("not-a-jwt")


def test_access_token_hash_matches_rfc9449_definition():
    # RFC 9449 section 4.2: base64url of SHA-256 of the ASCII access token, no padding.
    assert access_token_hash("abc") == "ungWv48Bz-pBQUDeXa4iI7ADYaOWF3qctBD_YfIAFa0"


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("HTTP://Origin:8081/files/a?x=1#frag", "http://origin:8081/files/a"),
        ("http://origin:80/files/a", "http://origin/files/a"),
        ("https://origin:443/files/a", "https://origin/files/a"),
    ],
)
def test_normalise_htu_drops_query_fragment_and_default_port(url, expected):
    assert normalise_htu(url) == expected


def test_jti_cache_forgets_entries_after_ttl():
    # Arrange
    cache = JtiCache(ttl_seconds=10)
    cache.add("j1", now=100.0)

    # Act / Assert
    assert cache.seen("j1", now=105.0)
    assert not cache.seen("j1", now=111.0)


def test_verify_proof_hmac_alg_raises(key, verify):
    # Arrange: an attacker picks a symmetric algorithm
    claims = {"jti": "j1", "htm": "GET", "htu": URL, "iat": int(time.time())}
    headers = {"typ": "dpop+jwt", "jwk": public_jwk(key, kid="k")}
    proof = jwt.encode(
        claims, "shared-secret-of-32-bytes-or-more!", algorithm="HS256", headers=headers
    )

    # Act / Assert
    with pytest.raises(DPoPError, match="alg"):
        verify(proof)


def test_verify_proof_without_jwk_header_raises(key, verify):
    # Arrange
    claims = {"jti": "j1", "htm": "GET", "htu": URL, "iat": int(time.time())}
    proof = jwt.encode(claims, key, algorithm="ES256", headers={"typ": "dpop+jwt"})

    # Act / Assert
    with pytest.raises(DPoPError, match="jwk"):
        verify(proof)


def test_verify_proof_without_jti_raises(key, verify):
    # Arrange
    claims = {"htm": "GET", "htu": URL, "iat": int(time.time())}
    headers = {"typ": "dpop+jwt", "jwk": public_jwk(key, kid="k")}
    proof = jwt.encode(claims, key, algorithm="ES256", headers=headers)

    # Act / Assert
    with pytest.raises(DPoPError, match="jti"):
        verify(proof)
