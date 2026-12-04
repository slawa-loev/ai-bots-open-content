"""What the gateway's application layer needs from outside: HTTP."""

from typing import Protocol

from dabgw.crypto.keys import Jwk


class JwksFetchError(Exception):
    """A bot's JWKS could not be fetched or is not a key set."""


class JwksFetcher(Protocol):
    """Fetches a bot operator's published key set."""

    def fetch(self, url: str) -> dict[str, list[Jwk]]:
        """Return the JWKS at ``url``. Raises JwksFetchError."""
        ...
