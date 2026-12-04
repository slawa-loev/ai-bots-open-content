"""Integration tests: the channel applies takedowns to a real file store (failure demo F5).

The gateway's feed is faked at the port (``TakedownSource``); the store is the
real file store from the ``store`` fixture, holding toy-repo/open-data/a.csv.
"""

from datetime import UTC, datetime

import pytest

from dabgw.bulk.application.ports import TakedownFeedError
from dabgw.bulk.application.takedowns import TakedownApplier
from dabgw.spec.takedowns import Takedown, TakedownFeed

ITEM = "/files/open-data/a.csv"
NOW = datetime(2026, 10, 3, 12, 0, tzinfo=UTC)


def _takedown(seq, path=ITEM, collection="open-data"):
    return Takedown(
        seq=seq,
        id=f"td-{seq}",
        provider="toy-repo",
        collection=collection,
        path=path,
        at=NOW,
    )


class FakeFeed:
    """The gateway's takedown feed and confirmations."""

    def __init__(self, *takedowns):
        self.takedowns = list(takedowns)
        self.asked = []
        self.confirmed = []
        self.fail_fetch = False
        self.fail_confirm = set()

    def fetch(self, since):
        self.asked.append(since)
        if self.fail_fetch:
            raise TakedownFeedError("gateway down")
        newer = [t for t in self.takedowns if t.seq > since]
        return TakedownFeed(last_seq=len(self.takedowns), takedowns=newer)

    def confirm(self, takedown_id):
        if takedown_id in self.fail_confirm:
            raise TakedownFeedError("gateway down")
        self.confirmed.append(takedown_id)


def test_poll_removes_the_item_adds_a_delete_and_confirms(store):
    # Arrange
    sha256 = store.manifest("toy-repo", "open-data").items[0].sha256
    feed = FakeFeed(_takedown(1))
    applier = TakedownApplier(store, feed, clock=lambda: NOW)

    # Act
    applied = applier.poll()

    # Assert
    assert (applied, applier.since, feed.confirmed) == (1, 1, ["td-1"])
    manifest = store.manifest("toy-repo", "open-data")
    assert (manifest.items, manifest.last_seq) == ([], 2)
    [*_, change] = store.changes("toy-repo", "open-data")
    assert (change.seq, change.op, change.path, change.sha256, change.at) == (
        2,
        "delete",
        ITEM,
        None,
        NOW,
    )
    assert not store.object_path(sha256).exists()


@pytest.mark.parametrize(
    ("path", "collection"),
    [("/files/open-data/other.csv", "open-data"), ("/files/green-oa/x.pdf", "green-oa")],
)
def test_poll_item_not_held_is_still_confirmed(store, path, collection):
    # Arrange: an item the channel never held, or a collection it never mirrored
    feed = FakeFeed(_takedown(1, path, collection))
    applier = TakedownApplier(store, feed)

    # Act
    applier.poll()

    # Assert
    assert feed.confirmed == ["td-1"]
    assert store.manifest("toy-repo", "open-data").last_seq == 1


def test_poll_again_asks_only_for_newer_takedowns(store):
    # Arrange
    feed = FakeFeed(_takedown(1))
    applier = TakedownApplier(store, feed)
    applier.poll()

    # Act
    applied = applier.poll()

    # Assert
    assert (applied, feed.asked) == (0, [0, 1])


def test_poll_feed_down_changes_nothing(store):
    # Arrange
    feed = FakeFeed(_takedown(1))
    feed.fail_fetch = True
    applier = TakedownApplier(store, feed)

    # Act
    applied = applier.poll()

    # Assert
    assert (applied, applier.since) == (0, 0)
    assert len(store.manifest("toy-repo", "open-data").items) == 1


def test_poll_failed_confirmation_is_retried_next_time(store):
    # Arrange: the item is removed, but its confirmation does not get through
    feed = FakeFeed(_takedown(1))
    feed.fail_confirm.add("td-1")
    applier = TakedownApplier(store, feed)
    applier.poll()
    feed.fail_confirm.clear()

    # Act
    applier.poll()

    # Assert: removed once, confirmed on the second poll
    assert (applier.since, feed.confirmed) == (1, ["td-1"])
    assert store.manifest("toy-repo", "open-data").last_seq == 2
