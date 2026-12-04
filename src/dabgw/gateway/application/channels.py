"""Bulk channels authenticate to the gateway with their ID and a shared secret (HTTP Basic)."""

import hmac
from collections.abc import Mapping

from dabgw.gateway.application.licensing import ClientCredentials


class ChannelAuthenticator:
    """Checks a channel's credentials. ``secrets`` maps channel ID to secret."""

    def __init__(self, secrets: Mapping[str, str]) -> None:
        self._secrets = dict(secrets)

    def authenticate(self, credentials: ClientCredentials | None) -> str | None:
        """Return the channel's ID, or None if the credentials are missing or wrong."""
        if credentials is None:
            return None
        secret = self._secrets.get(credentials.client_id)
        if secret is None or not hmac.compare_digest(credentials.client_secret, secret):
            return None
        return credentials.client_id
