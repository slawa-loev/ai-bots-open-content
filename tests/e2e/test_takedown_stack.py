"""End-to-end: F5, the provider takes one file down and the bulk channel removes it.

The channel polls the gateway's takedown feed (every 5 s in compose), removes
the file from its snapshot and confirms. The test measures the time from the
takedown to the confirmation, as the gateway records it.

The file is ``open-data-0040.csv``, which no other test fetches. Taking it
down again in a later run changes nothing.
"""

import time

import pytest

pytestmark = pytest.mark.e2e

ITEM = "/files/open-data/open-data-0040.csv"
POLL_INTERVAL_SECONDS = 5


def _confirmed(admin, takedown_id: str) -> list[dict]:
    feed = admin.get("/takedowns").json()
    [takedown] = [t for t in feed["takedowns"] if t["id"] == takedown_id]
    return takedown["confirmations"]


def test_taken_down_file_leaves_the_channel_and_the_ledger_records_it(admin, bulk):
    # Act
    response = admin.post(
        "/admin/providers/toy-repo/takedowns",
        json={"collection": "open-data", "path": ITEM, "reason": "F5 demo"},
    )
    takedown_id = response.json()["id"]
    deadline = time.monotonic() + POLL_INTERVAL_SECONDS + 10
    while not _confirmed(admin, takedown_id) and time.monotonic() < deadline:
        time.sleep(0.5)

    # Assert: confirmed within the poll interval, gone from the snapshot, in the ledger
    assert response.status_code in (200, 201)
    [confirmation] = _confirmed(admin, takedown_id)
    assert confirmation["channel"] == "surf"
    assert confirmation["seconds"] < POLL_INTERVAL_SECONDS + 5
    manifest = bulk.get("/toy-repo/open-data/manifest.json").json()
    assert ITEM not in [item["path"] for item in manifest["items"]]
    assert bulk.get("/toy-repo" + ITEM).status_code == 410
    entries = admin.get("/ledger").json()["entries"]
    assert any(
        e["kind"] == "takedown.confirmed" and e["data"]["takedown"] == takedown_id for e in entries
    )
    print(f"confirmed {confirmation['seconds']:.1f} s after the takedown")  # the F5 delay, with -s


def test_harvest_after_a_takedown_leaves_the_file_out(admin, bulk, harvest):
    # Arrange
    admin.post(
        "/admin/providers/toy-repo/takedowns",
        json={"collection": "open-data", "path": ITEM, "reason": "F5 demo"},
    )

    # Act: the origin still has the file; only the provider can remove it there
    code, results = harvest("--only", "toy-repo/open-data")

    # Assert
    assert code == 0
    assert results[-1]["taken_down"] >= 1
    manifest = bulk.get("/toy-repo/open-data/manifest.json").json()
    assert ITEM not in [item["path"] for item in manifest["items"]]
