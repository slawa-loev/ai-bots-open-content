"""The OLP licence server: issue, introspect and (refuse to) unlock.

OLP (RSL 1.0 section 5) has three endpoints under each licence server URL:

``/token``
    A bot asks for a licence token. It authenticates with its client ID and
    secret (HTTP Basic) and names one ``<license>`` it accepts and the ``url`` of
    the ``<content>`` it applies to. The PoC also asks for a DPoP proof made with
    a key from the bot's JWKS, and binds the token to that key (``cnf.jkt``).
``/introspect``
    Any checked-in client asks whether a token is valid and covers a URL.
``/key``
    Hands out keys for encrypted content. The PoC has none, so it refuses.

Each token is recorded in the ledger as ``token.issued``. The first token a bot
gets with one licence under one terms version is also recorded as
``terms.accepted``: asking for the token is how a bot accepts the licence.

When the terms change (``terms``), a licence they withdrew is refused with a
hint to read the RSL document again. A licence they still offer is accepted
under the new terms version without a new read; that is recorded as a new
``terms.accepted`` too.

Errors are ``OlpError`` with an OLP error code and an HTTP status. DPoP errors
use ``invalid_dpop_proof`` from RFC 9449, which OLP does not list.
"""

import hashlib
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, NoReturn

from cryptography.hazmat.primitives.asymmetric import ec
from pydantic import JsonValue

from dabgw.crypto.dpop import DPoPError, JtiCache, verify_proof
from dabgw.crypto.keys import public_jwk
from dabgw.gateway.application.errors import GatewayError
from dabgw.gateway.application.ledger import Ledger
from dabgw.gateway.application.registration import RegistrationService
from dabgw.gateway.domain.bots import BotRecord
from dabgw.gateway.domain.licences import IssuedToken, token_usages
from dabgw.spec.rsl import RslError, license_xml, parse_license
from dabgw.spec.tokens import (
    NETWORK_AUDIENCE,
    Confirmation,
    LicenseClaims,
    TokenError,
    collection_scope,
    issue_license_token,
    verify_license_token,
)
from dabgw.terms.matching import match_collection
from dabgw.terms.models import CollectionTerms, Licence, ProviderTerms
from dabgw.terms.registry import TermsRegistry, terms_version

DEFAULT_TOKEN_LIFETIME_SECONDS = 4 * 60 * 60
GRANT_TYPE = "client_credentials"


class OlpError(GatewayError):
    """An OLP error response: ``error`` code, description and HTTP status."""

    realm = "olp"
    no_store = True

    def __init__(self, error: str, description: str, status: int = 400) -> None:
        super().__init__(status, error, description)


@dataclass(frozen=True)
class ClientCredentials:
    """Client ID and secret from the HTTP Basic header."""

    client_id: str
    client_secret: str


@dataclass(frozen=True)
class TokenRequest:
    """A ``/token`` request. ``None`` means the parameter was not sent.

    ``htu`` is the URL the request was sent to, for checking the DPoP proof.
    """

    grant_type: str | None
    license: str | None
    resource: str | None
    dpop_proof: str | None
    htu: str


@dataclass(frozen=True)
class TokenGrant:
    """A successful ``/token`` answer."""

    access_token: str
    expires_in: int


@dataclass(frozen=True)
class Introspection:
    """An ``/introspect`` answer. ``license`` is set only for active tokens."""

    active: bool
    resource: str
    permitted: bool
    license: str | None = None
    reason: str | None = None


@dataclass(frozen=True)
class Signer:
    """The gateway's token signing key and the issuer name it signs as."""

    key: ec.EllipticCurvePrivateKey
    kid: str
    issuer: str

    def jwks(self) -> dict[str, Any]:
        """The public key set edges and channels check tokens with."""
        return {"keys": [public_jwk(self.key, kid=self.kid)]}


def _required(name: str, value: str | None) -> str:
    if not value:
        raise OlpError("invalid_request", f"{name} is required")
    return value


