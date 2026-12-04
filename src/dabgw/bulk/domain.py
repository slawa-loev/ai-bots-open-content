"""The bulk channel's snapshot of a collection, and how it changes.

A harvest turns the origin's metadata index into a **manifest**: the items the
channel holds, with their SHA-256. Each harvest compares the new items with the
last manifest and appends **changes** (create, update, delete) to the
collection's change feed, numbered by ``seq``. A bot that follows the feed only
fetches what changed (scenario S2).

The channel serves a manifest item at ``<channel>/<provider><path>``, e.g.
``http://bulk:8000/toy-repo/files/open-data/open-data-0001.csv``.
"""

from collections.abc import Iterable
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

from dabgw.spec.index import MIRRORABLE_LICENCES, IndexItem
from dabgw.spec.nginx import nginx_quoted

ChangeOp = Literal["create", "update", "delete"]


class Change(BaseModel):
    """One entry in a collection's change feed. ``sha256`` is None for a delete."""

    model_config = ConfigDict(frozen=True)

    seq: int
    op: ChangeOp
    path: str
    sha256: str | None
    at: datetime


class Manifest(BaseModel):
    """What the channel holds of one collection, as of ``harvested_at``.

    ``origin`` is the origin's base URL, e.g. ``http://origin:8080``. The
    channel names ``origin + item.path`` as the canonical URL of a file.
    ``last_seq`` is the ``seq`` of the newest change; a bot that has read the
    feed up to it has the whole snapshot.
    """

    model_config = ConfigDict(frozen=True)

    provider: str
    collection: str
    channel: str
    origin: str
    licence: str | None
    harvested_at: datetime
    last_seq: int
    items: list[IndexItem]


class ChangeFeed(BaseModel):
    """The changes of one collection after a given ``seq``, oldest first."""

    model_config = ConfigDict(frozen=True)

    provider: str
    collection: str
    last_seq: int
    changes: list[Change]


def is_mirrorable_item(item: IndexItem) -> bool:
    """Whether the item's own licence lets the channel copy it."""
    return item.licence in MIRRORABLE_LICENCES


def diff_items(
    old: list[IndexItem], new: list[IndexItem]
) -> list[tuple[ChangeOp, str, str | None]]:
    """Return ``(op, path, sha256)`` per changed path, in path order.

    Examples
    --------
    >>> diff_items([], [])
    []
    """
    before = {item.path: item.sha256 for item in old}
    after = {item.path: item.sha256 for item in new}
    changes: list[tuple[ChangeOp, str, str | None]] = []
    for path in sorted(before.keys() | after.keys()):
        if path not in after:
            changes.append(("delete", path, None))
        elif path not in before:
            changes.append(("create", path, after[path]))
        elif before[path] != after[path]:
            changes.append(("update", path, after[path]))
    return changes


def render_redirect_map(manifests: Iterable[Manifest], channel_url: str) -> str:
    """The edge's redirect map: one nginx ``map`` line per file the channel holds.

    Each line maps the file's path at the origin to its copy on the channel,
    ``<channel_url>/<provider><path>``. The edge includes the text inside a
    ``map $uri $channel_copy { ... }`` block. Items whose path nginx cannot
    carry unchanged (a ``$``, a control character, no leading ``/``) are left
    out, so the origin serves them as before.

    Examples
    --------
    >>> from datetime import UTC, datetime
    >>> from dabgw.spec.index import IndexItem
    >>> item = IndexItem(
    ...     pid="p", path="/files/a.csv", media_type="text/csv", size=1,
    ...     sha256="0" * 64, licence=None, modified=datetime(2026, 1, 1, tzinfo=UTC),
    ... )
    >>> manifest = Manifest(
    ...     provider="toy-repo", collection="c", channel="surf", origin="http://origin",
    ...     licence=None, harvested_at=datetime(2026, 1, 1, tzinfo=UTC), last_seq=1, items=[item],
    ... )
    >>> print(render_redirect_map([manifest], "http://bulk:8000"), end="")
    "/files/a.csv" "http://bulk:8000/toy-repo/files/a.csv";
    """
    lines = []
    for manifest in manifests:
        for item in manifest.items:
            key = nginx_quoted(item.path) if item.path.startswith("/") else None
            value = nginx_quoted(f"{channel_url}/{manifest.provider}{item.path}")
            if key is not None and value is not None:
                lines.append(f"{key} {value};\n")
    return "".join(lines)
