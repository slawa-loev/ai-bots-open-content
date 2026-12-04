"""Integration tests: the channel serves a snapshot from a real file store.

Each request for the change feed needs a token for this channel and the
provider, bound to the bot's key (DPoP). The manifest is open. A file is served
with a token, metered, or without one, not metered.
"""

from dataclasses import replace
from datetime import UTC, datetime

import pytest

from dabgw.bulk.application.serving import BotRequest, ServeError, SnapshotServer
from dabgw.bulk.application.usage import UsageMeter
from dabgw.bulk.domain import Change
from dabgw.crypto.dpop import JtiCache
from dabgw.spec.revocations import REVOKED

BASE = "http://bulk:8000/toy-repo"
FILE_URL = BASE + "/files/open-data/a.csv"
FEED_URL = BASE + "/open-data/changes.json"
HARVESTED = datetime(2026, 1, 2, tzinfo=UTC)


@pytest.fixture
def server(store, trust):
    return SnapshotServer(store, trust, JtiCache())


ANONYMOUS = BotRequest(method="GET", url=FILE_URL, authorization=None, dpop=None)


@pytest.fixture
def request_for(make_token, auth):
    """A bot request for ``url``; keyword arguments override token claims."""

    def _request(url: str, **claims) -> BotRequest:
        headers = auth(url, make_token(**claims))
        return BotRequest(
            method="GET", url=url, authorization=headers["Authorization"], dpop=headers["DPoP"]
        )

    return _request


def _refusal(call) -> ServeError:
    with pytest.raises(ServeError) as info:
        call()
    return info.value


def test_manifest_is_served_without_a_token(server):
    # Act
    manifest = server.manifest("toy-repo", "open-data")

    # Assert
    assert [item.path for item in manifest.items] == ["/files/open-data/a.csv"]


def test_manifest_before_first_harvest_is_not_found(server):
    # Act
    error = _refusal(lambda: server.manifest("toy-repo", "other"))

    # Assert
    assert (error.status, error.error) == (404, "not_found")


def test_file_with_bound_token_returns_stored_object(server, request_for):
    # Act
    served = server.file("toy-repo", "/files/open-data/a.csv", request_for(FILE_URL))

    # Assert
    assert served.item.media_type == "text/csv"
    assert served.path.read_bytes() == b"a,b\n1,2\n"


def test_file_with_token_names_the_origin_as_canonical(server, request_for):
    # Act
    served = server.file("toy-repo", "/files/open-data/a.csv", request_for(FILE_URL))

    # Assert
    assert served.canonical == "http://origin:8080/files/open-data/a.csv"


def test_file_without_token_is_served_with_canonical_url(store, trust):
    # Arrange
    server = SnapshotServer(store, trust, JtiCache())

    # Act
    served = server.file("toy-repo", "/files/open-data/a.csv", ANONYMOUS)

    # Assert
    assert served.path.read_bytes() == b"a,b\n1,2\n"
    assert served.canonical == "http://origin:8080/files/open-data/a.csv"


@pytest.mark.parametrize("authorization", ["License junk", "Bearer junk"])
def test_file_with_invalid_token_is_refused_not_served_anonymously(store, trust, authorization):
    # Arrange
    server = SnapshotServer(store, trust, JtiCache())
    request = BotRequest(method="GET", url=FILE_URL, authorization=authorization, dpop=None)

    # Act
    error = _refusal(lambda: server.file("toy-repo", "/files/open-data/a.csv", request))

    # Assert
    assert (error.status, error.error) == (401, "invalid_token")


def test_file_with_token_for_other_audience_is_refused(server, request_for):
    # Arrange
    request = request_for(FILE_URL, aud=["urn:dabgw:network:other"])

    # Act
    error = _refusal(lambda: server.file("toy-repo", "/files/open-data/a.csv", request))

    # Assert
    assert (error.status, error.error) == (401, "invalid_token")
    assert "audience" in error.description


def test_file_with_token_for_other_provider_is_refused(server, request_for):
    # Arrange: a token for another provider's collection of the same name
    request = request_for(FILE_URL, collections=["other-repo/open-data"])

    # Act
    error = _refusal(lambda: server.file("toy-repo", "/files/open-data/a.csv", request))

    # Assert
    assert (error.status, error.error) == (403, "insufficient_scope")
    assert "toy-repo/open-data" in error.description


def test_file_of_collection_outside_token_is_refused(server, request_for):
    # Arrange
    request = request_for(FILE_URL, collections=["toy-repo/green-oa"])

    # Act
    error = _refusal(lambda: server.file("toy-repo", "/files/open-data/a.csv", request))

    # Assert
    assert (error.status, error.error) == (403, "insufficient_scope")
    assert "open-data" in error.description


