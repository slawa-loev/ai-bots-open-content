"""EC P-256 keys, JWKs and JWK thumbprints (RFC 7517, RFC 7638).

The PoC uses one key type everywhere: EC P-256 with ES256 signatures. That keeps
the code small. Real bots may use other key types; the gateway would then need to
accept them too.

Run as a script to write a key pair for local use::

    python -m dabgw.crypto.keys var/keys/issuer issuer-1

This writes ``issuer.key.pem`` (private, never commit) and ``issuer.jwks.json``.
"""

import base64
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

Jwk = dict[str, Any]

_P256_COORDINATE_BYTES = 32


def b64url(data: bytes) -> str:
    """Base64url without padding, as JOSE uses it."""
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def generate_key() -> ec.EllipticCurvePrivateKey:
    """Return a new P-256 private key."""
    return ec.generate_private_key(ec.SECP256R1())


def public_jwk(key: ec.EllipticCurvePrivateKey, kid: str) -> Jwk:
    """Return the public half of ``key`` as a JWK with ``kid``, ``alg`` and ``use``."""
    numbers = key.public_key().public_numbers()
    return {
        "kty": "EC",
        "crv": "P-256",
        "x": b64url(numbers.x.to_bytes(_P256_COORDINATE_BYTES, "big")),
        "y": b64url(numbers.y.to_bytes(_P256_COORDINATE_BYTES, "big")),
        "kid": kid,
        "alg": "ES256",
        "use": "sig",
    }


def public_key_from_jwk(jwk: Jwk) -> ec.EllipticCurvePublicKey:
    """Build a public key from an EC P-256 JWK."""
    if jwk.get("kty") != "EC" or jwk.get("crv") != "P-256":
        raise ValueError("only EC P-256 keys are supported")
    x = int.from_bytes(_b64url_decode(jwk["x"]), "big")
    y = int.from_bytes(_b64url_decode(jwk["y"]), "big")
    return ec.EllipticCurvePublicNumbers(x, y, ec.SECP256R1()).public_key()


def jwk_thumbprint(jwk: Jwk) -> str:
    """Return the RFC 7638 SHA-256 thumbprint of an EC public JWK.

    Only the required members (``crv``, ``kty``, ``x``, ``y``) count, in
    lexicographic order with no whitespace. Other members such as ``kid`` are
    ignored, so the same key always has the same thumbprint.
    """
    if jwk.get("kty") != "EC":
        raise ValueError("only EC keys are supported")
    required = {name: jwk[name] for name in ("crv", "kty", "x", "y")}
    canonical = json.dumps(required, separators=(",", ":"), sort_keys=True)
    return b64url(hashlib.sha256(canonical.encode()).digest())


def load_private_key(path: Path) -> ec.EllipticCurvePrivateKey:
    """Load an unencrypted PEM private key written by :func:`write_keypair`."""
    key = serialization.load_pem_private_key(path.read_bytes(), password=None)
    if not isinstance(key, ec.EllipticCurvePrivateKey):
        raise ValueError(f"{path} is not an EC private key")
    return key


def write_keypair(stem: Path, kid: str) -> ec.EllipticCurvePrivateKey:
    """Write ``<stem>.key.pem`` and ``<stem>.jwks.json`` for a new key; return the key."""
    key = generate_key()
    stem.parent.mkdir(parents=True, exist_ok=True)
    pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    pem_path = stem.with_name(stem.name + ".key.pem")
    pem_path.touch(mode=0o600)
    pem_path.chmod(0o600)  # also when the file already existed
    pem_path.write_bytes(pem)
    jwks = {"keys": [public_jwk(key, kid=kid)]}
    stem.with_name(stem.name + ".jwks.json").write_text(json.dumps(jwks, indent=2))
    return key


if __name__ == "__main__":  # pragma: no cover - thin CLI wrapper
    write_keypair(Path(sys.argv[1]), kid=sys.argv[2])
