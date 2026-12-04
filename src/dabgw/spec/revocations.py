"""The revocation list: ``GET /revocations`` at the gateway (failure demo F4).

An admin revokes a bot at the gateway. From then on the gateway issues it no
tokens. But edges and channels check tokens offline, so a token issued before
the revocation still works there until it expires (five minutes), unless they
learn of the revocation sooner. They do that by polling this list.

The delay between a revocation and the refusal at an edge is therefore the
shorter of the token's remaining lifetime and the poll interval. That is the
point of F4.

Settings for an edge or a channel:

``DABGW_REVOCATIONS_URL``
    The gateway's list, e.g. ``http://gateway:8000/revocations``. Unset means
    the server never polls and revokes nothing.
``DABGW_REVOCATIONS_INTERVAL_SECONDS``
    Seconds between polls. Default 30.
"""

import logging
import os
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime

import httpx
from pydantic import BaseModel, ConfigDict, ValidationError

logger = logging.getLogger(__name__)

POLL_INTERVAL_SECONDS = 30.0

REVOKED = "the bot's access was revoked"
"""The ``error_description`` an edge or a channel gives for a revoked bot's token."""


class RevokedBot(BaseModel):
    """One revoked bot: its client ID, when, and why."""

    model_config = ConfigDict(frozen=True)

    client_id: str
    at: datetime
    reason: str = ""


class RevocationList(BaseModel):
    """The body of ``GET /revocations``: every revoked bot, oldest first."""

    model_config = ConfigDict(frozen=True)

    revoked: list[RevokedBot] = []


class Revocations:
    """The revoked client IDs as last fetched. ``client_id in revocations`` checks one.

    Without a URL nothing is ever revoked. A failed fetch keeps the last list,
    so a gateway outage does not lift revocations.
    """

    def __init__(
        self,
        url: str | None = None,
        *,
        client: httpx.Client | None = None,
        interval: float = POLL_INTERVAL_SECONDS,
    ) -> None:
        self.url = url
        self.interval = interval
        self._client = client or httpx.Client(timeout=5)
        self._revoked: frozenset[str] = frozenset()

    @classmethod
    def from_environment(cls, client: httpx.Client | None = None) -> "Revocations":
        """Build from the settings above and fetch the list once."""
        revocations = cls(
            os.environ.get("DABGW_REVOCATIONS_URL") or None,
            client=client,
            interval=float(
                os.environ.get("DABGW_REVOCATIONS_INTERVAL_SECONDS", POLL_INTERVAL_SECONDS)
            ),
        )
        revocations.refresh()
        return revocations

    def __contains__(self, client_id: object) -> bool:
        return client_id in self._revoked

    def refresh(self) -> bool:
        """Fetch the list. Return whether that worked; on failure keep the last list."""
        if self.url is None:
            return False
        try:
            response = self._client.get(self.url)
            response.raise_for_status()
            fetched = RevocationList.model_validate_json(response.content)
        except (httpx.HTTPError, ValidationError) as exc:
            logger.warning("cannot fetch the revocation list from %s: %s", self.url, exc)
            return False
        self._revoked = frozenset(bot.client_id for bot in fetched.revoked)
        return True

    def poll(self, stop: threading.Event) -> None:
        """Refresh every ``interval`` seconds until ``stop`` is set."""
        while not stop.wait(self.interval):
            self.refresh()

    @contextmanager
    def polling(self) -> Iterator[None]:
        """Poll in a background thread while the block runs. Does nothing without a URL."""
        if self.url is None:
            yield
            return
        stop = threading.Event()
        thread = threading.Thread(target=self.poll, args=(stop,), daemon=True)
        thread.start()
        try:
            yield
        finally:
            stop.set()
            thread.join()
