"""Integration test: the viewer runs bots and shows what the provider is told.

Fixtures (in-process gateway and channel, fake origin) are in conftest.py.
"""

from contextlib import nullcontext
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from dabgw.bots.viewer import create_app

ORIGIN = "http://origin:8082"
ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture
def viewer(client, identity):
    app = create_app(identity=identity, http=lambda: nullcontext(client))
    return TestClient(app)


def test_page_is_served_as_html(viewer):
    # Act
    response = viewer.get("/")

    # Assert
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "<title>Gateway viewer</title>" in response.text


def test_options_offer_origins_collections_agents_and_providers(viewer):
    # Act
    options = viewer.get("/api/options").json()

    # Assert
    assert [o["rule"] for o in options["origins"]] == ["allow", "throttle", "block"]
    assert "green-oa" in options["collections"]
    assert [a["label"].split(":")[0] for a in options["user_agents"]] == ["GPTBot", "Browser"]
    assert options["providers"] == ["toy-repo"]


def _run(viewer, bot, collection="open-data", **extra):
    body = {"bot": bot, "origin": ORIGIN, "collection": collection, **extra}
    return viewer.post("/api/run", json=body)


def test_run_not_checked_in_records_each_request_up_to_the_refused_folder_page(viewer):
    # Act: the fake origin applies the block rule to every request without a token
    answer = _run(viewer, "not_checked_in").json()

    # Assert
    rows = [(r["url"], r["status"], r["token"]) for r in answer["requests"]]
    assert rows == [
        (f"{ORIGIN}/robots.txt", 200, False),
        (f"{ORIGIN}/files/open-data/", 403, False),
    ]
    assert answer["summary"]["pages"] == 1
    assert answer["error"] is None


def test_run_checked_in_records_the_token_path_and_hides_the_token(viewer):
    # Act
    answer = _run(viewer, "checked_in", "green-oa", limit=2).json()

    # Assert
    files = [r for r in answer["requests"] if "/files/" in r["url"]]
    assert [(r["status"], r["token"], r["host"]) for r in files] == [(200, True, "origin:8082")] * 2
    assert answer["summary"]["statuses"] == {"200": 2}
    assert "token" not in answer["summary"]


def test_run_keeps_each_request_and_response_with_the_token_decoded(viewer):
    # Act
    answer = _run(viewer, "checked_in", "green-oa", limit=1).json()

    # Assert
    [issued] = [r for r in answer["requests"] if r["url"].endswith("/token")]
    assert issued["request"]["headers"]["authorization"] == "Basic <redacted>"
    assert issued["response"]["body"]["access_token"]
    assert "jkt" in issued["decoded"]["licence_token"]["claims"]["cnf"]
    [fetched] = [r for r in answer["requests"] if "/files/" in r["url"]]
    assert fetched["decoded"]["dpop_proof"]["claims"]["htu"] == fetched["url"]


def test_run_checked_in_with_giveback_commits_before_the_token(viewer):
    # Act
    answer = _run(viewer, "checked_in", "open-data", limit=1, giveback=True).json()

    # Assert
    paths = [r["url"].split("/", 3)[3] for r in answer["requests"]]
    assert paths.index("giveback/toy-repo/commitments") < paths.index("olp/toy-repo/token")
    assert answer["summary"]["commitment"]


def test_run_checked_in_that_fails_keeps_the_requests_so_far(viewer):
    # Act
    answer = _run(viewer, "checked_in", "no-such-collection").json()

    # Assert
    assert answer["error"]
    assert answer["requests"][0]["url"] == f"{ORIGIN}/robots.txt"
    assert answer["summary"] is None


def test_run_unknown_bot_answers_422(viewer):
    # Act / Assert
    assert _run(viewer, "scraper").status_code == 422


def test_run_on_an_origin_other_than_the_three_ports_answers_422(viewer):
    # Arrange
    body = {"bot": "not_checked_in", "origin": "http://example.org", "collection": "open-data"}

    # Act / Assert
    assert viewer.post("/api/run", json=body).status_code == 422


def test_provider_shows_the_statement_checked_against_the_ledger(viewer):
    # Arrange
    _run(viewer, "checked_in", "green-oa", limit=1)

    # Act
    answer = viewer.get("/api/provider/toy-repo").json()

    # Assert
    assert answer["check"] is None
    assert [line["collection"] for line in answer["statement"]["lines"]] == ["green-oa"]
    assert "token.issued" in [entry["kind"] for entry in answer["ledger"]["recent"]]
    assert answer["takedowns"] == []


def test_provider_unknown_to_the_gateway_answers_404(viewer):
    # Act / Assert
    assert viewer.get("/api/provider/nobody").status_code == 404


def test_healthz_answers_ok(viewer):
    # Act / Assert
    assert viewer.get("/healthz").json() == {"status": "ok"}


def test_viewer_without_arguments_reads_its_settings_from_the_environment(
    bot_key, tmp_path, monkeypatch
):
    # Arrange
    monkeypatch.setenv("DABGW_BOT_KEY_FILE", str(tmp_path / "crawler.key.pem"))
    monkeypatch.setenv("DABGW_TERMS_DIR", str(ROOT / "fixtures" / "terms"))
    viewer = TestClient(create_app())

    # Act
    options = viewer.get("/api/options").json()

    # Assert
    assert "open-data" in options["collections"]
