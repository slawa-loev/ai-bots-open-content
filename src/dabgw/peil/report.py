"""Aggregated report of bot traffic and robots.txt compliance from access logs.

    python -m dabgw.peil.report LOG [LOG ...] [--robots FILE] [--files REGEX] [--ranges DIR]

Reads nginx or Apache logs in the "combined" format, or in the ``peil`` format
from ``edge/peil/``, which adds the headers bots identify themselves with
(``Signature-Agent``, ``Signature-Input``, ``From``, ``Accept``, ``If-None-Match``,
``If-Modified-Since``) and the request time. Plain and ``.gz`` files are read.
Prints one JSON report to stdout and writes no files.

What it counts:

- ``classes``: successful GETs (2xx) per class (``ai-training``, ``ai-search``,
  ``ai-user``, ``ai-unstated``, ``search``, ``other-bot``, ``browser``) and path kind (``oai`` for an OAI-PMH request, ``file`` if the
  path matches ``--files``, else ``page``): requests, bytes and, for peil
  lines, milliseconds. Metadata harvesters have no class of their own, as their
  User-Agents are not published; their OAI-PMH requests show under ``oai``.
- ``days``: the same successful GETs per UTC date (``YYYY-MM-DD``) and class, as
  requests only: ``{"2026-10-02": {"ai-training": 12, "search": 3, ...}}``.
  Dates run in order and only days with at least one counted request appear; a
  reader that draws a time line reads a missing day as 0.
- ``bots``: every request per named bot, whatever its method or status. A
  refused request still shows that the bot tried. With ``--robots``,
  ``disallowed`` counts requests to paths the host's robots.txt denies that bot;
  without it, ``disallowed`` is null. ``signed``, ``sender`` and ``conditional``
  count requests with ``Signature-Agent``, ``From``, or ``If-None-Match`` /
  ``If-Modified-Since``; they are only meaningful for peil lines
  (``extended_lines``). With ``--ranges``, ``verified`` and ``unverified`` count
  requests whose address lies inside or outside the ranges the bot's operator
  publishes (see ``dabgw.peil.ranges``); they are null for bots without a
  range file. ``ranges`` lists the files used and their creation times.

Limits. A User-Agent is a claim: a bot that poses as a browser counts as a
browser, and anyone can send a bot's name; ``--ranges`` checks the name only
for operators that publish ranges. One robots.txt is applied to the
whole log period. Python's ``urllib.robotparser`` takes the first matching
rule in a group, where RFC 9309 takes the longest match; files that mix
overlapping ``Allow`` and ``Disallow`` lines may be judged differently.

Privacy: access logs hold IP addresses and ``From`` may hold an email address,
both personal data. The report holds only network prefixes (IPv4 /24, IPv6 /48)
and counts, never an address or a ``From`` value.
"""

import argparse
import gzip
import ipaddress
import json
import re
import sys
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, TextIO
from urllib.robotparser import RobotFileParser

from dabgw.peil.ranges import Ranges

FORMAT = "dabgw-peil/2"
DEFAULT_FILES = r"^/api/access/datafile/|/bitstreams?/|/download/"
CLASSES = (
    "ai-training",
    "ai-search",
    "ai-user",
    "ai-unstated",
    "search",
    "other-bot",
    "browser",
)
KINDS = ("oai", "file", "page")
# An OAI-PMH request names one of the protocol's six verbs in its query string.
_OAI = re.compile(
    r"(?:^|&)verb=(?:Identify|ListMetadataFormats|ListSets|ListIdentifiers|ListRecords|GetRecord)(?:&|$)"
)
TOP = 10

# Bots that name themselves as AI crawlers or AI fetchers, with the class of their use.
# Based on dabgw.spec.agents (without the PoC's demo bot and the robots.txt-only tokens
# Google-Extended and Applebot-Extended) plus OpenAI's search and user agents, kept here so
# the kit stands alone. Extend it from ai.robots.txt.
# A bot is in ai-training, ai-search or ai-user where its operator's own page states that
# one use, or by a judgement noted in docs/peil/code.md. Otherwise it is ai-unstated.
AI_BOTS = {
    "GPTBot": "ai-training",
    "OAI-SearchBot": "ai-search",
    "ChatGPT-User": "ai-user",
    "ClaudeBot": "ai-training",
    "CCBot": "ai-unstated",
    "PerplexityBot": "ai-search",
    "Bytespider": "ai-unstated",
    "meta-externalagent": "ai-training",
    "Amazonbot": "ai-unstated",
}
SEARCH_BOTS = ("Googlebot", "bingbot", "Applebot", "YandexBot", "Baiduspider", "DuckDuckBot")

