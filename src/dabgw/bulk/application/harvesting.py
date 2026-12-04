"""Harvest mirrorable collections from origins into the channel's snapshot store.

The channel harvests what the gateway's directory offers on it: collections
that are mirrorable and have an RSL ``<alternate>`` on this channel. It also
checks each item's own licence, and leaves out items without an open licence.

A harvest is all or nothing. Each fetched file must match the size and SHA-256
in the origin's index; if one does not, the harvest stops and the last
manifest stays in place. Files are stored by checksum, so content the channel
already holds is not fetched again.

Items a provider took down (F5) are left out too, so a later harvest does not
bring back what the channel removed.

Assumption: the channel harvests under an agreement with the repository (in
practice OAI-PMH or ResourceSync), so it uses the origin's public URL without a
licence token.
"""

import hashlib
import time
from collections.abc import Callable, Container
from dataclasses import dataclass
from datetime import UTC, datetime
from urllib.parse import urljoin, urlsplit

from dabgw.bulk.application.ports import OriginReader, SnapshotStore
from dabgw.bulk.domain import Change, Manifest, diff_items, is_mirrorable_item
from dabgw.spec.directory import Directory, DirectoryEntry
from dabgw.spec.index import CollectionIndex, IndexItem


class HarvestRefused(Exception):
    """The channel may not mirror this collection."""


class HarvestError(Exception):
    """The origin's data failed a check; nothing was changed."""


@dataclass(frozen=True)
class HarvestResult:
    """What one harvest did. ``origin_requests`` counts index and file fetches.

    ``skipped`` counts items without an open licence, ``taken_down`` items a
    provider took down.
    """

    provider: str
    collection: str
    created: int
    updated: int
    deleted: int
    unchanged: int
    skipped: int
    taken_down: int
    origin_requests: int
    bytes_fetched: int


def _now() -> datetime:
    return datetime.fromtimestamp(time.time(), UTC)


class Harvester:
    """Harvests for one channel, e.g. ``surf``."""

    def __init__(
        self,
        channel_id: str,
        origin: OriginReader,
        store: SnapshotStore,
        clock: Callable[[], datetime] = _now,
    ) -> None:
        self._channel_id = channel_id
        self._origin = origin
        self._store = store
        self._clock = clock

    def _is_offered(self, entry: DirectoryEntry) -> bool:
        return any(a.kind == "channel" and a.channel == self._channel_id for a in entry.access)

    def offered(self, directory: Directory) -> list[DirectoryEntry]:
        """The directory's collections this channel should mirror."""
        return [e for e in directory.collections if e.mirrorable and self._is_offered(e)]

    def _check(self, entry: DirectoryEntry) -> tuple[str, str]:
        """Refuse what the channel may not mirror.

        Returns the metadata URL and the collection's access URL on the origin.
        """
        name = f"{entry.provider}/{entry.collection}"
        if not entry.mirrorable:
            raise HarvestRefused(f"{name} is not mirrorable")
        if not self._is_offered(entry):
            raise HarvestRefused(f"{name} is not offered on channel {self._channel_id}")
        origins = [a.url for a in entry.access if a.kind == "origin"]
        if entry.metadata_url is None or not origins:
            raise HarvestRefused(f"{name} has no origin")
        return entry.metadata_url, origins[0]

    @staticmethod
    def _check_index(entry: DirectoryEntry, index: CollectionIndex) -> None:
        if (index.provider, index.collection) != (entry.provider, entry.collection):
            raise HarvestError(f"index is for {index.provider}/{index.collection}")

    def _fetch(self, url: str, item: IndexItem) -> bytes:
        data = self._origin.file(url)
        if len(data) != item.size:
            raise HarvestError(f"{item.path}: size {len(data)}, index says {item.size}")
        if hashlib.sha256(data).hexdigest() != item.sha256:
            raise HarvestError(f"{item.path}: checksum does not match the index")
        return data

    def harvest(
        self, entry: DirectoryEntry, taken_down: Container[str] = frozenset()
    ) -> HarvestResult:
        """Harvest one collection, leaving out the paths in ``taken_down``.

        Raises HarvestRefused or HarvestError.
        """
        metadata_url, access_url = self._check(entry)
        origin = urlsplit(access_url)
        prefix = origin.path
        index = self._origin.index(metadata_url)
        self._check_index(entry, index)
        previous = self._store.manifest(entry.provider, entry.collection)
        old_items = previous.items if previous else []
        mirrorable = [item for item in index.items if is_mirrorable_item(item)]
        items = [item for item in mirrorable if item.path not in taken_down]
        fetches = fetched_bytes = 0
        for item in items:
            if not item.path.startswith(prefix):
                raise HarvestError(f"{item.path} is outside {prefix}")
            if not self._store.has_object(item.sha256):
                data = self._fetch(urljoin(metadata_url, item.path), item)
                # Stored by checksum, so a harvest that stops later leaves only
                # unreferenced objects; the next prune removes them.
                self._store.put_object(item.sha256, data)
                fetches += 1
                fetched_bytes += len(data)
        now = self._clock()
        last_seq = previous.last_seq if previous else 0
        changes = [
            Change(seq=last_seq + n, op=op, path=path, sha256=sha256, at=now)
            for n, (op, path, sha256) in enumerate(diff_items(old_items, items), start=1)
        ]
        self._store.append_changes(entry.provider, entry.collection, changes)
        self._store.save_manifest(
            Manifest(
                provider=entry.provider,
                collection=entry.collection,
                channel=self._channel_id,
                origin=f"{origin.scheme}://{origin.netloc}",
                licence=entry.licence,
                harvested_at=now,
                last_seq=last_seq + len(changes),
                items=items,
            )
        )
        self._store.prune()
        ops = [change.op for change in changes]
        return HarvestResult(
            provider=entry.provider,
            collection=entry.collection,
            created=ops.count("create"),
            updated=ops.count("update"),
            deleted=ops.count("delete"),
            unchanged=len(items) - ops.count("create") - ops.count("update"),
            skipped=len(index.items) - len(mirrorable),
            taken_down=len(mirrorable) - len(items),
            origin_requests=1 + fetches,
            bytes_fetched=fetched_bytes,
        )
