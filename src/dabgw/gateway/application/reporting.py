"""Usage reports from bulk channels.

A channel reports what it served (``POST /reports``). The gateway accepts a
report only if every receipt in it holds up:

- the channel's ID and secret are right (else 401 ``invalid_client``);
- each receipt names that channel;
- each receipt with a token names a token this gateway issued, for the same
  bot, provider and collection.

A receipt without a token counts files served to whoever asked, grouped by the
AI bot the User-Agent declared. No token ties it to a collection, so it must
name one the directory lists the channel for. The declared bot is a claim, so
the gateway records it as
``usage.unverified`` with no bot, and reports it apart from checked-in bots
(``without_token`` in ``GET /reports``, a ``without_token`` line in statements).

Otherwise it refuses the whole report (400 ``invalid_request``) and stores
nothing, so a channel cannot report usage for tokens that never existed.
Each new receipt with a token is recorded in the ledger as ``usage.reported``; the totals
are summed from those entries, and a receipt the ledger already holds (same
channel and ID) is counted once.
"""

from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from typing import cast

from dabgw.gateway.application.channels import ChannelAuthenticator
from dabgw.gateway.application.errors import GatewayError
from dabgw.gateway.application.ledger import Ledger
from dabgw.gateway.application.licensing import ClientCredentials
from dabgw.gateway.domain.licences import IssuedToken
from dabgw.spec.receipts import UnverifiedUsageTotal, UsageReceipt, UsageReport, UsageTotal


class ReportError(GatewayError):
    """A refused report."""

    realm = "reports"


@dataclass(frozen=True)
class ReportOutcome:
    """How many receipts of a report were new, and how many seen before."""

    accepted: int
    duplicates: int


class ReportingService:
    """Checks and keeps usage receipts from the channels ``channels`` can authenticate."""

    def __init__(
        self,
        channels: ChannelAuthenticator,
        issued_token: Callable[[str], IssuedToken | None],
        *,
        serves: Callable[[str, str, str], bool],
        ledger: Ledger,
    ) -> None:
        """``serves(channel, provider, collection)`` says if the directory lists the channel for it."""
        self._channels = channels
        self._issued_token = issued_token
        self._serves = serves
        self._ledger = ledger

    def _channel(self, credentials: ClientCredentials | None) -> str:
        channel = self._channels.authenticate(credentials)
        if channel is None:
            raise ReportError(401, "invalid_client", "channel authentication failed")
        return channel

    def _problem(self, channel: str, receipt: UsageReceipt) -> str | None:
        if receipt.channel != channel:
            return f"is from channel {receipt.channel}"
        if receipt.token_jti is None:
            if not self._serves(channel, receipt.provider, receipt.collection):
                return f"names a collection channel {channel} does not serve"
            return None
        token = self._issued_token(receipt.token_jti)
        if token is None:
            return "names an unknown token"
        if (token.provider, token.collection_id, token.client_id) != (
            receipt.provider,
            receipt.collection,
            receipt.client_id,
        ):
            return "does not match its token"
        return None

    def accept(self, credentials: ClientCredentials | None, report: UsageReport) -> ReportOutcome:
        """Check and store a report. Raises ReportError."""
        channel = self._channel(credentials)
        for receipt in report.receipts:
            problem = self._problem(channel, receipt)
            if problem is not None:
                raise ReportError(400, "invalid_request", f"receipt {receipt.id} {problem}")
        new = 0
        for receipt in report.receipts:
            if not self._ledger.find(
                self._kind(receipt), channel=receipt.channel, receipt=receipt.id
            ):
                new += 1
                self._record(receipt)
        return ReportOutcome(accepted=new, duplicates=len(report.receipts) - new)

    @staticmethod
    def _kind(receipt: UsageReceipt) -> str:
        return "usage.reported" if receipt.token_jti is not None else "usage.unverified"

    def _record(self, receipt: UsageReceipt) -> None:
        if receipt.token_jti is None:
            self._ledger.record(
                "usage.unverified",
                provider=receipt.provider,
                data={
                    "channel": receipt.channel,
                    "receipt": receipt.id,
                    "collection": receipt.collection,
                    "declared_agent": receipt.declared_agent,
                    "files": receipt.files_served,
                    "bytes": receipt.bytes_served,
                    "period_start": receipt.period_start.isoformat(),
                    "period_end": receipt.period_end.isoformat(),
                },
            )
            return
        self._ledger.record(
            "usage.reported",
            provider=receipt.provider,
            client_id=receipt.client_id,
            data={
                "channel": receipt.channel,
                "receipt": receipt.id,
                "collection": receipt.collection,
                "token_jti": receipt.token_jti,
                "files": receipt.files_served,
                "bytes": receipt.bytes_served,
                "period_start": receipt.period_start.isoformat(),
                "period_end": receipt.period_end.isoformat(),
            },
        )

    def totals(self) -> list[UsageTotal]:
        """Sum the ``usage.reported`` ledger entries per provider, collection, channel and bot, in that order."""
        sums: dict[tuple[str, str, str, str], list[int]] = defaultdict(lambda: [0, 0, 0])
        for entry in self._ledger.find("usage.reported"):
            key = (
                str(entry.provider),
                str(entry.data["collection"]),
                str(entry.data["channel"]),
                str(entry.client_id),
            )
            sums[key][0] += cast(int, entry.data["files"])
            sums[key][1] += cast(int, entry.data["bytes"])
            sums[key][2] += 1
        return [
            UsageTotal(
                provider=provider,
                collection=collection,
                channel=channel,
                client_id=client_id,
                files_served=files,
                bytes_served=size,
                receipts=count,
            )
            for (provider, collection, channel, client_id), (files, size, count) in sorted(
                sums.items()
            )
        ]

    def totals_without_token(self) -> list[UnverifiedUsageTotal]:
        """Sum the ``usage.unverified`` entries per provider, collection, channel and declared agent."""
        sums: dict[tuple[str, str, str, str], list[int]] = defaultdict(lambda: [0, 0, 0])
        for entry in self._ledger.find("usage.unverified"):
            key = (
                str(entry.provider),
                str(entry.data["collection"]),
                str(entry.data["channel"]),
                str(entry.data["declared_agent"] or ""),
            )
            sums[key][0] += cast(int, entry.data["files"])
            sums[key][1] += cast(int, entry.data["bytes"])
            sums[key][2] += 1
        return [
            UnverifiedUsageTotal(
                provider=provider,
                collection=collection,
                channel=channel,
                declared_agent=agent or None,
                files_served=files,
                bytes_served=size,
                receipts=count,
            )
            for (provider, collection, channel, agent), (files, size, count) in sorted(sums.items())
        ]
