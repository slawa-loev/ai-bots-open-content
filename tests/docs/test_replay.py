from importlib import resources

from dabgw.docs.replay import BODY_LIMIT, RECORDED_COLLECTIONS, configs, page, trimmed

OPTIONS = {
    "origins": [
        {"url": "http://origin:8080", "rule": "allow"},
        {"url": "http://origin:8082", "rule": "block"},
    ],
    "collections": ["open-data", "green-oa", "dvnl-cc0"],
    "user_agents": [
        {"label": "GPTBot", "value": "GPTBot"},
        {"label": "Browser", "value": "Mozilla"},
    ],
    "providers": ["toy-repo"],
}


def test_configs_viewerOptions_coverEveryChoiceTheReplayOffers() -> None:
    found = configs(OPTIONS)

    assert len(found) == 2 * len(RECORDED_COLLECTIONS) * 2 * 2
    assert {
        "origin": "http://origin:8082",
        "collection": "green-oa",
        "user_agent": "Mozilla",
        "giveback": True,
    } in found


def test_trimmed_longTextBody_isCutButHeadersStay() -> None:
    row = {
        "request": {"headers": {"dpop": "x" * 900}, "body": None},
        "response": {"headers": {}, "body": "y" * (BODY_LIMIT + 100)},
    }

    run = trimmed({"requests": [row]})

    kept = run["requests"][0]
    assert kept["request"]["headers"]["dpop"] == "x" * 900
    assert kept["response"]["body"].startswith("y" * BODY_LIMIT + "\n…")


def test_page_viewer_loadsTheStubBeforeTheViewerScript() -> None:
    html = page("<head></head><body><script>viewer()</script></body>")

    assert html.index('<script src="replay.js"></script>') < html.index("<script>viewer()")


def test_viewer_page_hasTheElementsAndCallsTheStubRelieson() -> None:
    html = resources.files("dabgw.bots").joinpath("viewer.html").read_text()

    for needed in (
        'id="run-both"',
        'id="run-checked_in"',
        'id="run-not_checked_in"',
        'id="origin"',
        'id="collection"',
        'id="agent"',
        'id="giveback"',
        'id="limit"',
        '"/api/options"',
        '"/api/run"',
        "`/api/provider/",
        "\n<script>\n",
    ):
        assert needed in html, needed
