"""Gateway settings, read from environment variables.

``DABGW_TERMS_DIR``
    Directory with one YAML terms file per provider, e.g. ``fixtures/terms``.
``DABGW_ISSUER``
    Issuer name in the tokens, e.g. ``http://gateway:8000``.
``DABGW_SIGNING_KEY_FILE``
    PEM file with the token signing key, e.g. ``var/keys/issuer.key.pem``.
``DABGW_SIGNING_KID``
    Key ID the signing key is published under. Default ``issuer-1``.
``DABGW_ADMIN_TOKEN``
    Shared secret for admin endpoints. Unset means admin endpoints are off.
``DABGW_CHANNELS_FILE``
    YAML list of bulk channels for the directory, e.g. ``fixtures/channels.yaml``.
    Unset means no channels.
``DABGW_TOKEN_LIFETIME_SECONDS``
    How long a licence token is valid. Default 14400 (4 hours).
``DABGW_JWKS_ALLOWED_HOSTS``
    Comma-separated hosts (and their subdomains) that check-in may fetch a bot's
    JWKS from. Default ``crawler.example.org``, the demo crawler. IP addresses
    are always refused. This is the SSRF guard; see ``jwks_url_allowed``.
"""

import os
from dataclasses import dataclass
from pathlib import Path

from dabgw.gateway.application.licensing import DEFAULT_TOKEN_LIFETIME_SECONDS
from dabgw.gateway.domain.bots import DEFAULT_JWKS_HOSTS


@dataclass(frozen=True)
class GatewayConfig:
    """Where the gateway finds its inputs."""

    terms_dir: Path
    issuer: str
    signing_key_file: Path
    signing_kid: str = "issuer-1"
    admin_token: str | None = None
    channels_file: Path | None = None
    token_lifetime_seconds: int = DEFAULT_TOKEN_LIFETIME_SECONDS
    jwks_allowed_hosts: frozenset[str] = DEFAULT_JWKS_HOSTS


def _require(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"environment variable {name} is not set")
    return value


def load_config() -> GatewayConfig:
    """Build the config from the environment. Raises RuntimeError if a variable is missing."""
    channels_file = os.environ.get("DABGW_CHANNELS_FILE")
    jwks_hosts = os.environ.get("DABGW_JWKS_ALLOWED_HOSTS")
    return GatewayConfig(
        terms_dir=Path(_require("DABGW_TERMS_DIR")),
        issuer=_require("DABGW_ISSUER"),
        signing_key_file=Path(_require("DABGW_SIGNING_KEY_FILE")),
        signing_kid=os.environ.get("DABGW_SIGNING_KID", "issuer-1"),
        admin_token=os.environ.get("DABGW_ADMIN_TOKEN") or None,
        channels_file=Path(channels_file) if channels_file else None,
        token_lifetime_seconds=int(
            os.environ.get("DABGW_TOKEN_LIFETIME_SECONDS", DEFAULT_TOKEN_LIFETIME_SECONDS)
        ),
        jwks_allowed_hosts=frozenset(
            host.strip().lower() for host in jwks_hosts.split(",") if host.strip()
        )
        if jwks_hosts
        else DEFAULT_JWKS_HOSTS,
    )
