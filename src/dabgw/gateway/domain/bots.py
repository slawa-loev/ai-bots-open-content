"""Registered bots and the rules for checking them in.

A bot operator checks in with a domain and the URL of a JWKS (its public keys).
The JWKS URL must be on that domain: serving keys there is the PoC's light
proof that the operator controls the domain. Tokens are then bound to one of
those keys (DPoP).
"""

from dataclasses import dataclass
from datetime import datetime
from ipaddress import ip_address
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


DEFAULT_JWKS_HOSTS = frozenset({"crawler.example.org"})
"""The demo crawler's JWKS host, the only one the Docker stack fetches from."""


def jwks_url_allowed(url: str, allowed_hosts: frozenset[str]) -> bool:
    """Return whether the gateway may fetch ``url`` (SSRF guard for check-in).

    The URL must be http(s), carry no credentials and name a host on
    ``allowed_hosts`` (a listed host or a subdomain of one). IP addresses are
    always refused, even if listed, so loopback, link-local and cloud metadata
    addresses (169.254.169.254, ::1) cannot be reached.

    PoC deviations: HTTP is allowed (the Docker network has no TLS), and the
    guard is an allowlist of names, not a block on private address ranges: the
    demo hosts are private names on a Docker network. It checks the name, not
    what it resolves to, so DNS rebinding of an allowed name is not covered.

    Examples
    --------
    >>> hosts = frozenset({"example.org"})
    >>> jwks_url_allowed("https://keys.example.org/jwks.json", hosts)
    True
    >>> jwks_url_allowed("http://169.254.169.254/latest/meta-data/", hosts)
    False
    """
    try:
        parts = urlsplit(url)
        host = (parts.hostname or "").rstrip(".")
    except ValueError:
        return False
    if (
        parts.scheme not in ALLOWED_SCHEMES
        or parts.username is not None
        or parts.password is not None
    ):
        return False
    try:
        ip_address(host)
    except ValueError:
        return any(host == h or host.endswith("." + h) for h in allowed_hosts)
    return False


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
