"""Licence tokens: what the gateway issues and what edges and channels check.

A licence token is a signed JWT in the shape of an OAuth JWT access token (RFC
9068, ``typ: at+jwt``). OLP treats tokens as opaque to the client (RSL 1.0 section
5.4.3), so this format is a gateway choice. It lets an edge check a token offline,
with only the gateway's public keys.

Claims beyond RFC 9068:

``collections``
    Collections the token covers, each qualified by its provider, e.g.
    ``toy-repo/open-data`` (see :func:`collection_scope`).
``usages``
    RSL usage tokens the bot accepted, e.g. ``ai-train``.
``terms_version``
    Hash of the licence terms the bot accepted.
``cnf.jkt``
    Thumbprint of the bot's key (RFC 9449). Each request needs a DPoP proof
    signed with that key.
"""

from dataclasses import dataclass
from typing import Any

import jwt
from cryptography.hazmat.primitives.asymmetric import ec
from pydantic import BaseModel, ValidationError

from dabgw.crypto.dpop import DPoPError, JtiCache, verify_proof

TOKEN_TYP = "at+jwt"  # noqa: S105 - JOSE header value, not a secret
TOKEN_ALG = "ES256"  # noqa: S105 - algorithm name, not a secret

AUTH_SCHEME = "license"
"""OLP's scheme for presenting a token: ``Authorization: License <token>``."""

NETWORK_AUDIENCE = "urn:dabgw:network:surf"
"""Audience of every licence token. Every edge and channel in the network accepts it.

PoC addition to RSL 1.0 and OLP, which leave the token's audience open. One
audience for the whole network keeps a token usable at a provider's edge and at
a bulk channel; the collection scope (:func:`collection_scope`) limits what it opens.
"""


def collection_scope(provider: str, collection: str) -> str:
    """Return the token scope for a collection, qualified by its provider.

    Collection IDs are only unique within a provider, and a token has one network
    audience, so the scope names both.

    Examples
    --------
    >>> collection_scope("toy-repo", "open-data")
    'toy-repo/open-data'
    """
    return f"{provider}/{collection}"


def license_token(authorization: str | None) -> str | None:
    """Return the token from an ``Authorization: License <token>`` header, else None.

    Examples
    --------
    >>> license_token("License abc")
    'abc'
    >>> license_token("Bearer abc") is None
    True
    """
    if authorization is None:
        return None
    scheme, _, token = authorization.strip().partition(" ")
    if scheme.lower() != AUTH_SCHEME or not token.strip():
        return None
    return token.strip()


def license_challenge(error: str, description: str) -> str:
    """Return the ``WWW-Authenticate`` value for a refused token (RSL 1.0 CAP, section 6).

    Examples
    --------
    >>> license_challenge("invalid_token", "token expired")
    'License error="invalid_token", error_description="token expired"'
    """
    escaped = description.replace("\\", "\\\\").replace('"', '\\"')
    return f'License error="{error}", error_description="{escaped}"'


class TokenError(Exception):
    """A licence token is malformed, expired or not for this audience."""


@dataclass(frozen=True)
class TokenTrust:
    """What a resource server trusts: the gateway (issuer), its keys and its own audience."""

    issuer: str
    audience: str
    jwks: dict[str, Any]


class Confirmation(BaseModel):
    """Key binding: the token works only with the key that has this thumbprint."""

    jkt: str


class LicenseClaims(BaseModel):
    """Claims of a licence token."""

    iss: str
    sub: str
    client_id: str
    aud: list[str]
    iat: int
    exp: int
    jti: str
    collections: list[str]
    usages: list[str]
    terms_version: str
    cnf: Confirmation


def issue_license_token(claims: LicenseClaims, key: ec.EllipticCurvePrivateKey, kid: str) -> str:
    """Sign ``claims`` with the gateway key ``key`` (published under ``kid``)."""
    return jwt.encode(
        claims.model_dump(), key, algorithm=TOKEN_ALG, headers={"typ": TOKEN_TYP, "kid": kid}
    )


def _signing_key(token: str, jwks: dict[str, Any]) -> jwt.PyJWK:
    try:
        header = jwt.get_unverified_header(token)
    except jwt.PyJWTError as exc:
        raise TokenError("malformed token") from exc
    if header.get("typ") != TOKEN_TYP:
        raise TokenError("typ must be at+jwt")
    try:
        return jwt.PyJWKSet.from_dict(jwks)[str(header.get("kid"))]
    except KeyError as exc:
        raise TokenError("unknown signing key") from exc


def verify_license_token(
    token: str, jwks: dict[str, Any], *, issuer: str, audience: str
) -> LicenseClaims:
    """Check signature, expiry, issuer and audience; return the claims.

    ``jwks`` is the gateway's published key set. Checking the DPoP proof against
    ``cnf.jkt`` is the caller's job.

    Raises
    ------
    TokenError
        If any check fails.
    """
    key = _signing_key(token, jwks)
    try:
        payload = jwt.decode(
            token,
            key,
            algorithms=[TOKEN_ALG],
            issuer=issuer,
            audience=audience,
            options={"require": ["iss", "sub", "aud", "exp", "iat", "jti", "cnf"]},
        )
    except jwt.ExpiredSignatureError as exc:
        raise TokenError("token expired") from exc
    except jwt.InvalidAudienceError as exc:
        raise TokenError("token is not for this audience") from exc
    except jwt.InvalidIssuerError as exc:
        raise TokenError("token issuer is not trusted") from exc
    except jwt.MissingRequiredClaimError as exc:
        raise TokenError(f"token claim missing: {exc.claim}") from exc
    except jwt.PyJWTError as exc:
        raise TokenError("token signature check failed") from exc
    try:
        return LicenseClaims.model_validate(payload)
    except ValidationError as exc:  # pragma: no cover - only for tokens signed with bad claims
        raise TokenError("token claims are malformed") from exc


def verify_bound_token(
    token: str,
    proof: str | None,
    trust: TokenTrust,
    *,
    method: str,
    url: str,
    replay_cache: JtiCache,
    now: float | None = None,
) -> LicenseClaims:
    """Check a token and the DPoP proof that comes with it; return the claims.

    This is the check an edge or a channel makes on each request. The token
    must pass :func:`verify_license_token`. The proof must match ``method`` and
    ``url``, carry the token's hash, be new to ``replay_cache`` and be signed
    with the key the token is bound to (``cnf.jkt``).

    Raises
    ------
    TokenError
        If any check fails. The proof is not used up when the token is bad.
    """
    claims = verify_license_token(token, trust.jwks, issuer=trust.issuer, audience=trust.audience)
    if not proof:
        raise TokenError("DPoP proof missing")
    try:
        jkt = verify_proof(
            proof,
            htm=method,
            htu=url,
            replay_cache=replay_cache,
            access_token=token,
            now=now,
        )
    except DPoPError as exc:
        raise TokenError(f"DPoP proof: {exc}") from exc
    if jkt != claims.cnf.jkt:
        raise TokenError("DPoP proof is not from the token's key")
    return claims
