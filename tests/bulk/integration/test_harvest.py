"""Integration tests: the harvester against a fake origin and a real file store.

The origin is faked at the HTTP boundary (``OriginReader``). The snapshot store
is the real file store in a temporary directory.
"""

import hashlib
from datetime import UTC, datetime
from pathlib import Path

import pytest

from dabgw.bulk.application.harvesting import Harvester, HarvestError, HarvestRefused
from dabgw.bulk.domain import render_redirect_map
from dabgw.bulk.persistence.files import FileSnapshotStore
from dabgw.gateway.domain.directory import build_directory, load_channels
from dabgw.spec.index import CollectionIndex, IndexItem
from dabgw.terms.registry import load_terms

FIXTURES = Path(__file__).parents[3] / "fixtures"
CC_BY = "https://creativecommons.org/licenses/by/4.0/"
METADATA = "http://origin:8080/metadata/open-data.json"


class FakeOrigin:
    """The toy origin at the HTTP boundary: one index and its files."""

    def __init__(self):
        self.files = {}
        self.items = []
        self.requests = []

    def add(self, name, content, licence=CC_BY, sha256=None):
        path = f"/files/open-data/{name}"
        self.files["http://origin:8080" + path] = content
        self.items.append(
            IndexItem(
                pid=f"pid:{name}",
                path=path,
                media_type="text/csv",
                size=len(content),
                sha256=sha256 or hashlib.sha256(content).hexdigest(),
                licence=licence,
                modified=datetime(2026, 1, 1, tzinfo=UTC),
            )
        )

    def remove(self, name):
        self.items = [i for i in self.items if not i.path.endswith("/" + name)]

    def index(self, url):
        self.requests.append(url)
        assert url == METADATA
        return CollectionIndex(
            provider="toy-repo", collection="open-data", title="t", items=list(self.items)
        )

    def file(self, url):
        self.requests.append(url)
        return self.files[url]


@pytest.fixture
def directory():
    terms = load_terms(FIXTURES / "terms" / "toy-repo.yaml")
    channels = load_channels(FIXTURES / "channels.yaml")
    return build_directory([terms], channels, gateway_url="http://gateway:8000")


@pytest.fixture
def entries(directory):
    return {e.collection: e for e in directory.collections}


@pytest.fixture
def origin():
    fake = FakeOrigin()
    fake.add("a.csv", b"aaa")
    fake.add("b.csv", b"bbb")
    return fake


@pytest.fixture
def store(tmp_path):
    return FileSnapshotStore(tmp_path / "bulk")


@pytest.fixture
def harvester(origin, store):
    times = iter(datetime(2026, 10, 2, h, tzinfo=UTC) for h in range(24))
    return Harvester("surf", origin, store, clock=lambda: next(times))


def test_harvest_first_run_stores_files_manifest_and_create_feed(harvester, store, entries):
    # Act
    result = harvester.harvest(entries["open-data"])

    # Assert
    assert (result.created, result.updated, result.deleted, result.unchanged) == (2, 0, 0, 0)
    manifest = store.manifest("toy-repo", "open-data")
    assert manifest.channel == "surf"
    assert manifest.licence == CC_BY
    assert manifest.origin == "http://origin:8080"
    assert manifest.last_seq == 2
    assert [i.path for i in manifest.items] == ["/files/open-data/a.csv", "/files/open-data/b.csv"]
    assert store.object_path(manifest.items[0].sha256).read_bytes() == b"aaa"
    feed = store.changes("toy-repo", "open-data")
    assert [(c.seq, c.op, c.path) for c in feed] == [
        (1, "create", "/files/open-data/a.csv"),
        (2, "create", "/files/open-data/b.csv"),
    ]


def test_harvest_second_run_fetches_only_changed_files(harvester, origin, store, entries):
    # Arrange
    harvester.harvest(entries["open-data"])
    old_b = store.manifest("toy-repo", "open-data").items[1].sha256
    origin.remove("a.csv")
    origin.remove("b.csv")
    origin.add("b.csv", b"bbb2")
    origin.add("c.csv", b"ccc")
    origin.requests.clear()

    # Act
    result = harvester.harvest(entries["open-data"])

    # Assert
    assert (result.created, result.updated, result.deleted) == (1, 1, 1)
    assert result.origin_requests == 3
    feed = store.changes("toy-repo", "open-data")
    assert [(c.seq, c.op) for c in feed[2:]] == [(3, "delete"), (4, "update"), (5, "create")]
    assert not store.object_path(old_b).exists()


def test_harvest_unchanged_collection_fetches_the_index_only(harvester, origin, entries):
    # Arrange
    harvester.harvest(entries["open-data"])
    origin.requests.clear()

    # Act
    result = harvester.harvest(entries["open-data"])

    # Assert
    assert result.unchanged == 2
    assert origin.requests == [METADATA]