_AI = re.compile("|".join(re.escape(name) for name in AI_BOTS), re.IGNORECASE)
_SEARCH = re.compile("|".join(re.escape(name) for name in SEARCH_BOTS), re.IGNORECASE)
_GENERIC = re.compile(
    r"[\w.-]*(?:bot|crawler|spider)[\w.-]*|curl|wget|python-requests|python-urllib|go-http-client",
    re.IGNORECASE,
)


def _quoted(name: str) -> str:
    return rf'"(?P<{name}>(?:[^"\\]|\\.)*)"'


_LINE = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] "(?P<method>\S+) (?P<path>\S+)[^"]*" '
    rf"(?P<status>\d{{3}}) (?P<size>\d+|-) {_quoted('referer')} {_quoted('ua')}"
    rf"(?: {_quoted('sig_agent')} {_quoted('sig_input')} {_quoted('sender')} "
    rf"{_quoted('accept')} {_quoted('inm')} {_quoted('ims')} (?P<took>[\d.]+))?"
)


@dataclass(frozen=True)
class Request:
    """One parsed log line. Holds the address only until it is reduced to a prefix."""

    ip: str
    time: datetime
    method: str
    path: str
    status: int
    size: int
    user_agent: str
    extended: bool
    signature_agent: str | None = None
    sender: bool = False
    conditional: bool = False
    ms: int | None = None


def _present(value: str | None) -> str | None:
    return None if value in (None, "", "-") else value


def _signature_agent(value: str | None) -> str | None:
    """The header is a quoted string; nginx logs its quotes as \\x22, Apache as \\"."""
    present = _present(value)
    return present and present.replace("\\x22", '"').replace('\\"', '"').strip('"')


def _ms(took: str) -> int:
    """nginx logs seconds with a decimal point; Apache's %{ms}T logs whole milliseconds."""
    return round(float(took) * 1000) if "." in took else int(took)


def parse(line: str) -> Request | None:
    """A combined or peil log line as a Request, or None if it does not parse."""
    match = _LINE.match(line)
    if match is None:
        return None
    took = match["took"]
    return Request(
        ip=match["ip"],
        time=datetime.strptime(match["time"], "%d/%b/%Y:%H:%M:%S %z"),
        method=match["method"],
        path=match["path"],
        status=int(match["status"]),
        size=0 if match["size"] == "-" else int(match["size"]),
        user_agent=match["ua"],
        extended=took is not None,
        signature_agent=_signature_agent(match["sig_agent"]),
        sender=_present(match["sender"]) is not None,
        conditional=bool(_present(match["inm"]) or _present(match["ims"])),
        ms=None if took is None else _ms(took),
    )


def classify(user_agent: str) -> tuple[str, str]:
    """Class and bot name a User-Agent claims, first match wins: AI bots, search, other-bot, browser."""
    match = _AI.search(user_agent)
    if match:
        found = match.group(0).lower()
        name = next(name for name in AI_BOTS if name.lower() == found)
        return AI_BOTS[name], name
    match = _SEARCH.search(user_agent)
    if match:
        found = match.group(0).lower()
        return "search", next(name for name in SEARCH_BOTS if name.lower() == found)
    if user_agent in ("", "-"):
        return "other-bot", "(empty)"
    match = _GENERIC.search(user_agent)
    if match:
        return "other-bot", match.group(0)
    return "browser", "browser"


def network(ip: str) -> str:
    """The IPv4 /24 or IPv6 /48 an address belongs to, or ``unknown``."""
    try:
        address = ipaddress.ip_address(ip)
    except ValueError:
        return "unknown"
    prefix = 24 if address.version == 4 else 48  # noqa: PLR2004 - IP version
    return str(ipaddress.ip_network(f"{address}/{prefix}", strict=False))


def robots_from_text(text: str) -> RobotFileParser:
    """A robots.txt parser loaded from the file's text."""
    parser = RobotFileParser()
    parser.parse(text.splitlines())
    return parser