class LicensingService:
    """Issues and checks licence tokens for every provider in the registry."""

    def __init__(
        self,
        registry: TermsRegistry,
        registration: RegistrationService,
        signer: Signer,
        *,
        ledger: Ledger,
        clock: Callable[[], float] = time.time,
        token_lifetime_seconds: int = DEFAULT_TOKEN_LIFETIME_SECONDS,
    ) -> None:
        self._registry = registry
        self._registration = registration
        self._issued: dict[str, IssuedToken] = {}
        self._signer = signer
        self._ledger = ledger
        self._clock = clock
        self._lifetime = token_lifetime_seconds
        self._replay_cache = JtiCache()

    def issued_token(self, jti: str) -> IssuedToken | None:
        """Return the record of a token this server issued, or None.

        Kept in memory, never pruned: the ledger lacks the licence XML that
        introspection returns, so the ledger cannot stand in for it.
        """
        return self._issued.get(jti)

    def _client(self, credentials: ClientCredentials | None) -> BotRecord:
        bot = None
        if credentials is not None:
            bot = self._registration.authenticate(credentials.client_id, credentials.client_secret)
        if bot is None:
            raise OlpError("invalid_client", "client authentication failed", 401)
        return bot

    def _terms(self, provider: str) -> ProviderTerms:
        try:
            return self._registry.get(provider)
        except KeyError as exc:
            raise OlpError("invalid_request", f"unknown provider {provider}", 404) from exc

    def _bound_key(self, bot: BotRecord, request: TokenRequest) -> str:
        if not request.dpop_proof:
            raise OlpError("invalid_dpop_proof", "DPoP proof is required")
        try:
            jkt = verify_proof(
                request.dpop_proof,
                htm="POST",
                htu=request.htu,
                replay_cache=self._replay_cache,
                now=self._clock(),
            )
        except DPoPError as exc:
            raise OlpError("invalid_dpop_proof", str(exc)) from exc
        if not self._registration.has_key(bot.client_id, jkt):
            raise OlpError("invalid_dpop_proof", "proof key is not registered for this client")
        return jkt

    @staticmethod
    def _collection(terms: ProviderTerms, resource: str) -> CollectionTerms:
        # At /token, resource is the url attribute of a <content> element, as is.
        for collection in terms.collections:
            if collection.url == resource:
                return collection
        raise OlpError("invalid_resource", f"no content with url {resource}")

    def _offered(self, provider: str, collection: CollectionTerms, xml: str) -> Licence:
        try:
            licence = parse_license(xml)
        except RslError as exc:
            raise OlpError("invalid_license", f"license is not valid RSL: {exc}") from exc
        if licence in collection.licences:
            return licence
        if self._withdrawn(provider, collection.id, licence):
            raise OlpError(
                "invalid_license",
                "the terms changed and this license is no longer offered: "
                "read the RSL document again",
            )
        raise OlpError("invalid_license", "license is not offered for this content")

    def _withdrawn(self, provider: str, collection_id: str, licence: Licence) -> bool:
        """Whether an earlier version of the terms offered ``licence`` for the collection."""
        for terms in self._registry.history(provider)[:-1]:
            earlier = next((c for c in terms.collections if c.id == collection_id), None)
            if earlier is not None and licence in earlier.licences:
                return True
        return False

    def issue(
        self, provider: str, credentials: ClientCredentials | None, request: TokenRequest
    ) -> TokenGrant:
        """Handle ``/token``. Raises OlpError."""
        bot = self._client(credentials)
        terms = self._terms(provider)
        if _required("grant_type", request.grant_type) != GRANT_TYPE:
            raise OlpError("unsupported_grant_type", f"grant_type must be {GRANT_TYPE}")
        license_param = _required("license", request.license)
        resource = _required("resource", request.resource)
        jkt = self._bound_key(bot, request)
        collection = self._collection(terms, resource)
        licence = self._offered(provider, collection, license_param)
        now = int(self._clock())
        claims = LicenseClaims(
            iss=self._signer.issuer,
            sub=bot.client_id,
            client_id=bot.client_id,
            aud=[NETWORK_AUDIENCE],
            iat=now,
            exp=now + self._lifetime,
            jti=str(uuid.uuid4()),
            collections=[collection_scope(provider, collection.id)],
            usages=token_usages(licence),
            terms_version=terms_version(terms),
            cnf=Confirmation(jkt=jkt),
        )
        xml = license_xml(licence)
        self._issued[claims.jti] = IssuedToken(
            jti=claims.jti,
            provider=provider,
            client_id=bot.client_id,
            collection_id=collection.id,
            license_xml=xml,
        )
        self._record(provider, collection.id, claims, xml)
        token = issue_license_token(claims, self._signer.key, kid=self._signer.kid)
        return TokenGrant(access_token=token, expires_in=self._lifetime)

    def _record(self, provider: str, collection_id: str, claims: LicenseClaims, xml: str) -> None:
        """Record the token, and the acceptance if this licence and terms are new to the bot."""
        accepted: dict[str, JsonValue] = {
            "collection": collection_id,
            "terms_version": claims.terms_version,
            "license_hash": "sha256:" + hashlib.sha256(xml.encode()).hexdigest(),
        }
        if not self._ledger.find(
            "terms.accepted", provider=provider, client_id=claims.client_id, **accepted
        ):
            self._ledger.record(
                "terms.accepted",
                provider=provider,
                client_id=claims.client_id,
                data={**accepted, "usages": list(claims.usages)},
            )
        self._ledger.record(
            "token.issued",
            provider=provider,
            client_id=claims.client_id,
            data={
                "jti": claims.jti,
                "collection": collection_id,
                "exp": claims.exp,
            },
        )

    def introspect(
        self,
        provider: str,
        credentials: ClientCredentials | None,
        token: str | None,
        resource: str | None,
    ) -> Introspection:
        """Handle ``/introspect``. Raises OlpError for bad requests only.

        A token that fails a check gives ``active: false`` with a reason, as in
        RFC 7662, instead of an error.
        """
        self._client(credentials)
        terms = self._terms(provider)
        token = _required("token", token)
        resource = _required("resource", resource)
        try:
            claims = verify_license_token(
                token,
                self._signer.jwks(),
                issuer=self._signer.issuer,
                audience=NETWORK_AUDIENCE,
            )
        except TokenError as exc:
            return Introspection(active=False, resource=resource, permitted=False, reason=str(exc))
        record = self.issued_token(claims.jti)
        if record is None or record.provider != provider:
            return Introspection(
                active=False, resource=resource, permitted=False, reason="unknown token"
            )
        reason = None
        collection = match_collection(terms, resource)
        if (
            collection is None
            or collection_scope(provider, collection.id) not in claims.collections
        ):
            reason = "resource is not covered by this licence"
        elif claims.terms_version != terms_version(terms):
            reason = "terms changed since the token was issued"
        return Introspection(
            active=True,
            resource=resource,
            permitted=reason is None,
            license=record.license_xml,
            reason=reason,
        )

    def key(self, provider: str, credentials: ClientCredentials | None) -> NoReturn:
        """Handle ``/key``. Always raises OlpError: the PoC has no encrypted content."""
        self._client(credentials)
        self._terms(provider)
        raise OlpError("invalid_request", "no content of this provider is encrypted")
