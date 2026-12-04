"""Apply the gateway's takedown feed to the channel's snapshot (failure demo F5).

The channel polls ``GET /takedowns`` for the takedowns after the last one it
applied. For each, it removes the item from the collection's manifest, adds a
``delete`` to the change feed, deletes the stored file if nothing else uses it,
and confirms to the gateway. It confirms even when it never held the item:
either way it does not serve it.

The cursor lives in memory. After a restart the channel reads the whole feed
again; removing an item twice changes nothing, and the gateway counts each
channel's confirmation once.
"""

import logging
import time
from collections.abc import Callable
from datetime import UTC, datetime

from dabgw.bulk.application.ports import SnapshotStore, TakedownFeedError, TakedownSource
from dabgw.bulk.domain import Change
from dabgw.spec.takedowns import Takedown

logger = logging.getLogger(__name__)


def _now() -> datetime:
    return datetime.fromtimestamp(time.time(), UTC)


class TakedownApplier:
    """Removes taken-down items from one channel's snapshot store."""

    def __init__(
        self,
        store: SnapshotStore,
        source: TakedownSource,
        clock: Callable[[], datetime] = _now,
    ) -> None:
        self._store = store
        self._source = source
        self._clock = clock
        self.since = 0
        """The ``seq`` of the last takedown applied and confirmed."""

    def remove(self, takedown: Takedown) -> bool:
        """Remove the item from the snapshot. Return whether the channel held it."""
        manifest = self._store.manifest(takedown.provider, takedown.collection)
        if manifest is None or takedown.path not in {item.path for item in manifest.items}:
            return False
        change = Change(
            seq=manifest.last_seq + 1,
            op="delete",
            path=takedown.path,
            sha256=None,
            at=self._clock(),
        )
        self._store.append_changes(takedown.provider, takedown.collection, [change])
        items = [item for item in manifest.items if item.path != takedown.path]
        self._store.save_manifest(
            manifest.model_copy(update={"items": items, "last_seq": change.seq})
        )
        self._store.prune()
        return True

    def poll(self) -> int:
        """Apply and confirm the takedowns after ``since``; return how many.

        If the feed cannot be read or a confirmation fails, log it and stop;
        the next poll starts again from the last takedown confirmed.
        """
        applied = 0
        try:
            for takedown in self._source.fetch(self.since).takedowns:
                held = self.remove(takedown)
                self._source.confirm(takedown.id)
                logger.info("took down %s%s (held: %s)", takedown.provider, takedown.path, held)
                self.since = takedown.seq
                applied += 1
        except TakedownFeedError as exc:
            logger.warning("takedown feed: %s", exc)
        return applied
