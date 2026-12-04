"""Statements: what each bot did with one provider's content, built from the ledger.

``GET /statements/{provider}`` at the gateway returns one. It has a line per
bot and collection: the tokens issued, the usage
the channels reported, the terms versions the bot accepted, and its give-back
commitments. Files served without a token are counted in separate
``without_token`` lines, per collection and declared agent: the name is a
claim, so they are never part of a checked-in bot's line.

A statement is computed only from ledger entries (:func:`build_statement`).
It names the ledger head it covers. So a provider does not have to trust the
gateway's sums: it can fetch the ledger, check the chain, and compute the same
statement itself::

    python -m dabgw.spec.statements http://localhost:8100 toy-repo

A pilot would sign statements and publish the head hash elsewhere; the PoC
does neither (see :mod:`dabgw.spec.ledger`).
"""

import json
import sys
import urllib.request
from collections.abc import Iterable

from pydantic import BaseModel, ConfigDict

from dabgw.spec.ledger import GENESIS, LedgerEntry, LedgerPage, check_chain


class GiveBackLine(BaseModel):
    """One give-back commitment in a statement."""

    model_config = ConfigDict(frozen=True)

    commitment: str
    offer: str
    kind: str
    fulfilled: bool = False


class StatementLine(BaseModel):
    """What one bot did with one collection.

    ``terms_versions`` lists the versions it accepted, oldest first. ``files`` and ``bytes`` sum the channels' usage receipts.
    """

    model_config = ConfigDict(frozen=True)

    client_id: str
    bot: str | None = None
    collection: str
    tokens: int = 0
    receipts: int = 0
    files: int = 0
    bytes: int = 0
    terms_versions: list[str] = []
    giveback: list[GiveBackLine] = []


class WithoutTokenLine(BaseModel):
    """Files the channels served without a token, for one collection and declared agent.

    ``declared_agent`` is the AI bot the User-Agent named, None if none. It is
    unverified: anyone can send that name (demo F2).
    """

    model_config = ConfigDict(frozen=True)

    collection: str
    declared_agent: str | None = None
    receipts: int = 0
    files: int = 0
    bytes: int = 0


class Statement(BaseModel):
    """The body of ``GET /statements/{provider}``.

    ``head_seq`` and ``head_hash`` name the last ledger entry the statement
    covers. ``terms_changes`` counts the provider's ``terms.changed`` entries.
    Lines are sorted by bot, then collection. ``without_token`` is sorted by
    collection, then declared agent.
    """

    model_config = ConfigDict(frozen=True)

    provider: str
    head_seq: int
    head_hash: str
    terms_changes: int = 0
    lines: list[StatementLine] = []
    without_token: list[WithoutTokenLine] = []


_LINE_KINDS = frozenset({"token.issued", "usage.reported", "terms.accepted", "giveback.committed"})
"""The kinds of entries that count towards a bot's line for a collection."""


def _int(value: object) -> int:
    return int(str(value))


class _Line:
    """A statement line while it is being summed."""

    def __init__(self) -> None:
        self.tokens = self.receipts = self.files = self.bytes = 0
        self.terms_versions: list[str] = []
        self.giveback: dict[str, GiveBackLine] = {}

    def add_usage(self, entry: LedgerEntry) -> None:
        """Count one usage receipt."""
        self.receipts += 1
        self.files += _int(entry.data["files"])
        self.bytes += _int(entry.data["bytes"])

    def add(self, entry: LedgerEntry) -> None:
        """Count one entry whose kind is in ``_LINE_KINDS``."""
        data = entry.data
        if entry.kind == "token.issued":
            self.tokens += 1
        elif entry.kind == "usage.reported":
            self.add_usage(entry)
        elif entry.kind == "terms.accepted":
            version = str(data["terms_version"])
            if version not in self.terms_versions:
                self.terms_versions.append(version)
        else:  # giveback.committed
            commitment = str(data["commitment"])
            self.giveback[commitment] = GiveBackLine(
                commitment=commitment,
                offer=str(data["offer"]),
                kind=str(data["kind"]),
            )


