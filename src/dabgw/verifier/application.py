"""Lane decision for one request at the repository edge.

nginx asks the verifier about every request (``auth_request``). The verifier
answers with a lane:

``default``
    No licence token. The request goes to the lane that the repository's edge
    rule (allow, throttle or block) governs.
``token``
    A valid licence token with a DPoP proof from the key the token is bound to.
    The request goes to the token lane.

A token that fails a check, or belongs to a revoked bot, gives 401; a token that does not cover the requested
collection gives 403. Both follow RSL 1.0's CAP (section 6): the 401 carries
``WWW-Authenticate: License error=...``. The DPoP proof header is a PoC
extension (doc 10, "What the RSL 1.0 spec fixes").
"""

from collections.abc import Container
from dataclasses import dataclass
from typing import Literal
from urllib.parse import urlsplit

from dabgw.crypto.dpop import JtiCache
from dabgw.spec.revocations import REVOKED
from dabgw.spec.tokens import (
    TokenError,
    TokenTrust,
    collection_scope,
    license_challenge,
    license_token,
    verify_bound_token,
)

FILES_PREFIX = "/files/"

Lane = Literal["default", "token"]


VerifierConfig = TokenTrust
"""What the verifier trusts: the gateway (issuer), its keys and this edge's audience."""


@dataclass(frozen=True)
class EdgeRequest:
    """The parts of the original request that the decision needs."""

    method: str
    url: str
    authorization: str | None
    dpop: str | None


@dataclass(frozen=True)
class Decision:
    """The verifier's answer. ``lane`` is set only when ``status`` is 200."""

    status: int
    lane: Lane | None
    bot_id: str | None = None
    error: str | None = None
    description: str = ""

    def www_authenticate(self) -> str:
        """Return the CAP challenge for a refused request.

        Examples
        --------
        >>> Decision(401, None, error="invalid_token", description="expired").www_authenticate()
        'License error="invalid_token", error_description="expired"'
        """
        return license_challenge(str(self.error), self.description)


DEFAULT_LANE = Decision(status=200, lane="default")


def _refuse(status: int, error: str, description: str) -> Decision:
    return Decision(status=status, lane=None, error=error, description=description)


def _collection(url: str) -> str | None:
    """Return the collection ID of a ``/files/<collection>/...`` URL, else None.

    Examples
    --------
    >>> _collection("http://origin/files/open-data/a.csv")
    'open-data'
    >>> _collection("http://origin/robots.txt") is None
    True
    """
    path = urlsplit(url).path
    if not path.startswith(FILES_PREFIX):
        return None
    return path[len(FILES_PREFIX) :].split("/", 1)[0] or None


class Verifier:
    """Decides lanes. Holds the replay cache, so use one instance per process.

    ``revoked`` holds the client IDs of revoked bots, as last polled
    (:class:`dabgw.spec.revocations.Revocations`).
    """

    def __init__(
        self,
        config: VerifierConfig,
        provider: str,
        replay_cache: JtiCache,
        revoked: Container[str] = frozenset(),
    ) -> None:
        self._config = config
        self._provider = provider
        self._replay_cache = replay_cache
        self._revoked = revoked

    def decide(self, request: EdgeRequest, now: float | None = None) -> Decision:
        """Return the lane for ``request``, or a 401/403 refusal."""
        token = license_token(request.authorization)
        if token is None:
            return DEFAULT_LANE
        try:
            claims = verify_bound_token(
                token,
                request.dpop,
                self._config,
                method=request.method,
                url=request.url,
                replay_cache=self._replay_cache,
                now=now,
            )
        except TokenError as exc:
            return _refuse(401, "invalid_token", str(exc))
        if claims.sub in self._revoked:
            return _refuse(401, "invalid_token", REVOKED)
        collection = _collection(request.url)
        if (
            collection is not None
            and collection_scope(self._provider, collection) not in claims.collections
        ):
            return _refuse(403, "insufficient_scope", f"token does not cover {collection}")
        return Decision(status=200, lane="token", bot_id=claims.sub)
