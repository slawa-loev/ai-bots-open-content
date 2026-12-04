"""What an edge or a channel trusts, read from environment variables.

``DABGW_ISSUER``
    The gateway's issuer URL, e.g. ``http://gateway:8000``.
``DABGW_AUDIENCE``
    This server's audience. Every edge and channel uses the network audience
    ``urn:dabgw:network:surf``.
``DABGW_ISSUER_JWKS_URL``
    Where the gateway publishes its signing keys, e.g.
    ``http://gateway:8000/.well-known/jwks.json``. Fetched once at start.
``DABGW_ISSUER_JWKS_FILE``
    A local copy of that key set. Used when no URL is set (tests, offline runs).
"""

import json
import os
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx

from dabgw.spec.tokens import TokenTrust

FETCH_ATTEMPTS = 5
RETRY_DELAY_SECONDS = 1.0


def _require(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"environment variable {name} is not set")
    return value


def _fetch_jwks(url: str, client: httpx.Client, sleep: Callable[[float], None]) -> dict[str, Any]:
    """Fetch the key set, retrying while the gateway starts. Raises RuntimeError."""
    for attempt in range(FETCH_ATTEMPTS):
        if attempt:
            sleep(RETRY_DELAY_SECONDS)
        try:
            response = client.get(url)
        except httpx.HTTPError:
            continue
        if response.status_code == httpx.codes.OK:
            jwks = response.json()
            if not isinstance(jwks, dict) or not isinstance(jwks.get("keys"), list):
                raise RuntimeError(f"{url} is not a JWKS")
            return jwks
    raise RuntimeError(f"cannot load the issuer JWKS from {url}")


def load_trust(
    *, client: httpx.Client | None = None, sleep: Callable[[float], None] = time.sleep
) -> TokenTrust:
    """Build the trust settings from the environment. Raises RuntimeError if one is missing.

    Keys are loaded once. A key rotation at the gateway needs a restart;
    that is enough for the PoC.
    """
    issuer = _require("DABGW_ISSUER")
    audience = _require("DABGW_AUDIENCE")
    url = os.environ.get("DABGW_ISSUER_JWKS_URL")
    path = os.environ.get("DABGW_ISSUER_JWKS_FILE")
    if url:
        jwks = _fetch_jwks(url, client or httpx.Client(timeout=5), sleep)
    elif path:
        jwks = json.loads(Path(path).read_text())
    else:
        raise RuntimeError("set DABGW_ISSUER_JWKS_URL or DABGW_ISSUER_JWKS_FILE")
    return TokenTrust(issuer=issuer, audience=audience, jwks=jwks)