def build_statement(entries: Iterable[LedgerEntry], provider: str) -> Statement:
    """Sum the ledger ``entries`` (oldest first, from the start) into a provider's statement.

    >>> build_statement([], "toy-repo").lines
    []
    """
    entries = list(entries)
    names: dict[str, str] = {}
    lines: dict[tuple[str, str], _Line] = {}
    without_token: dict[tuple[str, str], _Line] = {}
    terms_changes = 0
    head_seq, head_hash = 0, GENESIS
    for entry in entries:
        head_seq, head_hash = entry.seq, entry.hash
        if entry.kind == "bot.registered" and entry.client_id is not None:
            names[entry.client_id] = str(entry.data["name"])
        elif entry.provider != provider:
            continue
        elif entry.kind == "terms.changed":
            terms_changes += 1
        elif entry.kind == "usage.unverified":
            key = (str(entry.data["collection"]), str(entry.data["declared_agent"] or ""))
            without_token.setdefault(key, _Line()).add_usage(entry)
        elif entry.kind in _LINE_KINDS and entry.client_id is not None:
            key = (entry.client_id, str(entry.data["collection"]))
            lines.setdefault(key, _Line()).add(entry)
    _mark_fulfilled(lines, entries, provider)
    return Statement(
        provider=provider,
        head_seq=head_seq,
        head_hash=head_hash,
        terms_changes=terms_changes,
        lines=[
            StatementLine(
                client_id=client_id,
                bot=names.get(client_id),
                collection=collection,
                tokens=line.tokens,
                receipts=line.receipts,
                files=line.files,
                bytes=line.bytes,
                terms_versions=line.terms_versions,
                giveback=list(line.giveback.values()),
            )
            for (client_id, collection), line in sorted(lines.items())
        ],
        without_token=[
            WithoutTokenLine(
                collection=collection,
                declared_agent=agent or None,
                receipts=line.receipts,
                files=line.files,
                bytes=line.bytes,
            )
            for (collection, agent), line in sorted(without_token.items())
        ],
    )


def _mark_fulfilled(
    lines: dict[tuple[str, str], _Line], entries: list[LedgerEntry], provider: str
) -> None:
    """Mark the commitments that have a ``giveback.fulfilled`` entry."""
    fulfilled = {
        str(entry.data["commitment"])
        for entry in entries
        if entry.kind == "giveback.fulfilled" and entry.provider == provider
    }
    for line in lines.values():
        for commitment, giveback in line.giveback.items():
            if commitment in fulfilled:
                line.giveback[commitment] = giveback.model_copy(update={"fulfilled": True})


def check_statement(stated: Statement, page: LedgerPage, provider: str) -> str | None:
    """Why ``stated`` is not ``provider``'s statement from the ledger ``page``, or None if it is.

    Checks the ledger's chain, then recomputes ``provider``'s statement up to
    the head ``stated`` names. The provider is the one asked for, not the one
    ``stated`` names, so a statement for another provider does not pass.
    """
    if stated.provider != provider:
        return f"statement is for {stated.provider}, not {provider}"
    check = check_chain(page.entries)
    if not check.ok:
        return f"ledger broken at entry {check.broken_at}: {check.reason}"
    entries = [e for e in page.entries if e.seq <= stated.head_seq]
    computed = build_statement(entries, provider)
    if computed != stated:
        dump = json.dumps(computed.model_dump(mode="json"), indent=2)
        return f"statement differs from the ledger:\n{dump}"
    return None


def _fetch(url: str) -> bytes:
    with urllib.request.urlopen(url) as response:  # noqa: S310 (the user picks the URL)
        body: bytes = response.read()
    return body


def main(argv: list[str] | None = None) -> int:
    """Check a gateway's statement against its ledger. Exit status 1 if they differ.

    Fetches ``GATEWAY_URL/ledger`` and ``GATEWAY_URL/statements/PROVIDER``,
    checks the ledger's chain, and recomputes the statement up to the head the
    gateway's statement names.
    """
    match sys.argv[1:] if argv is None else argv:
        case [gateway_url, provider]:
            base = gateway_url.rstrip("/")
        case _:
            print("usage: python -m dabgw.spec.statements GATEWAY_URL PROVIDER", file=sys.stderr)
            return 2
    stated = Statement.model_validate_json(_fetch(f"{base}/statements/{provider}"))
    page = LedgerPage.model_validate_json(_fetch(f"{base}/ledger"))
    problem = check_statement(stated, page, provider)
    if problem:
        print(problem)
        return 1
    print(f"ok: {len(stated.lines)} lines match the ledger up to entry {stated.head_seq}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
