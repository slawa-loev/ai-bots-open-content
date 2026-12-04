"""Fetches bot operators' key sets over HTTP."""

import httpx

from dabgw.crypto.keys import Jwk
from dabgw.gateway.application.ports import JwksFetchError

MAX_JWKS_BYTES = 64 * 1024


class HttpJwksFetcher:
    """Fetches a JWKS with a short timeout, no redirects and a size cap.

    The gateway fetches URLs that bots supply. A real deployment also needs to
    refuse private and internal addresses (SSRF); the PoC runs on a closed
    Docker network and does not.
    """

    def __init__(self, client: httpx.Client | None = None) -> None:
        self._client = client or httpx.Client(timeout=5, follow_redirects=False)

    def fetch(self, url: str) -> dict[str, list[Jwk]]:
        """Return the JWKS at ``url``. Raises JwksFetchError."""
        try:
            response = self._client.get(url, headers={"Accept": "application/json"})
        except httpx.HTTPError as exc:
            raise JwksFetchError(f"cannot fetch {url}") from exc
        if response.status_code != httpx.codes.OK:
            raise JwksFetchError(f"{url} answered {response.status_code}")
        if len(response.content) > MAX_JWKS_BYTES:
            raise JwksFetchError(f"{url} is too large")
        try:
            jwks = response.json()
        except ValueError as exc:
            raise JwksFetchError(f"{url} is not JSON") from exc
        if not isinstance(jwks, dict) or not isinstance(jwks.get("keys"), list):
            raise JwksFetchError(f"{url} is not a JWKS")
        return {"keys": [key for key in jwks["keys"] if isinstance(key, dict)]}
