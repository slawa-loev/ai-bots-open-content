"""End-to-end: real DataverseNL datasets, from the origin through the bulk channel (M3b).

``just up`` copies the snapshot in ``fixtures/dataversenl/`` into the origin
and harvests it into the channel. The crawler checks in and fetches each
collection from the channel. With its token and key, the test then checks
every channel copy against the checksum DataverseNL publishes for the file.
"""

import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from dabgw.crypto.dpop import create_proof
from dabgw.crypto.keys import load_private_key

pytestmark = pytest.mark.e2e

BLOCK_PORT = 8082
CRAWLER_KEY = Path(__file__).parents[2] / "var" / "keys" / "crawler.key.pem"
# The fixture's hashes are DataverseNL's checksum type.
HASHES = {"SHA-1": hashlib.sha1, "MD5": hashlib.md5}


def _crawl(collection: str) -> dict:
    command = ["docker", "compose", "run", "--rm", "--quiet-pull", "crawler"]
    args = [f"http://origin:{BLOCK_PORT}", collection, "--print-token"]
    result = subprocess.run(  # noqa: S603 - fixed command, test input only
        [*command, *args], capture_output=True, text=True, timeout=120, check=True
    )
    return json.loads(result.stdout.strip().splitlines()[-1])


@pytest.mark.parametrize("collection", ["dvnl-cc0", "dvnl-cc-by"])
def test_real_data_comes_from_the_channel_and_matches_dataverse_checksums(origin, bulk, collection):
    # Arrange
    index = origin.get(f"/metadata/{collection}.json").json()
    key = load_private_key(CRAWLER_KEY)

    # Act
    report = _crawl(collection)

    # Assert: the crawler took every file from the channel
    assert report["source"] == f"http://bulk:8000/toy-repo/{collection}/manifest.json"
    assert report["statuses"] == {"200": len(index["items"])}
    for item in index["items"]:
        upstream = item["upstream"]
        url = str(bulk.base_url.join("/toy-repo" + item["path"]))
        proof = create_proof(key, "GET", url, access_token=report["token"])
        headers = {"Authorization": f"License {report['token']}", "DPoP": proof}
        response = bulk.get(url, headers=headers)
        assert response.status_code == 200, item["path"]
        digest = HASHES[upstream["checksum_type"]](response.content).hexdigest()
        assert digest == upstream["checksum"], upstream["url"]
