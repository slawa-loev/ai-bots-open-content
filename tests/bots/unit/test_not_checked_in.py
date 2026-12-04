"""Unit tests for the not-checked-in bot."""

import json

import httpx

from dabgw.bots.not_checked_in import crawl, main

START = "http://origin:8080/files/open-data/"
LISTING = (
    '<html><body><a href="../">../</a>'
    '<a href="open-data-0001.csv">open-data-0001.csv</a>'
    '<a href="open-data-0002.csv">open-data-0002.csv</a>'
    '<a href="http://elsewhere/x.csv">x</a></body></html>'
)


def _origin(
    robots: str = "User-agent: *\nAllow: /\n", *, redirect: str = "", limit: str = ""
) -> httpx.Client:
    """A fake origin with one listing page.

    Files whose name holds ``redirect`` go to the channel; those whose name holds ``limit`` get 429.
    """

    pages = {
        "/robots.txt": httpx.Response(200, text=robots),
        "/files/open-data/": httpx.Response(200, html=LISTING),
    }

    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if request.url.host == "bulk":
            return httpx.Response(200, content=b"copy")
        if path in pages:
            return pages[path]
        if limit and limit in path:
            return httpx.Response(429)
        if redirect and redirect in path:
            return httpx.Response(302, headers={"Location": f"http://bulk:8000/toy-repo{path}"})
        if path.startswith("/files/open-data/"):
            return httpx.Response(200, content=b"file")
        return httpx.Response(404)

    return httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=True)


def test_crawl_follows_listing_links_below_the_start_and_fetches_each_file():
    # Act
    report = crawl(_origin(), START, user_agent="GPTBot/1.2", limit=10)

    # Assert
    assert (report.pages, report.statuses, report.served_by) == (1, {200: 2}, {"origin:8080": 2})


def test_crawl_redirected_file_is_counted_for_the_host_that_served_it():
    # Act
    report = crawl(_origin(redirect="0002"), START, user_agent="GPTBot/1.2", limit=10)

    # Assert
    assert report.served_by == {"origin:8080": 1, "bulk:8000": 1}


def test_crawl_refused_file_is_counted_by_status_but_not_as_served():
    # Act
    report = crawl(_origin(limit="0002"), START, user_agent="GPTBot/1.2", limit=10)

    # Assert
    assert (report.statuses, report.served_by) == ({200: 1, 429: 1}, {"origin:8080": 1})


def test_crawl_robots_disallow_for_its_agent_skips_the_files():
    # Arrange
    robots = "User-agent: GPTBot\nDisallow: /files/open-data/open-data-0001\n"

    # Act
    report = crawl(_origin(robots), START, user_agent="GPTBot/1.2", limit=10)

    # Assert
    assert (report.statuses, report.disallowed) == ({200: 1}, 1)


def test_crawl_limit_caps_files():
    # Act
    report = crawl(_origin(), START, user_agent="GPTBot/1.2", limit=1)

    # Assert
    assert report.statuses == {200: 1}


def test_main_prints_json_report(monkeypatch, capsys):
    # Arrange
    client = _origin()
    monkeypatch.setattr("dabgw.bots.not_checked_in.httpx.Client", lambda **_: client)

    # Act
    main([START, "--user-agent", "GPTBot/1.2"])

    # Assert
    assert json.loads(capsys.readouterr().out)["statuses"] == {"200": 2}
