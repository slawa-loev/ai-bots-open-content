"""End-to-end: scenario S5, a terms change while a bot holds a token.

The bot steps through S1 with ``just step``, the provider changes the terms of
open-data, and the bot's next token request is refused until it reads the RSL
document again. The test puts the original terms back at the end.
"""

import json
import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.e2e

FIXTURES = Path(__file__).parents[2] / "fixtures"
TERMS_URL = "/admin/providers/toy-repo/terms"


def _step(*args: str) -> subprocess.CompletedProcess[str]:
    command = ["docker", "compose", "run", "--rm", "--quiet-pull", "--entrypoint", "python"]
    return subprocess.run(  # noqa: S603 - fixed command, test input only
        [*command, "crawler", "-m", "dabgw.bots.step", *args],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )


@pytest.fixture
def original_terms_back(admin):
    yield
    admin.put(TERMS_URL, content=(FIXTURES / "terms" / "toy-repo.yaml").read_text())


def test_terms_change_refuses_the_old_licence_until_the_bot_reads_the_rsl_again(
    admin, original_terms_back
):
    # Arrange: a bot with a token under the current terms
    _step("start", "http://origin:8082", "open-data", "--limit", "1")
    for name in ("robots", "rsl", "metadata", "register", "token"):
        assert _step(name).returncode == 0, name
    variant = (FIXTURES / "terms-variants" / "toy-repo-s5.yaml").read_text()

    # Act: the provider changes the terms; the bot renews its token
    change = admin.put(TERMS_URL, content=variant)
    refused = _step("token")
    _step("rsl")
    _step("metadata")
    renewed = _step("token")

    # Assert
    assert change.status_code == 200
    assert refused.returncode != 0
    assert "read the RSL document again" in refused.stderr
    assert renewed.returncode == 0
    claims = json.loads(renewed.stdout)[0]["decoded"]["licence_token"]["claims"]
    assert claims["terms_version"] == change.json()["version"]
    assert claims["usages"] == ["ai-index", "ai-input", "search"]
    entries = admin.get("/ledger").json()["entries"]
    accepted = [
        e for e in entries if e["kind"] == "terms.accepted" and e["client_id"] == claims["sub"]
    ]
    assert [e["data"]["terms_version"] for e in accepted] == [
        change.json()["previous_version"],
        change.json()["version"],
    ]