class Peil:
    """Running totals that become the report."""

    def __init__(
        self,
        files: str = DEFAULT_FILES,
        robots: RobotFileParser | None = None,
        ranges: Ranges | None = None,
    ) -> None:
        self.files = re.compile(files)
        self.robots = robots
        self.ranges = ranges
        self.classes = {g: {k: Counter[str]() for k in KINDS} for g in CLASSES}
        self.days: dict[str, Counter[str]] = {}
        self.bots: dict[str, dict[str, Any]] = {}
        self.signature_agents: Counter[str] = Counter()
        self.networks = {g: Counter[str]() for g in CLASSES if g != "browser"}
        self.not_counted: Counter[str] = Counter()
        self.lines = Counter[str]()
        self.first: datetime | None = None
        self.last: datetime | None = None

    def add(self, request: Request) -> None:
        self.lines["parsed"] += 1
        self.lines["extended"] += request.extended
        self.first = min(filter(None, (self.first, request.time)))
        self.last = max(filter(None, (self.last, request.time)))
        group, name = classify(request.user_agent)
        if request.method == "GET" and 200 <= request.status < 300:  # noqa: PLR2004 - 2xx
            path, _, query = request.path.partition("?")
            kind = "oai" if _OAI.search(query) else "file" if self.files.search(path) else "page"
            cell = self.classes[group][kind]
            cell.update(requests=1, bytes=request.size, ms=request.ms or 0)
            day = request.time.astimezone(UTC).date().isoformat()
            self.days.setdefault(day, Counter[str]())[group] += 1
        else:
            self.not_counted[f"{request.method} {request.status}"] += 1
        if group != "browser":
            self._add_bot(group, name, request)

    def _add_bot(self, group: str, name: str, request: Request) -> None:
        checked = self.ranges is not None and name in self.ranges.networks
        bot = self.bots.setdefault(
            name,
            {
                "class": group,
                "requests": 0,
                "verified": 0 if checked else None,
                "unverified": 0 if checked else None,
                "disallowed": None if self.robots is None else 0,
                "fetched_robots": False,
                "signed": 0,
                "sender": 0,
                "conditional": 0,
            },
        )
        bot["requests"] += 1
        verdict = self.ranges.verify(name, request.ip) if self.ranges else None
        if verdict is not None:
            bot["verified" if verdict else "unverified"] += 1
        bot["signed"] += request.signature_agent is not None
        bot["sender"] += request.sender
        bot["conditional"] += request.conditional
        if request.path == "/robots.txt":
            bot["fetched_robots"] = True
        elif self.robots is not None:
            bot["disallowed"] += not self.robots.can_fetch(name, request.path)
        if request.signature_agent:
            self.signature_agents[request.signature_agent] += 1
        self.networks[group][network(request.ip)] += 1

    def report(self) -> dict[str, Any]:
        """The aggregated report: counts and network prefixes only."""
        bots = dict(sorted(self.bots.items(), key=lambda item: -item[1]["requests"]))
        return {
            "format": FORMAT,
            "first": self.first.isoformat() if self.first else None,
            "last": self.last.isoformat() if self.last else None,
            "parsed_lines": self.lines["parsed"],
            "unparsed_lines": self.lines["unparsed"],
            "extended_lines": self.lines["extended"],
            "robots_checked": self.robots is not None,
            "ranges": dict(self.ranges.created) if self.ranges else None,
            "classes": {
                g: {k: {f: c[f] for f in ("requests", "bytes", "ms")} for k, c in kinds.items()}
                for g, kinds in self.classes.items()
            },
            "days": {day: {g: c[g] for g in CLASSES} for day, c in sorted(self.days.items())},
            "bots": bots,
            "signature_agents": dict(self.signature_agents.most_common()),
            "networks": {g: dict(c.most_common(TOP)) for g, c in self.networks.items()},
            "not_counted": dict(self.not_counted.most_common()),
        }


def _open(path: Path) -> TextIO:
    if path.suffix == ".gz":
        return gzip.open(path, "rt", encoding="utf-8", errors="replace")
    return path.open(encoding="utf-8", errors="replace")


def read_lines(peil: Peil, lines: Iterable[str]) -> Peil:
    """Add log lines to the totals; a line that does not parse counts as unparsed."""
    for line in lines:
        request = parse(line)
        if request is None:
            peil.lines["unparsed"] += 1
        else:
            peil.add(request)
    return peil


def read(peil: Peil, logs: Iterable[Path]) -> Peil:
    """Add every line of the logs to the totals."""
    for log in logs:
        with _open(log) as handle:
            read_lines(peil, handle)
    return peil


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Peil report of bot traffic in access logs.")
    parser.add_argument("logs", nargs="+", type=Path, help="access log files, plain or .gz")
    parser.add_argument("--robots", type=Path, help="the host's robots.txt, to count violations")
    parser.add_argument(
        "--files", default=DEFAULT_FILES, help="regex for download paths (default: %(default)s)"
    )
    parser.add_argument(
        "--ranges", type=Path, help="directory from dabgw.peil.ranges, to verify bot claims"
    )
    args = parser.parse_args(argv)
    robots = robots_from_text(args.robots.read_text()) if args.robots else None
    ranges = Ranges.load(args.ranges) if args.ranges else None
    report = read(Peil(args.files, robots, ranges), args.logs).report()
    sys.stdout.write(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