def test_harvest_green_oa_is_refused(harvester, entries):
    # Act / Assert: scenario S4
    with pytest.raises(HarvestRefused, match="not mirrorable"):
        harvester.harvest(entries["green-oa"])


def test_harvest_collection_not_offered_on_this_channel_is_refused(origin, store, entries):
    # Arrange
    other = Harvester("other", origin, store)

    # Act / Assert
    with pytest.raises(HarvestRefused, match="not offered on channel other"):
        other.harvest(entries["open-data"])


def test_harvest_collection_without_origin_is_refused(harvester, entries):
    # Arrange
    entry = entries["open-data"].model_copy(update={"metadata_url": None})

    # Act / Assert
    with pytest.raises(HarvestRefused, match="no origin"):
        harvester.harvest(entry)


def test_harvest_taken_down_item_is_left_out(harvester, store, entries):
    # Act: F5, the provider took a.csv down
    result = harvester.harvest(entries["open-data"], taken_down={"/files/open-data/a.csv"})

    # Assert
    assert (result.created, result.taken_down, result.skipped) == (1, 1, 0)
    paths = [i.path for i in store.manifest("toy-repo", "open-data").items]
    assert paths == ["/files/open-data/b.csv"]


def test_harvest_item_without_open_licence_is_skipped(harvester, origin, store, entries):
    # Arrange
    origin.add("closed.csv", b"zzz", licence=None)

    # Act
    result = harvester.harvest(entries["open-data"])

    # Assert
    assert result.skipped == 1
    paths = [i.path for i in store.manifest("toy-repo", "open-data").items]
    assert "/files/open-data/closed.csv" not in paths


def test_harvest_item_with_own_non_open_licence_is_left_out_of_the_redirect_map(
    harvester, origin, store, entries
):
    # Arrange: the collection is open, but one item carries its own licence
    origin.add("open.csv", b"aaa")
    origin.add("nc.csv", b"zzz", licence="https://creativecommons.org/licenses/by-nc/4.0/")

    # Act
    result = harvester.harvest(entries["open-data"])

    # Assert
    assert result.skipped == 1
    redirects = render_redirect_map(store.manifests(), "http://bulk:8000")
    assert "/files/open-data/open.csv" in redirects
    assert "nc.csv" not in redirects


def test_harvest_checksum_mismatch_aborts_and_keeps_the_old_snapshot(
    harvester, origin, store, entries
):
    # Arrange
    harvester.harvest(entries["open-data"])
    origin.add("bad.csv", b"bad", sha256="0" * 64)

    # Act / Assert
    with pytest.raises(HarvestError, match="checksum"):
        harvester.harvest(entries["open-data"])
    assert store.manifest("toy-repo", "open-data").last_seq == 2


def test_harvest_size_mismatch_aborts(harvester, origin, entries):
    # Arrange
    origin.add("short.csv", b"abc")
    origin.items[-1] = origin.items[-1].model_copy(update={"size": 99})

    # Act / Assert
    with pytest.raises(HarvestError, match="size"):
        harvester.harvest(entries["open-data"])


def test_harvest_item_outside_the_collection_aborts(harvester, origin, entries):
    # Arrange: an index entry that points elsewhere on the origin
    origin.add("x.csv", b"x")
    origin.items[-1] = origin.items[-1].model_copy(update={"path": "/files/green-oa/x.csv"})

    # Act / Assert
    with pytest.raises(HarvestError, match="outside"):
        harvester.harvest(entries["open-data"])


def test_harvest_index_for_another_collection_aborts(harvester, origin, entries):
    # Arrange
    entry = entries["open-data"].model_copy(update={"collection": "other"})

    # Act / Assert
    with pytest.raises(HarvestError, match="index"):
        harvester.harvest(entry)


def test_offered_lists_the_collections_on_this_channel(harvester, directory):
    # Act / Assert
    assert [e.collection for e in harvester.offered(directory)] == [
        "open-data",
        "dvnl-cc0",
        "dvnl-cc-by",
    ]


def test_store_without_a_harvest_has_no_manifest_and_no_changes(store):
    # Act / Assert
    assert store.manifest("toy-repo", "open-data") is None
    assert store.changes("toy-repo", "open-data") == []


def test_store_manifests_lists_every_harvested_collection(harvester, store, entries):
    # Arrange
    assert store.manifests() == []
    harvester.harvest(entries["open-data"])

    # Act
    manifests = store.manifests()

    # Assert
    assert [(m.provider, m.collection) for m in manifests] == [("toy-repo", "open-data")]


def test_harvest_with_the_default_clock_stamps_utc_now(origin, store, entries):
    # Act
    Harvester("surf", origin, store).harvest(entries["open-data"])

    # Assert
    harvested_at = store.manifest("toy-repo", "open-data").harvested_at
    assert abs((datetime.now(UTC) - harvested_at).total_seconds()) < 60
