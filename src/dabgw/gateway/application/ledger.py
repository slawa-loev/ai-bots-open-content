"""The ledger: append-only, hash-chained evidence of what the gateway did.

The other services call :meth:`Ledger.record` when something worth keeping
happens (doc 09, principle P9). The format and the chain check are in
:mod:`dabgw.spec.ledger`, so readers can check the chain without this code.
"""

import threading
from collections.abc import Callable
from datetime import UTC, datetime

from pydantic import JsonValue

from dabgw.spec.ledger import LedgerEntry, chain


class Ledger:
    """Appends entries to a list, one at a time, each linked to the one before.

    The list is in memory and lost on restart; a pilot would keep it in a database.
    """

    def __init__(self, clock: Callable[[], datetime] = lambda: datetime.now(UTC)) -> None:
        self._entries: list[LedgerEntry] = []
        self._clock = clock
        # Linking needs the last entry; two threads must not read the same one.
        self._lock = threading.Lock()

    def record(
        self,
        kind: str,
        *,
        provider: str | None = None,
        client_id: str | None = None,
        data: dict[str, JsonValue] | None = None,
    ) -> LedgerEntry:
        """Append one entry and return it."""
        with self._lock:
            entry = chain(
                self.head(),
                kind=kind,
                at=self._clock(),
                provider=provider,
                client_id=client_id,
                data=data,
            )
            self._entries.append(entry)
        return entry

    def entries(self, since: int = 0) -> list[LedgerEntry]:
        """Return the entries after ``since``, oldest first."""
        return self._entries[max(since, 0) :]

    def head(self) -> LedgerEntry | None:
        """Return the newest entry, or None if the ledger is empty."""
        return self._entries[-1] if self._entries else None

    def find(
        self,
        kind: str,
        *,
        provider: str | None = None,
        client_id: str | None = None,
        **data: JsonValue,
    ) -> list[LedgerEntry]:
        """Return the entries of ``kind`` whose IDs and ``data`` fields match."""
        return [
            entry
            for entry in self._entries
            if entry.kind == kind
            and (provider is None or entry.provider == provider)
            and (client_id is None or entry.client_id == client_id)
            and all(entry.data.get(key) == value for key, value in data.items())
        ]
