"""End-to-end: the gateway viewer against the running stack.

The viewer is not started by ``just up``; the fixture starts it as ``just
viewer`` does.
"""

import subprocess

import httpx
import pytest

pytestmark = pytest.mark.e2e

VIEWER_URL = "http://localhost:8095"


@pytest.fixture(scope="module")
def viewer():
    command = ["docker", "compose", "--profile", "viewer", "up", "--detach", "--wait", "viewer"]
    subprocess.run(command, capture_output=True, timeout=120, check=True)  # noqa: S603
    with httpx.Client(base_url=VIEWER_URL, timeout=30) as client:
        yield client


def _run(viewer, bot):
    body = {"bot": bot, "origin": "http://origin:8080", "collection": "open-data", "limit": 3}
    answer = viewer.post("/api/run", json=body).json()
    assert answer["error"] is None
    return [r for r in answer["requests"] if "/files/open-data/open-data-" in r["url"]]


def test_viewer_runs_both_bots_and_shows_where_each_file_came_from(viewer):
    # Act: under allow, on a collection the channel holds
    checked_in = _run(viewer, "checked_in")
    not_checked_in = _run(viewer, "not_checked_in")

    # Assert: one goes to the channel with a token, the other is redirected there without one
    assert {(r["status"], r["host"], r["token"]) for r in checked_in} == {(200, "bulk:8000", True)}
    assert [(r["status"], r["host"]) for r in not_checked_in[:2]] == [
        (302, "origin:8080"),
        (200, "bulk:8000"),
    ]
    assert not any(r["token"] for r in not_checked_in)


def test_viewer_provider_view_checks_the_statement_against_the_ledger(viewer):
    # Act
    answer = viewer.get("/api/provider/toy-repo").json()

    # Assert
    assert answer["check"] is None
    assert answer["statement"]["lines"]
    assert answer["ledger"]["recent"]
