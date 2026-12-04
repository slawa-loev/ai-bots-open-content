"""End-to-end: the S1 crawler in the Docker network, and the replay demo (F1).

The crawler runs with ``docker compose run``, so the RSL and licence server URLs
(``http://gateway:8000/...``) resolve as they would for a real bot. The origin's
access log shows which file requests reached the origin, by bot client ID.
"""

import json
import os
import subprocess
import time
from pathlib import Path

import httpx
import pytest

from dabgw.crypto.dpop import create_proof
from dabgw.crypto.keys import generate_key

pytestmark = pytest.mark.e2e

BLOCK_PORT = 8082
GATEWAY_URL = os.environ.get("DABGW_E2E_GATEWAY", "http://localhost:8100")
ACCESS_LOG = Path(__file__).parents[2] / "var" / "log" / "origin" / "access.log"
CHANNEL_MANIFEST = "http://bulk:8000/toy-repo/open-data/manifest.json"
TRACE_FILE = Path(__file__).parents[2] / "var" / "trace" / "steps.jsonl"


def _crawl(collection: str, limit: int, *flags: str) -> dict:
    command = ["docker", "compose", "run", "--rm", "--quiet-pull", "crawler"]
    args = [f"http://origin:{BLOCK_PORT}", collection, "--limit", str(limit), "--print-token"]
    result = subprocess.run(  # noqa: S603 - fixed command, test input only
        [*command, *args, *flags], capture_output=True, text=True, timeout=120, check=True
    )
    return json.loads(result.stdout.strip().splitlines()[-1])


def _origin_file_requests(client_id: str) -> int:
    # Lines written before the edge logged the bot have no "bot" field.
    entries = (json.loads(line) for line in ACCESS_LOG.read_text().splitlines() if line)
    return sum(1 for e in entries if e.get("bot") == client_id and e["uri"].startswith("/files/"))


def _totals(client_id: str) -> list[dict]:
    totals = httpx.get(GATEWAY_URL + "/reports").json()["totals"]
    return [t for t in totals if t["client_id"] == client_id]


@pytest.fixture(scope="module")
def open_data_crawl():
    return _crawl("open-data", limit=10)


def test_crawler_open_data_comes_from_bulk_channel_not_origin(open_data_crawl):
    # Assert: S1, the mirrorable collection, fetched from the channel's copy
    assert open_data_crawl["client_id"].startswith("bot-")
    assert open_data_crawl["source"] == CHANNEL_MANIFEST
    assert open_data_crawl["statuses"] == {"200": 10}
    assert _origin_file_requests(open_data_crawl["client_id"]) == 0


def test_crawler_with_giveback_reads_the_change_feed():
    # Act: S2, commit to open-data's first give-back offer, then crawl
    report = _crawl("open-data", 2, "--giveback")

    # Assert
    assert report["commitment"].startswith("gb-")
    assert report["changes"] > 0
    assert report["statuses"] == {"200": 2}


def test_crawler_origin_only_is_served_under_block_rule():
    # Act: the same crawl without the channel, for comparison
    report = _crawl("open-data", 10, "--origin-only")

    # Assert: block rule refuses declared bots without a token; this one has one
    assert report["source"] == f"http://origin:{BLOCK_PORT}/metadata/open-data.json"
    assert report["statuses"] == {"200": 10}
    assert _origin_file_requests(report["client_id"]) == 10


def test_crawler_green_oa_is_served_at_origin_under_block_rule():
    # Act: S4, the not-mirrorable collection, fetched at the origin with a token
    report = _crawl("green-oa", limit=5)

    # Assert
    assert report["source"] == f"http://origin:{BLOCK_PORT}/metadata/green-oa.json"
    assert report["statuses"] == {"200": 5}
    assert _origin_file_requests(report["client_id"]) == 5


def test_channel_reports_crawlers_usage_to_gateway(open_data_crawl):
    # Arrange: the channel reports every 2 seconds
    client_id = open_data_crawl["client_id"]
    deadline = time.monotonic() + 10
    while not _totals(client_id) and time.monotonic() < deadline:
        time.sleep(0.5)

    # Act
    totals = _totals(client_id)

    # Assert
    assert len(totals) == 1
    assert totals[0]["provider"] == "toy-repo"
    assert totals[0]["collection"] == "open-data"
    assert totals[0]["channel"] == "surf"
    assert totals[0]["files_served"] == 10


def test_replayed_token_with_another_key_is_refused(open_data_crawl):
    # Arrange: F1, the token copied to a machine that has its own key, not the crawler's
    # (the edge's refusal of a missing proof is asserted in test_edge_rules)
    token = open_data_crawl["token"]
    url = f"http://localhost:{BLOCK_PORT}/files/open-data/open-data-0001.csv"
    proof = create_proof(generate_key(), "GET", url, access_token=token)

    # Act
    response = httpx.get(url, headers={"Authorization": f"License {token}", "DPoP": proof})

    # Assert
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"].startswith("License")


def _compose(*args: str) -> str:
    command = ["docker", "compose", "run", "--rm", "--quiet-pull", *args]
    return subprocess.run(  # noqa: S603 - fixed command, test input only
        command, capture_output=True, text=True, timeout=120, check=True
    ).stdout


def test_trace_shows_the_edge_serving_the_token_lane_and_step_reproduces_a_fetch():
    # Arrange: green-oa has no channel copy, so the files come from the origin
    _compose(
        "crawler", f"http://origin:{BLOCK_PORT}", "green-oa", "--limit", "1", "--trace", "/trace"
    )
    steps = [json.loads(line) for line in TRACE_FILE.read_text().splitlines()]
    fetched = steps[-1]

    # Act
    [again] = json.loads(
        _compose("--entrypoint", "python", "crawler", "-m", "dabgw.bots.step", "fetch")
    )

    # Assert
    assert fetched["edge"] == {"lane": "token", "rule": "block"}
    assert fetched["reproduce"] == f"just step fetch {fetched['request']['url']}"
    assert again["response"]["status"] == 200
    assert (
        again["decoded"]["dpop_proof"]["claims"]["jti"]
        != fetched["decoded"]["dpop_proof"]["claims"]["jti"]
    )
