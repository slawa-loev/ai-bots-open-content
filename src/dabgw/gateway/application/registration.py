"""Bot check-in, client authentication and key lookup.

Check-in is free and immediate (principle P1): a bot gets a client ID and secret
as soon as its JWKS is reachable on its operator's domain. The secret
authenticates the bot at ``/token`` (OLP uses HTTP Basic); the keys in its JWKS
are the only keys tokens can be bound to.

``/register`` is the PoC's own endpoint: OLP leaves registration out of scope.

An admin can revoke a bot (failure demo F4). A revoked bot cannot authenticate,
so it gets no new tokens. The revocations are ``bot.revoked`` ledger entries;
edges and channels poll them as a list (:mod:`dabgw.spec.revocations`).
"""

import hashlib
import hmac
import secrets
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime

from dabgw.crypto.keys import Jwk, jwk_thumbprint
from dabgw.gateway.application.ledger import Ledger
from dabgw.gateway.application.ports import JwksFetcher, JwksFetchError
from dabgw.gateway.domain.bots import (
    DEFAULT_JWKS_HOSTS,
    BotRecord,
    jwks_url_allowed,
    operator_owns_url,
)
from dabgw.spec.revocations import RevokedBot


class RegistrationError(Exception):
    """A check-in request or bot change is refused."""


@dataclass(frozen=True)
class RegistrationRequest:
    """What a bot operator sends to ``/register``."""

    name: str
    operator_domain: str
    contact: str
    jwks_url: str


@dataclass(frozen=True)
class Registration:
    """What ``/register`` returns. The secret is shown once and stored only as a hash."""

    client_id: str
    client_secret: str
    key_thumbprints: list[str]


def _hash_secret(secret: str) -> str:
    # A random 256-bit secret needs no slow hash; SHA-256 keeps it out of memory dumps.
    return hashlib.sha256(secret.encode()).hexdigest()


def _thumbprints(keys: list[Jwk]) -> frozenset[str]:
    """Thumbprints of the EC P-256 keys in a key set; other keys are ignored."""
    return frozenset(
        jwk_thumbprint(key) for key in keys if key.get("kty") == "EC" and key.get("crv") == "P-256"
    )


class RegistrationService:
    """Checks bots in and answers questions about them.

    Bots live in a dict, lost on restart. Records are replaced, never changed in place.
    """

    def __init__(
        self,
        fetcher: JwksFetcher,
        *,
        ledger: Ledger,
        allowed_jwks_hosts: frozenset[str] = DEFAULT_JWKS_HOSTS,
        clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        self._allowed_jwks_hosts = allowed_jwks_hosts
        self._bots: dict[str, BotRecord] = {}
        self._fetcher = fetcher
        self._ledger = ledger
        self._clock = clock

    def register(self, request: RegistrationRequest) -> Registration:
        """Check a bot in. Raises RegistrationError with the reason."""
        for name in ("name", "contact"):
            if not getattr(request, name).strip():
                raise RegistrationError(f"{name} must not be blank")
        if not jwks_url_allowed(request.jwks_url, self._allowed_jwks_hosts):
            raise RegistrationError("jwks_url host is not allowed")
        if not operator_owns_url(request.operator_domain, request.jwks_url):
            raise RegistrationError("jwks_url must be on the operator domain")
        thumbprints = self._fetch_thumbprints(request.jwks_url)
        if not thumbprints:
            raise RegistrationError("JWKS holds no EC P-256 signing key")
        secret = secrets.token_urlsafe(32)
        bot = BotRecord(
            client_id=f"bot-{secrets.token_hex(8)}",
            name=request.name.strip(),
            operator_domain=request.operator_domain.strip().lower(),
            contact=request.contact.strip(),
            jwks_url=request.jwks_url,
            secret_hash=_hash_secret(secret),
            key_thumbprints=thumbprints,
            registered_at=self._clock(),
        )
        self._bots[bot.client_id] = bot
        self._ledger.record(
            "bot.registered",
            client_id=bot.client_id,
            data={
                "name": bot.name,
                "operator_domain": bot.operator_domain,
                "jwks_url": bot.jwks_url,
            },
        )
        return Registration(bot.client_id, secret, sorted(thumbprints))

    def _fetch_thumbprints(self, url: str) -> frozenset[str]:
        try:
            return _thumbprints(self._fetcher.fetch(url)["keys"])
        except JwksFetchError as exc:
            raise RegistrationError(str(exc)) from exc

    def authenticate(self, client_id: str, client_secret: str) -> BotRecord | None:
        """Return the bot if the secret is right and the bot is not revoked."""
        bot = self._bots.get(client_id)
        candidate = _hash_secret(client_secret)
        if bot is None or not hmac.compare_digest(candidate, bot.secret_hash):
            return None
        return None if bot.revoked else bot

    def has_key(self, client_id: str, thumbprint: str) -> bool:
        """Return whether the key with ``thumbprint`` is in the bot's JWKS.

        An unknown thumbprint triggers one fresh fetch, so operators can rotate
        keys without checking in again.
        """
        bot = self._bots.get(client_id)
        if bot is None:
            return False
        if thumbprint in bot.key_thumbprints:
            return True
        try:
            fresh = self._fetch_thumbprints(bot.jwks_url)
        except RegistrationError:
            return False
        self._bots[client_id] = replace(bot, key_thumbprints=fresh)
        return thumbprint in fresh

    def revoke(self, client_id: str, *, reason: str = "") -> RevokedBot:
        """Revoke a bot (an admin action). Raises RegistrationError.

        Revoking a bot again returns the first revocation.
        """
        bot = self._bots.get(client_id)
        if bot is None:
            raise RegistrationError(f"unknown bot {client_id}")
        if not bot.revoked:
            self._bots[client_id] = replace(bot, revoked=True)
            self._ledger.record("bot.revoked", client_id=client_id, data={"reason": reason})
        return next(r for r in self.revocations() if r.client_id == client_id)

    def revocations(self) -> list[RevokedBot]:
        """Return every revoked bot, oldest first."""
        return [
            RevokedBot(client_id=str(e.client_id), at=e.at, reason=str(e.data["reason"]))
            for e in self._ledger.find("bot.revoked")
        ]
