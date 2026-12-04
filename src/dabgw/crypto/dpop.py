"""DPoP proofs (RFC 9449): prove that the sender of a token holds its key.

A DPoP proof is a short JWT that the bot signs for each request. Its header holds
the bot's public key; its claims name the HTTP method (``htm``) and URL (``htu``),
the time (``iat``), a unique ID (``jti``) and, when a token is sent along, the
token's hash (``ath``). A copied token is useless without the key, because the
copier cannot sign new proofs.

The PoC sends proofs next to OLP's ``Authorization: License <token>`` header. RFC
9449 itself would use the ``DPoP`` scheme; see doc 10, "What the RSL 1.0 spec
fixes".
"""

import hashlib
import time
import uuid
from urllib.parse import urlsplit, urlunsplit

import jwt
from cryptography.hazmat.primitives.asymmetric import ec

from dabgw.crypto.keys import Jwk, b64url, jwk_thumbprint, public_jwk, public_key_from_jwk

PROOF_TYP = "dpop+jwt"
PROOF_ALG = "ES256"
MAX_PROOF_AGE_SECONDS = 60
_DEFAULT_PORTS = {"http": 80, "https": 443}


class DPoPError(Exception):
    """A DPoP proof is missing, malformed or does not match the request."""


class JtiCache:
    """Remembers proof IDs for a while, so a proof cannot be replayed.

    In memory and per process. That is enough for one verifier in the PoC; several
    verifier instances would need a shared store.
    """

    def __init__(self, ttl_seconds: float = 2 * MAX_PROOF_AGE_SECONDS) -> None:
        self._ttl = ttl_seconds
        self._seen: dict[str, float] = {}

    def seen(self, jti: str, now: float) -> bool:
        """Return whether ``jti`` was added less than ``ttl_seconds`` before ``now``."""
        added = self._seen.get(jti)
        return added is not None and now - added < self._ttl

    def add(self, jti: str, now: float) -> None:
        """Record ``jti`` at time ``now`` and drop entries that have expired."""
        self._seen = {j: t for j, t in self._seen.items() if now - t < self._ttl}
        self._seen[jti] = now


def access_token_hash(access_token: str) -> str:
    """Return the ``ath`` value for a token: base64url(SHA-256(token))."""
    return b64url(hashlib.sha256(access_token.encode("ascii")).digest())


def normalise_htu(url: str) -> str:
    """Normalise a URL for ``htu`` comparison.

    Lowercases scheme and host, drops a default port, the query and the fragment
    (RFC 9449 section 4.3).

    Examples
    --------
    >>> normalise_htu("HTTP://Origin:80/files/a?x=1")
    'http://origin/files/a'
    """
    parts = urlsplit(url)
    scheme = parts.scheme.lower()
    host = (parts.hostname or "").lower()
    netloc = host if parts.port in (None, _DEFAULT_PORTS.get(scheme)) else f"{host}:{parts.port}"
    return urlunsplit((scheme, netloc, parts.path or "/", "", ""))


def create_proof(
    key: ec.EllipticCurvePrivateKey,
    htm: str,
    htu: str,
    *,
    access_token: str | None = None,
    iat: int | None = None,
) -> str:
    """Return a DPoP proof JWT for one request, signed with ``key``."""
    claims: dict[str, str | int] = {
        "jti": str(uuid.uuid4()),
        "htm": htm,
        "htu": htu,
        "iat": int(time.time()) if iat is None else iat,
    }
    if access_token is not None:
        claims["ath"] = access_token_hash(access_token)
    jwk = {k: v for k, v in public_jwk(key, kid="").items() if k in ("kty", "crv", "x", "y")}
    return jwt.encode(claims, key, algorithm=PROOF_ALG, headers={"typ": PROOF_TYP, "jwk": jwk})


def _proof_jwk(proof: str) -> Jwk:
    """Check the proof's header and return the public key it carries."""
    try:
        header = jwt.get_unverified_header(proof)
    except jwt.PyJWTError as exc:
        raise DPoPError("malformed proof") from exc
    if header.get("typ") != PROOF_TYP:
        raise DPoPError("typ must be dpop+jwt")
    if header.get("alg") != PROOF_ALG:
        raise DPoPError("alg must be ES256")
    jwk = header.get("jwk")
    if not isinstance(jwk, dict):
        raise DPoPError("jwk header missing")
    if "d" in jwk:
        raise DPoPError("jwk header must not hold a private key")
    return jwk


def _check_claims(
    claims: dict[str, object], *, htm: str, htu: str, access_token: str | None, now: float
) -> None:
    if claims.get("htm") != htm:
        raise DPoPError("htm does not match the request method")
    if normalise_htu(str(claims.get("htu", ""))) != normalise_htu(htu):
        raise DPoPError("htu does not match the request URL")
    iat = claims.get("iat")
    if not isinstance(iat, int) or abs(now - iat) > MAX_PROOF_AGE_SECONDS:
        raise DPoPError("iat is outside the allowed window")
    if access_token is not None and claims.get("ath") != access_token_hash(access_token):
        raise DPoPError("ath does not match the access token")


def verify_proof(
    proof: str,
    *,
    htm: str,
    htu: str,
    replay_cache: JtiCache,
    access_token: str | None = None,
    now: float | None = None,
) -> str:
    """Check a DPoP proof against one request and return the key's thumbprint.

    The caller compares the thumbprint with the token's ``cnf.jkt`` (at a resource)
    or with the bot's registered keys (at ``/token``).

    Raises
    ------
    DPoPError
        If any check fails. The message names the check.
    """
    now = time.time() if now is None else now
    jwk = _proof_jwk(proof)
    try:
        public_key = public_key_from_jwk(jwk)
        claims = jwt.decode(
            proof,
            public_key,
            algorithms=[PROOF_ALG],
            options={"verify_exp": False, "verify_iat": False, "verify_nbf": False},
        )
    except (jwt.PyJWTError, ValueError, KeyError) as exc:
        raise DPoPError("signature check failed") from exc
    _check_claims(claims, htm=htm, htu=htu, access_token=access_token, now=now)
    jti = claims.get("jti")
    if not isinstance(jti, str) or not jti:
        raise DPoPError("jti missing")
    if replay_cache.seen(jti, now):
        raise DPoPError("proof replay: jti already used")
    replay_cache.add(jti, now)
    return jwk_thumbprint(jwk)
