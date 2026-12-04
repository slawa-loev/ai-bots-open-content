"""Count what the channel serves and report it to the gateway.

``UsageMeter`` adds up files and bytes per token, and, for files served
without a token, per declared AI bot (the name in the User-Agent, a claim and
not an identity). ``UsageFlusher`` turns the
counts into receipts (``dabgw.spec.receipts``) and sends them. The API flushes
every few seconds and once at shutdown.

When the gateway cannot take a report, the receipts are kept and sent again
with the same IDs, so the gateway counts them once. When it refuses a report,
the receipts are dropped and logged: sending them again would not help.
Receipts still in memory when the process dies are lost; the PoC accepts that.
"""

import logging
import threading
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime

from dabgw.bulk.application.ports import ReportFailed, ReportRejected, UsageReporter
from dabgw.spec.receipts import UsageReceipt

logger = logging.getLogger(__name__)


def _now() -> datetime:
    return datetime.now(UTC)


def _new_id() -> str:
    return str(uuid.uuid4())


@dataclass
class _Count:
    files: int
    size: int
    start: datetime
    end: datetime


class UsageMeter:
    """Counts served files per token, or per declared agent without one. Safe to use from several threads."""

    def __init__(
        self,
        channel_id: str,
        *,
        clock: Callable[[], datetime] = _now,
        new_id: Callable[[], str] = _new_id,
    ) -> None:
        self._channel = channel_id
        self._clock = clock
        self._new_id = new_id
        self._lock = threading.Lock()
        self._counts: dict[tuple[str, str, str | None, str | None, str | None], _Count] = {}
        self._kept: list[UsageReceipt] = []

    def record(
        self,
        provider: str,
        collection: str,
        *,
        size: int,
        client_id: str | None = None,
        token_jti: str | None = None,
        declared_agent: str | None = None,
    ) -> None:
        """Count one served file of ``size`` bytes.

        With a token, give ``client_id`` and ``token_jti``. Without one, give
        the ``declared_agent`` (None if no AI bot is named).
        """
        now = self._clock()
        key = (provider, collection, client_id, token_jti, declared_agent)
        with self._lock:
            count = self._counts.get(key)
            if count is None:
                self._counts[key] = _Count(files=1, size=size, start=now, end=now)
            else:
                count.files += 1
                count.size += size
                count.end = now

    def drain(self) -> list[UsageReceipt]:
        """Return the kept receipts plus one per token or declared agent counted since the last drain."""
        with self._lock:
            counts, self._counts = self._counts, {}
            receipts, self._kept = self._kept, []
        for (provider, collection, client_id, jti, agent), count in counts.items():
            receipts.append(
                UsageReceipt(
                    id=self._new_id(),
                    channel=self._channel,
                    provider=provider,
                    collection=collection,
                    client_id=client_id,
                    token_jti=jti,
                    declared_agent=agent,
                    files_served=count.files,
                    bytes_served=count.size,
                    period_start=count.start,
                    period_end=count.end,
                )
            )
        return receipts

    def keep(self, receipts: list[UsageReceipt]) -> None:
        """Hold receipts for the next drain, after a failed send."""
        with self._lock:
            self._kept = receipts + self._kept


class UsageFlusher:
    """Sends what the meter counted to the gateway."""

    def __init__(self, meter: UsageMeter, reporter: UsageReporter) -> None:
        self._meter = meter
        self._reporter = reporter

    def flush(self) -> int:
        """Send the receipts; return how many the gateway took."""
        receipts = self._meter.drain()
        if not receipts:
            return 0
        try:
            self._reporter.send(receipts)
        except ReportFailed as exc:
            logger.warning("usage report failed, will retry: %s", exc)
            self._meter.keep(receipts)
            return 0
        except ReportRejected as exc:
            logger.error("usage report rejected, %d receipts dropped: %s", len(receipts), exc)
            return 0
        return len(receipts)