@pytest.mark.parametrize(
    "path", ["/files/open-data/b.csv", "/files/other/a.csv", "/files/", "/robots.txt"]
)
def test_file_not_in_snapshot_is_not_found(server, request_for, path):
    # Arrange: a token that covers whatever collection the path names
    url = BASE + path
    request = request_for(url, collections=["toy-repo/open-data", "toy-repo/other", "toy-repo/"])

    # Act
    error = _refusal(lambda: server.file("toy-repo", path, request))

    # Assert
    assert (error.status, error.error) == (404, "not_found")


@pytest.mark.parametrize("token", [True, False])
def test_file_removed_from_snapshot_is_gone(store, trust, request_for, token):
    # Arrange: a takedown dropped a.csv from the manifest and logged a delete
    manifest = store.manifest("toy-repo", "open-data")
    store.append_changes(
        "toy-repo",
        "open-data",
        [Change(seq=2, op="delete", path="/files/open-data/a.csv", sha256=None, at=HARVESTED)],
    )
    store.save_manifest(manifest.model_copy(update={"items": [], "last_seq": 2}))
    server = SnapshotServer(store, trust, JtiCache())
    request = request_for(FILE_URL) if token else ANONYMOUS

    # Act
    error = _refusal(lambda: server.file("toy-repo", "/files/open-data/a.csv", request))

    # Assert
    assert (error.status, error.error) == (410, "gone")


def test_file_never_held_without_token_is_not_found(store, trust):
    # Arrange
    server = SnapshotServer(store, trust, JtiCache())

    # Act
    error = _refusal(lambda: server.file("toy-repo", "/files/open-data/b.csv", ANONYMOUS))

    # Assert
    assert (error.status, error.error) == (404, "not_found")


def test_changes_since_returns_only_newer_changes(server, request_for):
    # Act
    full = server.changes("toy-repo", "open-data", request_for(FEED_URL), since=0)
    newer = server.changes("toy-repo", "open-data", request_for(FEED_URL, jti="tok-2"), since=1)

    # Assert
    assert [(c.seq, c.op) for c in full.changes] == [(1, "create")]
    assert newer.changes == []
    assert newer.last_seq == 1


def test_changes_need_a_token_for_the_collection(server, request_for):
    # Act
    error = _refusal(
        lambda: server.changes(
            "toy-repo", "open-data", request_for(FEED_URL, collections=["toy-repo/green-oa"])
        )
    )

    # Assert
    assert error.status == 403


def test_changes_before_first_harvest_are_not_found(server, request_for):
    # Act
    error = _refusal(
        lambda: server.changes(
            "toy-repo", "other", request_for(FEED_URL, collections=["toy-repo/other"])
        )
    )

    # Assert
    assert error.status == 404


def test_served_files_are_counted_per_token_and_refusals_are_not(store, trust, request_for):
    # Arrange
    meter = UsageMeter("surf")
    server = SnapshotServer(store, trust, JtiCache(), meter=meter)
    server.file("toy-repo", "/files/open-data/a.csv", request_for(FILE_URL))
    server.file("toy-repo", "/files/open-data/a.csv", request_for(FILE_URL, jti="tok-2"))
    with pytest.raises(ServeError):
        server.file("toy-repo", "/files/open-data/a.csv", request_for(FILE_URL, collections=[]))

    # Act
    receipts = meter.drain()

    # Assert
    assert sorted((r.token_jti, r.files_served, r.bytes_served) for r in receipts) == [
        ("tok-1", 1, 8),
        ("tok-2", 1, 8),
    ]


def test_files_served_without_token_are_counted_for_the_declared_agent_only(store, trust):
    # Arrange
    meter = UsageMeter("surf")
    server = SnapshotServer(store, trust, JtiCache(), meter=meter)
    declared = replace(ANONYMOUS, declared_agent="GPTBot")
    server.file("toy-repo", "/files/open-data/a.csv", declared)
    server.file("toy-repo", "/files/open-data/a.csv", ANONYMOUS)

    # Act
    receipts = meter.drain()

    # Assert
    assert sorted((r.declared_agent or "", r.files_served, r.client_id) for r in receipts) == [
        ("", 1, None),
        ("GPTBot", 1, None),
    ]


def test_file_refused_without_a_valid_token_is_not_counted_for_the_declared_agent(store, trust):
    # Arrange
    meter = UsageMeter("surf")
    server = SnapshotServer(store, trust, JtiCache(), meter=meter)
    forged = BotRequest(
        method="GET",
        url=FILE_URL,
        authorization="License junk",
        dpop=None,
        declared_agent="GPTBot",
    )
    with pytest.raises(ServeError):
        server.file("toy-repo", "/files/open-data/a.csv", forged)

    # Act
    receipts = meter.drain()

    # Assert
    assert receipts == []


def test_file_for_revoked_bot_is_refused(store, trust, request_for):
    # Arrange: F4, the revocation list names the token's bot
    server = SnapshotServer(store, trust, JtiCache(), revoked={"bot-1"})

    # Act
    error = _refusal(
        lambda: server.file("toy-repo", "/files/open-data/a.csv", request_for(FILE_URL))
    )

    # Assert
    assert (error.status, error.error, error.description) == (401, "invalid_token", REVOKED)
