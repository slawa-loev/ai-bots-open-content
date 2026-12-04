"""Published IP ranges of bots, to check the identity a User-Agent claims.

    python -m dabgw.peil.ranges DIR

Downloads the range file of each bot in ``RANGE_URLS`` to ``DIR/<bot>.json``.
Run it once, near the end of the log period, then pass ``--ranges DIR`` to
``dabgw.peil.report``. The report runs offline; only this command uses the
network.

All files share Google's format: ``{"creationTime": ..., "prefixes":
[{"ipv4Prefix": ...} | {"ipv6Prefix": ...}]}``. Every URL was checked on
2026-11-04. Operators change their ranges; a request from an address that left
a range before the download counts as unverified.

Not covered: bots that publish no ranges (among them ClaudeBot, Amazonbot,
YandexBot and Baiduspider at the time of writing). Their claims stay
unchecked in the report.
"""

import argparse
import ipaddress
import json
import sys
import urllib.request
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

Network = ipaddress.IPv4Network | ipaddress.IPv6Network

RANGE_URLS = {
    "Googlebot": "https://developers.google.com/static/search/apis/ipranges/googlebot.json",
    "bingbot": "https://www.bing.com/toolbox/bingbot.json",
    "GPTBot": "https://openai.com/gptbot.json",
    "OAI-SearchBot": "https://openai.com/searchbot.json",
    "ChatGPT-User": "https://openai.com/chatgpt-user.json",
    "PerplexityBot": "https://www.perplexity.com/perplexitybot.json",
    "Applebot": "https://search.developer.apple.com/applebot.json",
    "CCBot": "https://index.commoncrawl.org/ccbot.json",
    "DuckDuckBot": "https://duckduckgo.com/duckduckbot.json",
}


@dataclass(frozen=True)
class Ranges:
    """Networks and file creation time per bot name."""

    networks: Mapping[str, tuple[Network, ...]]
    created: Mapping[str, str | None]

    @classmethod
    def load(cls, directory: Path) -> "Ranges":
        networks, created = {}, {}
        for path in sorted(directory.glob("*.json")):
            data = json.loads(path.read_text())
            networks[path.stem] = tuple(
                ipaddress.ip_network(p.get("ipv4Prefix") or p["ipv6Prefix"])
                for p in data["prefixes"]
            )
            created[path.stem] = data.get("creationTime")
        return cls(networks, created)

    def verify(self, name: str, ip: str) -> bool | None:
        """Whether the address lies in the bot's ranges; None if it has no range file."""
        if name not in self.networks:
            return None
        try:
            address = ipaddress.ip_address(ip)
        except ValueError:
            return False
        return any(address in network for network in self.networks[name])


def fetch(
    directory: Path,
    urls: Mapping[str, str] = RANGE_URLS,
    opener: Callable[..., Any] | None = None,
) -> list[str]:
    """Download each bot's range file over HTTPS; returns the bots that failed."""
    opener = opener or urllib.request.urlopen
    directory.mkdir(parents=True, exist_ok=True)
    failed = []
    for name, url in urls.items():
        try:
            if not url.startswith("https://"):
                raise ValueError(f"not an https URL: {url}")
            request = urllib.request.Request(url, headers={"User-Agent": "dabgw-peil/1"})  # noqa: S310 - https only
            with opener(request, timeout=30) as response:
                data = json.loads(response.read())
            count = len(data["prefixes"])
        except (OSError, ValueError, KeyError) as error:
            sys.stderr.write(f"{name}: failed ({error})\n")
            failed.append(name)
            continue
        (directory / f"{name}.json").write_text(json.dumps(data))
        sys.stderr.write(f"{name}: {count} prefixes\n")
    return failed


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Download bots' published IP ranges.")
    parser.add_argument("directory", type=Path, help="where to write <bot>.json")
    args = parser.parse_args(argv)
    sys.exit(1 if fetch(args.directory) else 0)


if __name__ == "__main__":
    main()
