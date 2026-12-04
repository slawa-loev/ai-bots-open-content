"""Takedowns: a provider removes an item, and every bulk channel confirms its copy is gone.

Failure demo F5. The provider's administrator asks for a takedown of one item
(``POST /admin/providers/{provider}/takedowns``). Channels poll the feed
(``GET /takedowns``), remove the item and confirm
(``POST /takedowns/{id}/confirmations``, HTTP Basic with the channel's ID and
secret).

The ledger is the only store: requests are ``takedown.requested`` entries and
confirmations ``takedown.confirmed`` entries. The delay a confirmation shows is
the time between the two entries.

The gateway does not remove the item from the origin. That is the provider's
job; the takedown is its request to the copies.
"""

import posixpath
import secrets
from dataclasses import dataclass

from dabgw.gateway.application.channels import ChannelAuthenticator
from dabgw.gateway.application.errors import GatewayError
from dabgw.gateway.application.ledger import Ledger
from dabgw.gateway.application.licensing import ClientCredentials
from dabgw.spec.ledger import LedgerEntry
from dabgw.spec.takedowns import Takedown, TakedownConfirmation
from dabgw.terms.registry import TermsRegistry


class TakedownError(GatewayError):
    """A refused takedown request or confirmation."""

    realm = "takedowns"


@dataclass(frozen=True)
class TakedownRequest:
    """What the provider asks to take down, and why."""

    collection: str
    path: str
    reason: str = ""


def _takedown(seq: int, entry: LedgerEntry, confirmations: list[LedgerEntry]) -> Takedown:
    data = entry.data
    return Takedown(
        seq=seq,
        id=str(data["takedown"]),
        provider=str(entry.provider),
        collection=str(data["collection"]),
        path=str(data["path"]),
        reason=str(data["reason"]),
        at=entry.at,
        confirmations=[
            TakedownConfirmation(
                channel=str(confirmed.data["channel"]),
                at=confirmed.at,
                seconds=(confirmed.at - entry.at).total_seconds(),
            )
            for confirmed in confirmations
        ],
    )


class TakedownService:
    """Records takedowns and their confirmations in the ledger."""

    def __init__(
        self, registry: TermsRegistry, channels: ChannelAuthenticator, ledger: Ledger
    ) -> None:
        self._registry = registry
        self._channels = channels
        self._ledger = ledger

    def _check(self, provider: str, request: TakedownRequest) -> None:
        try:
            collection = self._registry.get(provider).collection(request.collection)
        except KeyError as exc:
            raise TakedownError(
                404, "invalid_request", f"unknown provider or collection: {exc}"
            ) from exc
        path = request.path
        if (
            not path.startswith(collection.url)
            or path == collection.url
            or posixpath.normpath(path) != path
        ):
            raise TakedownError(
                400, "invalid_request", f"{path} is not an item of collection {collection.id}"
            )

    def request(self, provider: str, request: TakedownRequest) -> tuple[Takedown, bool]:
        """Record a takedown. Return it, and whether it is new.

        Asking again for the same item returns the first takedown.
        """
        self._check(provider, request)
        for takedown in self.feed():
            if (takedown.provider, takedown.path) == (provider, request.path):
                return takedown, False
        self._ledger.record(
            "takedown.requested",
            provider=provider,
            data={
                "takedown": "td-" + secrets.token_hex(4),
                "collection": request.collection,
                "path": request.path,
                "reason": request.reason,
            },
        )
        return self.feed()[-1], True

    def confirm(
        self, takedown_id: str, credentials: ClientCredentials | None
    ) -> tuple[TakedownConfirmation, bool]:
        """Record that a channel no longer serves the item. Return it, and whether it is new."""
        channel = self._channels.authenticate(credentials)
        if channel is None:
            raise TakedownError(401, "invalid_client", "channel authentication failed")
        takedown = next((t for t in self.feed() if t.id == takedown_id), None)
        if takedown is None:
            raise TakedownError(404, "invalid_request", f"unknown takedown {takedown_id}")
        for confirmation in takedown.confirmations:
            if confirmation.channel == channel:
                return confirmation, False
        self._ledger.record(
            "takedown.confirmed",
            provider=takedown.provider,
            data={"takedown": takedown_id, "channel": channel},
        )
        [*_, confirmation] = self.feed(takedown.seq - 1)[0].confirmations
        return confirmation, True

    def feed(self, since: int = 0) -> list[Takedown]:
        """The takedowns after ``since``, oldest first, each with its confirmations."""
        confirmed = self._ledger.find("takedown.confirmed")
        return [
            _takedown(
                seq, entry, [c for c in confirmed if c.data["takedown"] == entry.data["takedown"]]
            )
            for seq, entry in enumerate(self._ledger.find("takedown.requested"), start=1)
            if seq > since
        ]
