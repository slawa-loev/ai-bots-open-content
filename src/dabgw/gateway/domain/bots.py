"""Registered bots and the rules for checking them in.

A bot operator checks in with a domain and the URL of a JWKS (its public keys).
The JWKS URL must be on that domain: serving keys there is the PoC's light
proof that the operator controls the domain. Tokens are then bound to one of
those keys (DPoP).
"""

from dataclasses import dataclass
from datetime import datetime
from urllib.parse import urlsplit

ALLOWED_SCHEMES = frozenset({"http", "https"})
"""HTTPS in a real deployment; HTTP is allowed inside the Docker demo network."""


def operator_owns_url(operator_domain: str, url: str) -> bool:
    """Return whether ``url`` is on ``operator_domain`` or one of its subdomains.

    Examples
    --------
    >>> operator_owns_url("example.org", "https://keys.example.org/jwks.json")
    True
    >>> operator_owns_url("example.org", "https://example.org.evil.net/jwks.json")
    False
    """
    domain = operator_domain.strip().lower().rstrip(".")
    parts = urlsplit(url)
    if not domain or parts.scheme not in ALLOWED_SCHEMES or parts.username is not None:
        return False
    host = (parts.hostname or "").rstrip(".")
    return host == domain or host.endswith("." + domain)


@dataclass
class BotRecord:
    """One checked-in bot. ``secret_hash`` is SHA-256 of the client secret."""

    client_id: str
    name: str
    operator_domain: str
    contact: str
    jwks_url: str
    secret_hash: str
    key_thumbprints: frozenset[str]
    registered_at: datetime
    revoked: bool = False
