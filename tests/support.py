"""Builders and constants shared by the tests.

Plain functions and classes, importable as ``support`` (``tests`` is on pytest's
``pythonpath``). Fixtures stay in the ``conftest.py`` files next to their tests.
"""

import base64
import time
from typing import Any

from cryptography.hazmat.primitives.asymmetric import ec

from dabgw.crypto.keys import jwk_thumbprint, public_jwk
from dabgw.gateway.application.ports import JwksFetchError
from dabgw.spec.tokens import NETWORK_AUDIENCE, Confirmation, LicenseClaims

ISSUER = "http://gateway:8000"
PROVIDER = "toy-repo"
JWKS_URL = "http://crawler.example.org/jwks.json"


def basic_auth(user: str, secret: str) -> str:
    """The value of an HTTP Basic ``Authorization`` header."""
    return "Basic " + base64.b64encode(f"{user}:{secret}".encode()).decode()


def bot_confirmation(bot_key: ec.EllipticCurvePrivateKey) -> Confirmation:
    """The ``cnf`` claim that binds a token to ``bot_key``."""
    return Confirmation(jkt=jwk_thumbprint(public_jwk(bot_key, kid="")))


def license_claims(**overrides: Any) -> LicenseClaims:
    """Licence claims for a valid token; keyword arguments override fields."""
    now = int(time.time())
    fields: dict[str, Any] = {
        "iss": ISSUER,
        "sub": "bot-123",
        "client_id": "bot-123",
        "aud": [NETWORK_AUDIENCE],
        "iat": now,
        "exp": now + 300,
        "jti": "tok-1",
        "collections": ["toy-repo/open-data"],
        "usages": ["ai-train"],
        "terms_version": "sha256:abc",
        "cnf": Confirmation(jkt="thumbprint"),
    }
    fields.update(overrides)
    return LicenseClaims(**fields)


class FakeJwksFetcher:
    """Stands in for the bot operator's web server (a system boundary).

    Serves ``keys`` for any URL, or the key sets in ``key_sets`` for the URLs
    they are keyed by. Any other URL raises ``JwksFetchError``.
    """

    def __init__(self, keys: list[dict[str, Any]] | None = None) -> None:
        self.keys = keys
        self.key_sets: dict[str, dict[str, Any]] = {}
        self.calls = 0

    def fetch(self, url: str) -> dict[str, Any]:
        self.calls += 1
        if url in self.key_sets:
            return self.key_sets[url]
        if self.keys is None:
            raise JwksFetchError(f"cannot fetch {url}")
        return {"keys": self.keys}
