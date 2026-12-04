"""The ledger's wire format: ``GET /ledger`` at the gateway.

The ledger is the gateway's evidence log (principle P9 in doc 09). Each entry
records one event: a bot checked in, accepted terms, got a token, gave back,
used content or was revoked; or a provider changed its terms or took an item
down, and a channel confirmed the takedown. Entries are only ever appended.

Each entry holds the hash of the one before it (``prev_hash``), and its own
hash covers all its fields. So anyone who reads the ledger can check that no
entry was changed, removed or inserted afterwards (:func:`check_chain`). This
shows tampering; it does not stop it. A pilot would also publish the head hash
somewhere the gateway does not control.

To check a running gateway's ledger::

    python -m dabgw.spec.ledger http://localhost:8100/ledger

Kinds of entries:

``bot.registered``
    A bot checked in. ``data``: name, operator domain, JWKS URL.
``terms.accepted``
    A bot accepted a licence for a collection, under one terms version. Recorded
    the first time the bot asks a token with that licence and terms version.
    ``data``: collection, terms version, licence hash, usages.
``token.issued``
    The licence server issued a token. ``data``: jti, collection, expiry.
``bot.revoked``
    An admin revoked a bot. ``data``: reason.
``usage.reported``
    A channel reported usage for one token. ``data``: channel, receipt ID,
    collection, token jti, files, bytes, period.
``usage.unverified``
    A channel reported files served without a token, for the AI bot the
    User-Agent declared (a claim, so no bot ID). ``data``: channel, receipt ID,
    collection, declared agent (or null), files, bytes, period.
``giveback.committed``
    A bot committed to a give-back offer. ``data``: commitment ID, collection,
    offer, kind.
``giveback.fulfilled``
    An admin recorded that a commitment was met. ``data``: commitment ID, note.
``terms.changed``
    A provider replaced its terms. ``data``: from and to (terms versions), and
    the IDs of the collections that differ.
``takedown.requested``
    A provider took an item down. ``data``: takedown ID, collection, path, reason.
``takedown.confirmed``
    A channel confirmed it no longer serves the item. ``data``: takedown ID, channel.
"""

import hashlib
import json
import sys
import urllib.request
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, JsonValue

GENESIS = "sha256:" + "0" * 64
"""The ``prev_hash`` of the first entry."""


class LedgerEntry(BaseModel):
    """One ledger entry. ``hash`` covers every other field."""

    model_config = ConfigDict(frozen=True)

    seq: int
    at: datetime
    kind: str
    provider: str | None = None
    client_id: str | None = None
    data: dict[str, JsonValue] = {}
    prev_hash: str
    hash: str

    def compute_hash(self) -> str:
        """Return the hash this entry should have."""
        return _hash(self.model_dump(mode="json", exclude={"hash"}))


class ChainCheck(BaseModel):
    """The result of :func:`check_chain`."""

    model_config = ConfigDict(frozen=True)

    ok: bool
    entries: int
    broken_at: int | None = None
    reason: str | None = None


class LedgerPage(BaseModel):
    """The body of ``GET /ledger``: entries after ``since``, and the head."""

    model_config = ConfigDict(frozen=True)

    entries: list[LedgerEntry]
    head_seq: int
    head_hash: str


def _hash(fields: dict[str, Any]) -> str:
    canonical = json.dumps(fields, sort_keys=True, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(canonical.encode()).hexdigest()


def chain(
    previous: LedgerEntry | None,
    *,
    kind: str,
    at: datetime,
    provider: str | None = None,
    client_id: str | None = None,
    data: dict[str, JsonValue] | None = None,
) -> LedgerEntry:
    """Return the entry that follows ``previous`` (or starts the ledger)."""
    fields: dict[str, Any] = {
        "seq": previous.seq + 1 if previous else 1,
        "at": at,
        "kind": kind,
        "provider": provider,
        "client_id": client_id,
        "data": data or {},
        "prev_hash": previous.hash if previous else GENESIS,
    }
    draft = LedgerEntry(**fields, hash="")
    return draft.model_copy(update={"hash": draft.compute_hash()})


def check_chain(entries: list[LedgerEntry]) -> ChainCheck:
    """Check that ``entries`` form an unbroken chain, starting from the ledger's beginning."""
    prev_hash = GENESIS
    for offset, entry in enumerate(entries):
        expected_seq = 1 + offset
        problem = None
        if entry.seq != expected_seq:
            problem = f"seq should be {expected_seq}"
        elif entry.prev_hash != prev_hash:
            problem = f"prev_hash does not match entry {expected_seq - 1}"
        elif entry.hash != entry.compute_hash():
            problem = "hash does not match"
        if problem is not None:
            return ChainCheck(ok=False, entries=len(entries), broken_at=entry.seq, reason=problem)
        prev_hash = entry.hash
    return ChainCheck(ok=True, entries=len(entries))


def main(argv: list[str] | None = None) -> int:
    """Fetch a ``GET /ledger`` page and check its chain. Exit status 1 if broken."""
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("usage: python -m dabgw.spec.ledger LEDGER_URL", file=sys.stderr)
        return 2
    with urllib.request.urlopen(args[0]) as response:  # noqa: S310 (the user picks the URL)
        page = LedgerPage.model_validate_json(response.read())
    result = check_chain(page.entries)
    if not result.ok:
        print(f"broken at entry {result.broken_at}: {result.reason}")
        return 1
    if page.entries and page.entries[-1].hash != page.head_hash:
        print("head_hash does not match the last entry")
        return 1
    print(f"ok: {result.entries} entries, head {page.head_seq} {page.head_hash}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
