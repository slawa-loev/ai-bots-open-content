"""Fetches bot operators' key sets over HTTP."""

import json

import httpx

from dabgw.crypto.keys import Jwk
from dabgw.gateway.application.ports import JwksFetchError

MAX_JWKS_BYTES = 64 * 1024


class HttpJwksFetcher:
    """Fetches a JWKS with a short timeout, no redirects and a size cap.

    The gateway fetches URLs that bots supply. Check-in only passes URLs on the
    host allowlist (:func:`dabgw.gateway.domain.bots.jwks_url_allowed`); because
    redirects are not followed, a listed host cannot bounce the fetch elsewhere.
    The body is read in chunks and cut off at the cap. The fetch asks for no
    compression and refuses an encoded answer, so a small body cannot expand past the cap.
    """

    def __init__(self, client: httpx.Client | None = None) -> None:
        self._client = client or httpx.Client(timeout=5, follow_redirects=False)

    def fetch(self, url: str) -> dict[str, list[Jwk]]:
        """Return the JWKS at ``url``. Raises JwksFetchError."""
        try:
            with self._client.stream(
                "GET",
                url,
                headers={"Accept": "application/json", "Accept-Encoding": "identity"},
            ) as response:
                if response.status_code != httpx.codes.OK:
                    raise JwksFetchError(f"{url} answered {response.status_code}")
                if response.headers.get("Content-Encoding", "identity") != "identity":
                    raise JwksFetchError(f"{url} is encoded")
                declared = response.headers.get("Content-Length", "0")
                if declared.isdigit() and int(declared) > MAX_JWKS_BYTES:
                    raise JwksFetchError(f"{url} is too large")
                body = b""
                for chunk in response.iter_bytes():  # no decoder runs: encoding is identity
                    body += chunk
                    if len(body) > MAX_JWKS_BYTES:
                        raise JwksFetchError(f"{url} is too large")
        except httpx.HTTPError as exc:
            raise JwksFetchError(f"cannot fetch {url}") from exc
        try:
            jwks = json.loads(body)
        except ValueError as exc:
            raise JwksFetchError(f"{url} is not JSON") from exc
        if not isinstance(jwks, dict) or not isinstance(jwks.get("keys"), list):
            raise JwksFetchError(f"{url} is not a JWKS")
        return {"keys": [key for key in jwks["keys"] if isinstance(key, dict)]}
