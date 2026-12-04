"""End-to-end: the SURF bulk channel serves the harvested snapshot.

``just up`` harvests open-data into the channel. A bot with a token for the
channel fetches files from it instead of the origin. The harvest job runs again
with ``docker compose run``, and the channel reports to the gateway with its secret.
"""

import hashlib
import os
import subprocess
import time

import httpx
import jwt
import pytest

from dabgw.crypto.dpop import create_proof
from dabgw.crypto.keys import generate_key
from support import basic_auth

pytestmark = pytest.mark.e2e

GATEWAY_URL = os.environ.get("DABGW_E2E_GATEWAY", "http://localhost:8100")
REPORT_WAIT_SECONDS = 3  # the channel reports every 2 s in compose
OPEN_DATA_ITEMS = 39  # 40 files; item 38 has its own non-open licence and is not harvested
ANONYMOUS_REFILL_SECONDS = 5  # the proxy refills 5 requests a second; a burst is 20


def _get(bulk, path, token, key):
    url = str(bulk.base_url.join(path))
    proof = create_proof(key, "GET", url, access_token=token)
    return bulk.get(path, headers={"Authorization": f"License {token}", "DPoP": proof})


def test_manifest_lists_the_harvested_collection(bulk, taken_down):
    # Act
    manifest = bulk.get("/toy-repo/open-data/manifest.json").json()

    # Assert
    assert (manifest["channel"], len(manifest["items"])) == (
        "surf",
        OPEN_DATA_ITEMS - taken_down("open-data"),
    )


def test_file_with_channel_token_matches_manifest_checksum(bulk, mint_token):
    # Arrange
    key = generate_key()
    item = bulk.get("/toy-repo/open-data/manifest.json").json()["items"][0]
    token = mint_token(key)

    # Act
    response = _get(bulk, "/toy-repo" + item["path"], token, key)

    # Assert
    assert response.status_code == 200
    assert hashlib.sha256(response.content).hexdigest() == item["sha256"]


def test_file_without_token_is_served_with_canonical_and_licence_links(bulk):
    # Arrange
    item = bulk.get("/toy-repo/open-data/manifest.json").json()["items"][0]

    # Act
    response = bulk.get("/toy-repo" + item["path"])

    # Assert
    assert response.status_code == 200
    assert hashlib.sha256(response.content).hexdigest() == item["sha256"]
    assert response.headers["link"] == (
        f'<http://origin:8080{item["path"]}>; rel="canonical", <{item["licence"]}>; rel="license"'
    )


def test_anonymous_burst_is_answered_with_429_and_retry_after(bulk):
    # Arrange: the proxy allows a burst of 20 on top of the request itself
    path = "/toy-repo/files/open-data/open-data-0001.csv"
    time.sleep(ANONYMOUS_REFILL_SECONDS)

    # Act
    responses = [bulk.get(path) for _ in range(60)]

    # Assert
    statuses = [r.status_code for r in responses]
    assert statuses[:20] == [200] * 20
    assert 429 in statuses
    limited = responses[statuses.index(429)]
    assert limited.headers["retry-after"] == "1"
    assert limited.headers["content-type"] == "application/json"
    assert limited.json()["error"] == "slow_down"


def test_requests_with_a_token_are_not_limited_like_anonymous_ones(bulk, mint_token):
    # Arrange
    key = generate_key()
    token = mint_token(key)
    path = "/toy-repo/files/open-data/open-data-0001.csv"

    # Act
    statuses = [_get(bulk, path, token, key).status_code for _ in range(60)]

    # Assert
    assert statuses == [200] * 60


def test_file_the_channel_never_held_is_not_found(bulk):
    # Arrange: an earlier test empties the bucket for requests without a token
    time.sleep(ANONYMOUS_REFILL_SECONDS)

    # Act
    response = bulk.get("/toy-repo/files/open-data/no-such-file.csv")

    # Assert
    assert response.status_code == 404


def test_file_with_token_for_other_audience_is_refused(bulk, mint_token):
    # Arrange
    key = generate_key()
    token = mint_token(key, aud=("urn:dabgw:network:other",))

    # Act
    response = _get(bulk, "/toy-repo/files/open-data/open-data-0001.csv", token, key)

    # Assert
    assert response.status_code == 401
    assert "audience" in response.json()["error_description"]


def test_change_feed_starts_with_creates(bulk, mint_token):
    # Arrange: any valid token covering the collection may read the change feed (S2)
    key = generate_key()
    token = mint_token(key)

    # Act
    feed = _get(bulk, "/toy-repo/open-data/changes.json", token, key).json()

    # Assert
    assert feed["changes"][0]["op"] == "create"
    assert feed["last_seq"] >= OPEN_DATA_ITEMS


def test_usage_of_token_the_gateway_never_issued_is_not_counted(bulk, mint_token):
    # Arrange: hand-minted tokens have IDs the gateway has no record of
    key = generate_key()
    token = mint_token(key)
    client_id = jwt.decode(token, options={"verify_signature": False})["client_id"]
    _get(bulk, "/toy-repo/files/open-data/open-data-0001.csv", token, key)

    # Act: wait for the next report
    time.sleep(REPORT_WAIT_SECONDS)
    totals = httpx.get(GATEWAY_URL + "/reports").json()["totals"]

    # Assert
    assert client_id not in {t["client_id"] for t in totals}
    logs = subprocess.run(  # noqa: S603 - fixed command, test input only
        ["docker", "compose", "logs", "--since", "30s", "bulk-app"],  # noqa: S607 - docker on PATH
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    ).stdout
    assert "names an unknown token" in logs


def test_report_with_wrong_channel_secret_is_refused():
    # Act
    response = httpx.post(
        GATEWAY_URL + "/reports",
        json={"receipts": []},
        headers={"Authorization": basic_auth("surf", "guess")},
    )

    # Assert
    assert response.status_code == 401


def test_harvest_again_fetches_only_the_index(taken_down, harvest):
    # Act
    code, results = harvest()

    # Assert: the snapshot from `just up` is complete; nothing changed at the origin
    assert code == 0
    gone = taken_down("open-data")
    assert [(r["collection"], r["unchanged"], r["origin_requests"]) for r in results] == [
        ("open-data", OPEN_DATA_ITEMS - gone, 1),
        ("dvnl-cc0", 2, 1),
        ("dvnl-cc-by", 2, 1),
    ]
