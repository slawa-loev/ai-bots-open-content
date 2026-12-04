"""Not-checked-in bot: a declared AI crawler that knows nothing of DAB.

It behaves as AI crawlers do today, without the gateway. Scenarios S3 and S6
and demo F2 (doc 10) run it; the checked-in bot (``dabgw.bots.checked_in``)
is what the gateway would like a bot to do instead.

1. Read ``/robots.txt`` and obey ``Allow`` and ``Disallow`` for its user agent.
   Other lines (``License:``, ``Content-Signal``, ``Content-Usage``) mean
   nothing to it.
2. Start at a page and follow its links on the same host, below the start URL.
   The toy origin lists each collection's files as a page (nginx ``autoindex``).
3. Fetch every file it finds, as fast as it can, and follow redirects as HTTP
   clients do by default. The edge's 302 to the bulk channel's copy (S6) takes
   it there without it knowing.

It never reads the RSL document, the directory or a ``Link`` header, never
checks in and sends no token. Run it inside the Docker network, where the
redirect to ``http://bulk:8000`` resolves::

    docker compose run --rm --no-deps --entrypoint python crawler \\
        -m dabgw.bots.not_checked_in http://origin:8080/files/open-data/ --user-agent GPTBot/1.2

Assumptions: a real crawler finds files through landing pages and sitemaps,
not a directory listing; how it finds a URL does not change how the edge
answers it. It does not read the channel host's ``robots.txt`` after a redirect.
"""

import argparse
import json
from collections import Counter
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import httpx

DEFAULT_USER_AGENT = "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; GPTBot/1.2)"


@dataclass(frozen=True)
class CrawlReport:
    """Pages read, the final status per file, files served per host, URLs robots.txt kept it from."""

    pages: int
    statuses: dict[int, int]
    served_by: dict[str, int]
    disallowed: int


class _Links(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.hrefs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        href = dict(attrs).get("href")
        if tag == "a" and href:
            self.hrefs.append(href)


def _robots(client: httpx.Client, start: str, headers: dict[str, str]) -> RobotFileParser:
    robots = RobotFileParser()
    response = client.get(urljoin(start, "/robots.txt"), headers=headers)
    robots.parse(response.text.splitlines() if response.status_code == httpx.codes.OK else [])
    return robots


def crawl(client: httpx.Client, start: str, *, user_agent: str, limit: int) -> CrawlReport:
    """Fetch up to ``limit`` files linked from ``start``; a URL ending in ``/`` is a page."""
    headers = {"User-Agent": user_agent}
    robots = _robots(client, start, headers)
    queue, seen = [start], {start}
    pages = disallowed = 0
    statuses: Counter[int] = Counter()
    served_by: Counter[str] = Counter()
    while queue and statuses.total() < limit:
        url = queue.pop(0)
        if not robots.can_fetch(user_agent, url):
            disallowed += 1
            continue
        response = client.get(url, headers=headers)
        if url.endswith("/"):
            pages += 1
            parser = _Links()
            parser.feed(response.text)
            links = [urljoin(url, href) for href in parser.hrefs]
            fresh = [link for link in links if link.startswith(start) and link not in seen]
            seen.update(fresh)
            queue += fresh
            continue
        statuses[response.status_code] += 1
        if response.status_code == httpx.codes.OK:
            served_by[response.url.netloc.decode()] += 1
    return CrawlReport(pages, dict(statuses), dict(served_by), disallowed)


def main(argv: list[str] | None = None) -> None:
    """Command line entry point; prints the report as JSON."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("start", help="page to start at, e.g. http://origin:8080/files/open-data/")
    parser.add_argument("--user-agent", default=DEFAULT_USER_AGENT)
    parser.add_argument("--limit", type=int, default=100)
    args = parser.parse_args(argv)
    with httpx.Client(timeout=10, follow_redirects=True) as client:
        report = crawl(client, args.start, user_agent=args.user_agent, limit=args.limit)
    print(json.dumps(asdict(report)))  # noqa: T201


if __name__ == "__main__":  # pragma: no cover
    main()
