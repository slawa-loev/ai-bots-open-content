"""End-to-end: F4, a revoked bot's live token at the origin and the bulk channel.

The edge's verifier and the channel check tokens offline. They learn of a
revocation when they poll the gateway's list (every 10 s in compose), so a
live token keeps working until then. The test measures that delay.
"""

import json
import subprocess
import time
from pathlib import Path

import httpx
import pytest

from dabgw.crypto.dpop import create_proof
from dabgw.crypto.keys import load_private_key
from dabgw.spec.revocations import REVOKED

pytestmark = pytest.mark.e2e

CRAWLER_KEY = Path(__file__).parents[2] / "var" / "keys" / "crawler.key.pem"
ORIGIN_FILE = "http://localhost:8082/files/open-data/open-data-0001.csv"
CHANNEL_FILE = "http://localhost:8090/toy-repo/files/open-data/open-data-0001.csv"
POLL_INTERVAL_SECONDS = 10


def _crawl() -> dict:
    command = ["docker", "compose", "run", "--rm", "--quiet-pull", "crawler"]
    args = ["http://origin:8082", "open-data", "--limit", "1", "--print-token"]
    result = subprocess.run(  # noqa: S603 - fixed command, test input only
        [*command, *args], capture_output=True, text=True, timeout=120, check=True
    )
    return json.loads(result.stdout.strip().splitlines()[-1])


def _get(url: str, token: str) -> httpx.Response:
    proof = create_proof(load_private_key(CRAWLER_KEY), "GET", url, access_token=token)
    return httpx.get(url, headers={"Authorization": f"License {token}", "DPoP": proof})


def _refused(response: httpx.Response) -> bool:
    return response.status_code == 401 and REVOKED in response.headers["WWW-Authenticate"]


def test_revoked_bots_live_token_is_refused_at_origin_and_channel_after_the_next_poll(admin):
    # Arrange: S1's crawler and its live token, served at both places
    report = _crawl()
    token = report["token"]
    assert _get(ORIGIN_FILE, token).status_code == 200
    assert _get(CHANNEL_FILE, token).status_code == 200

    # Act
    revoked_at = time.monotonic()
    response = admin.put(
        f"/admin/bots/{report['client_id']}/revocation", json={"reason": "F4 demo"}
    )
    refused = {"origin": None, "channel": None}
    while None in refused.values() and time.monotonic() - revoked_at < POLL_INTERVAL_SECONDS + 5:
        for name, url in (("origin", ORIGIN_FILE), ("channel", CHANNEL_FILE)):
            if refused[name] is None and _refused(_get(url, token)):
                refused[name] = time.monotonic() - revoked_at
        time.sleep(0.5)

    # Assert
    assert response.status_code == 200
    assert refused["origin"] is not None, "the edge still serves the revoked bot"
    assert refused["channel"] is not None, "the channel still serves the revoked bot"
    listed = [bot["client_id"] for bot in admin.get("/revocations").json()["revoked"]]
    assert report["client_id"] in listed
    print(f"refused {refused} seconds after the revocation")  # the F4 delay, with -s
