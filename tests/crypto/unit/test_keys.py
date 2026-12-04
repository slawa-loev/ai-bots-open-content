"""Unit tests for key handling and JWK thumbprints."""

import json

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

from dabgw.crypto.keys import (
    generate_key,
    jwk_thumbprint,
    load_private_key,
    public_jwk,
    public_key_from_jwk,
    write_keypair,
)

# Example key and its thumbprint from RFC 9449, sections 4.1 and 6.1.
RFC9449_JWK = {
    "kty": "EC",
    "x": "l8tFrhx-34tV3hRICRDY9zCkDlpBhF42UQUfWVAWBFs",
    "y": "9VE4jf_Ok_o64zbTTlcuNJajHmt6v9TDVrU0CdvGRDA",
    "crv": "P-256",
}
RFC9449_JKT = "0ZcOCORZNYy-DWpqq30jZyJGHTN0d2HglBV3uiguA4I"


def test_jwk_thumbprint_rfc9449_example_returns_published_value():
    # Act / Assert
    assert jwk_thumbprint(RFC9449_JWK) == RFC9449_JKT


def test_jwk_thumbprint_extra_members_are_ignored():
    # Arrange
    with_extras = {**RFC9449_JWK, "kid": "bot-1", "alg": "ES256", "use": "sig"}

    # Act / Assert
    assert jwk_thumbprint(with_extras) == RFC9449_JKT


def test_jwk_thumbprint_non_ec_key_raises():
    # Act / Assert
    with pytest.raises(ValueError, match="EC"):
        jwk_thumbprint({"kty": "RSA", "n": "abc", "e": "AQAB"})


def test_public_jwk_has_no_private_part_and_carries_kid():
    # Arrange
    key = generate_key()

    # Act
    jwk = public_jwk(key, kid="k1")

    # Assert
    assert jwk["kty"] == "EC"
    assert jwk["crv"] == "P-256"
    assert jwk["kid"] == "k1"
    assert jwk["alg"] == "ES256"
    assert "d" not in jwk


def test_public_key_from_jwk_round_trips():
    # Arrange
    key = generate_key()
    jwk = public_jwk(key, kid="k1")

    # Act
    public_key = public_key_from_jwk(jwk)

    # Assert
    assert public_key.public_numbers() == key.public_key().public_numbers()


def test_write_keypair_writes_loadable_private_key_and_jwks(tmp_path):
    # Act
    write_keypair(tmp_path / "issuer", kid="issuer-1")

    # Assert
    key = load_private_key(tmp_path / "issuer.key.pem")
    jwks = json.loads((tmp_path / "issuer.jwks.json").read_text())
    assert jwks["keys"] == [public_jwk(key, kid="issuer-1")]


def test_public_key_from_jwk_non_p256_key_raises():
    # Act / Assert
    with pytest.raises(ValueError, match="P-256"):
        public_key_from_jwk({"kty": "EC", "crv": "P-384", "x": "a", "y": "b"})


def test_load_private_key_non_ec_key_raises(tmp_path):
    # Arrange
    path = tmp_path / "ed.key.pem"
    path.write_bytes(
        ed25519.Ed25519PrivateKey.generate().private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )

    # Act / Assert
    with pytest.raises(ValueError, match="not an EC private key"):
        load_private_key(path)


def test_write_keypair_private_key_is_readable_by_owner_only(tmp_path):
    # Act
    write_keypair(tmp_path / "issuer", kid="issuer-1")

    # Assert
    assert (tmp_path / "issuer.key.pem").stat().st_mode & 0o077 == 0
