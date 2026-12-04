"""Serve a harvested snapshot to bots with a licence token.

The channel serves three things per collection:

manifest
    What the channel holds: paths, sizes, checksums and licences. Open, so a
    bot can see what it would get before it checks in.
files
    ``/files/<collection>/...`` paths from the manifest. A bot with a token
    gets them metered for the bot. Anyone else gets them too, counted apart
    for the AI bot their User-Agent declares: there is no bot to bill.
change feed
    The changes after a given ``seq``, for a bot that keeps its copy current
    (scenario S2). Open to any valid token that covers the collection.

Every served file names its origin URL as canonical (``Link: <...>;
rel="canonical"``, built from the manifest's ``origin``). A path the channel
once held and removed (takedown, or gone from the origin) is ``gone`` (410); a
path it never held is ``not_found`` (404).

A token works at the channel when:

- it passes the same checks as at an edge, with the channel's audience
  (``urn:dabgw:network:surf``) and a DPoP proof from the bot's key;
- it also names the provider's edge audience, so a token for one provider
  opens no other provider's files;
- it covers the collection.

Each file served is counted in the ``UsageMeter``, if there is one, for the
usage reports to the gateway: with a token for the bot, without one for the
declared agent. A User-Agent is a claim (demo F2), so the gateway never ties
those counts to a checked-in bot.

The rate limit for anonymous downloads is not here: it lives in the proxy in
front of the channel (``edge/channel/channel.conf``), as rates do at the edge.
Serving them at all is a PoC addition: RSL 1.0 says nothing about a channel's
open lane.

Refusals are ``ServeError`` with the CAP error codes the edge uses (RSL 1.0
section 6), plus ``not_found`` and ``gone``.
"""

from collections.abc import Container
from dataclasses import dataclass
from pathlib import Path

from dabgw.bulk.application.ports import SnapshotStore
from dabgw.bulk.application.usage import UsageMeter
from dabgw.bulk.domain import ChangeFeed, Manifest
from dabgw.crypto.dpop import JtiCache
from dabgw.spec.index import IndexItem
from dabgw.spec.revocations import REVOKED
from dabgw.spec.tokens import (
    LicenseClaims,
    TokenError,
    TokenTrust,
    collection_scope,
    license_token,
    verify_bound_token,
)

FILES_PREFIX = "/files/"


class ServeError(Exception):
    """A refused request: HTTP status, error code and description."""

    def __init__(self, status: int, error: str, description: str) -> None:
        super().__init__(description)
        self.status = status
        self.error = error
        self.description = description


@dataclass(frozen=True)
class BotRequest:
    """The parts of a request the channel checks.

    ``declared_agent`` is the AI bot the User-Agent names, if any. It is read
    only for files served without a token, and counts as a claim.
    """

    method: str
    url: str
    authorization: str | None
    dpop: str | None
    declared_agent: str | None = None


@dataclass(frozen=True)
class ServedFile:
    """A manifest item, where its content is stored and its canonical URL."""

    item: IndexItem
    path: Path
    canonical: str


def _collection_of(path: str) -> str | None:
    """Return the collection of a ``/files/<collection>/<name>`` path, else None.

    Examples
    --------
    >>> _collection_of("/files/open-data/a.csv")
    'open-data'
    >>> _collection_of("/files/a.csv") is None
    True
    """
    if not path.startswith(FILES_PREFIX):
        return None
    collection, slash, name = path[len(FILES_PREFIX) :].partition("/")
    return collection if collection and slash and name else None


def _not_found(what: str) -> ServeError:
    return ServeError(404, "not_found", f"{what} is not in the snapshot")


class SnapshotServer:
    """Answers bot requests from a snapshot store. Holds the replay cache."""

    def __init__(
        self,
        store: SnapshotStore,
        trust: TokenTrust,
        replay_cache: JtiCache,
        meter: UsageMeter | None = None,
        revoked: Container[str] = frozenset(),
    ) -> None:
        self._store = store
        self._trust = trust
        self._replay_cache = replay_cache
        self._meter = meter
        self._revoked = revoked

    def manifest(self, provider: str, collection: str) -> Manifest:
        """Return the collection's manifest. Raises ServeError (404)."""
        manifest = self._store.manifest(provider, collection)
        if manifest is None:
            raise _not_found(f"{provider}/{collection}")
        return manifest

    def changes(
        self, provider: str, collection: str, request: BotRequest, *, since: int = 0
    ) -> ChangeFeed:
        """Return the changes after ``since``. Raises ServeError."""
        self._authorise(provider, collection, request)
        manifest = self.manifest(provider, collection)
        newer = [c for c in self._store.changes(provider, collection) if c.seq > since]
        return ChangeFeed(
            provider=provider, collection=collection, last_seq=manifest.last_seq, changes=newer
        )

    def file(self, provider: str, path: str, request: BotRequest) -> ServedFile:
        """Return the stored file for a manifest ``path``. Raises ServeError.

        With an ``Authorization`` header the token is checked and the file is
        metered for the bot. Without one the file is served and metered for the
        request's declared agent.
        """
        claims = None
        collection = _collection_of(path)
        if collection is None:
            raise _not_found(path)
        if request.authorization is not None:
            claims = self._authorise(provider, collection, request)
        manifest = self._store.manifest(provider, collection)
        items = {item.path: item for item in manifest.items} if manifest else {}
        item = items.get(path)
        if manifest is None or item is None:
            raise self._missing(provider, collection, path)
        if self._meter is not None:
            # Counted when the file is handed out, not when the download ends.
            if claims is None:
                self._meter.record(
                    provider, collection, size=item.size, declared_agent=request.declared_agent
                )
            else:
                self._meter.record(
                    provider,
                    collection,
                    size=item.size,
                    client_id=claims.client_id,
                    token_jti=claims.jti,
                )
        return ServedFile(
            item=item,
            path=self._store.object_path(item.sha256),
            canonical=manifest.origin + item.path,
        )

    def _missing(self, provider: str, collection: str, path: str) -> ServeError:
        """410 for a path the channel removed, else 404."""
        removed = any(
            change.op == "delete" and change.path == path
            for change in self._store.changes(provider, collection)
        )
        if removed:
            return ServeError(410, "gone", f"{path} was removed from the snapshot")
        return _not_found(path)

    def _authorise(self, provider: str, collection: str, request: BotRequest) -> LicenseClaims:
        token = license_token(request.authorization)
        if token is None:
            raise ServeError(401, "invalid_token", "a licence token is required")
        try:
            claims = verify_bound_token(
                token,
                request.dpop,
                self._trust,
                method=request.method,
                url=request.url,
                replay_cache=self._replay_cache,
            )
        except TokenError as exc:
            raise ServeError(401, "invalid_token", str(exc)) from exc
        if claims.sub in self._revoked:
            raise ServeError(401, "invalid_token", REVOKED)
        if collection_scope(provider, collection) not in claims.collections:
            raise ServeError(
                403, "insufficient_scope", f"token does not cover {provider}/{collection}"
            )
        return claims
