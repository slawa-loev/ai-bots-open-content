"""The running Docker stack, as the demo sees it.

The demo runs on the host. It reaches the edge, the bulk channel and the
gateway on their published ports, and runs the bots and the harvest inside the
Docker network with ``docker compose run``, where the URLs in the RSL document
(``http://gateway:8000/...``) resolve as they do for a real bot.

What reached the origin comes from the edge's access log
(``var/log/origin/access.log``, one JSON object per request).
"""

import json
import subprocess
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from http import HTTPStatus
from pathlib import Path
from typing import Any

import httpx
from cryptography.hazmat.primitives.asymmetric import ec

from dabgw.crypto.keys import load_private_key

EDGE_PORTS = {"allow": 8080, "throttle": 8081, "block": 8082}
"""The edge's front ports, one per rule."""

COMPOSE_RUN = ["docker", "compose", "run", "--rm", "--quiet-pull"]


@dataclass(frozen=True)
class Ran:
    """A finished command: exit code, standard output and standard error."""

    code: int
    out: str
    err: str


Runner = Callable[[list[str]], Ran]


def run_command(command: list[str]) -> Ran:
    """Run ``command`` and wait for it (two minutes at most)."""
    result = subprocess.run(  # noqa: S603 - the demo's own fixed commands
        command, capture_output=True, text=True, timeout=120, check=False
    )
    return Ran(result.returncode, result.stdout, result.stderr)


class DemoError(Exception):
    """A step of the demo could not run, e.g. a bot exited with an error."""


@dataclass(frozen=True)
class Load:
    """What reached the origin: requests, files served (200) and bytes sent."""

    requests: int
    files: int
    bytes: int


def origin_load(entries: Iterable[dict[str, Any]]) -> Load:
    """Sum access log entries. A folder's page (``/files/x/``) is not a file.

    Examples
    --------
    >>> origin_load([
    ...     {"status": 200, "uri": "/files/a.csv", "bytes": 10},
    ...     {"status": 429, "uri": "/files/b.csv", "bytes": 5},
    ...     {"status": 200, "uri": "/robots.txt", "bytes": 3},
    ...     {"status": 200, "uri": "/files/x/", "bytes": 4},
    ... ])
    Load(requests=4, files=1, bytes=22)
    """
    entries = list(entries)
    files = [
        e
        for e in entries
        if e["status"] == HTTPStatus.OK
        and e["uri"].startswith("/files/")
        and not e["uri"].endswith("/")
    ]
    return Load(len(entries), len(files), sum(e["bytes"] for e in entries))


class Stack:
    """URLs, bots, the harvest, the origin's log and admin calls of the running stack.

    ``root`` is the repository, where ``just keys`` and the edge write to
    ``var/``. ``transport``, ``run``, ``clock`` and ``sleep`` replace HTTP,
    commands and time in tests.
    """

    def __init__(  # noqa: PLR0913 - every argument is a boundary tests replace
        self,
        *,
        root: Path = Path(),
        transport: httpx.BaseTransport | None = None,
        run: Runner = run_command,
        host: str = "http://localhost",
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.root = root
        self.clock = clock
        self.sleep = sleep
        self._transport = transport
        self.http = self.client()
        self._run = run
        self.edge = {rule: f"{host}:{port}" for rule, port in EDGE_PORTS.items()}
        self.bulk = f"{host}:8090"
        self.gateway = f"{host}:8100"

    def client(self, base_url: str = "") -> httpx.Client:
        """An HTTP client for the stack, relative to ``base_url``."""
        return httpx.Client(base_url=base_url, transport=self._transport, timeout=10)

    def _compose(self, args: list[str]) -> Ran:
        return self._run([*COMPOSE_RUN, *args])

    def crawl(
        self, collection: str, *flags: str, limit: int = 40, rule: str = "block"
    ) -> dict[str, Any]:
        """Run the checked-in bot (S1); return its report, with the token."""
        origin = f"http://origin:{EDGE_PORTS[rule]}"
        args = [origin, collection, "--limit", str(limit), "--print-token", *flags]
        ran = self._compose(["crawler", *args])
        if ran.code != 0:
            raise DemoError(f"the crawler failed: {ran.err.strip()}")
        return dict(json.loads(ran.out.strip().splitlines()[-1]))

    def not_checked_in(self, collection: str, user_agent: str, *, rule: str) -> dict[str, Any]:
        """Run the not-checked-in bot from the collection's folder page; return its report.

        It runs inside the Docker network, where the edge's redirect to
        ``http://bulk:8000`` resolves.
        """
        start = f"http://origin:{EDGE_PORTS[rule]}/files/{collection}/"
        return self._bot("not_checked_in", start, "--user-agent", user_agent)

    def _bot(self, name: str, *args: str) -> dict[str, Any]:
        """Run ``dabgw.bots.<name>`` in the crawler's image; return the report it prints last."""
        entrypoint = ["--no-deps", "--entrypoint", "python", "crawler", "-m", f"dabgw.bots.{name}"]
        ran = self._compose([*entrypoint, *args])
        if ran.code != 0:
            raise DemoError(f"the {name} bot failed: {ran.err.strip()}")
        return dict(json.loads(ran.out.strip().splitlines()[-1]))

    def step(self, *args: str, check: bool = True) -> Ran:
        """Run one crawler step with ``just step``; with ``check``, raise if it fails."""
        ran = self._compose(["--entrypoint", "python", "crawler", "-m", "dabgw.bots.step", *args])
        if check and ran.code != 0:
            raise DemoError(f"step {args[0]} failed: {ran.err.strip()}")
        return ran

    def harvest(self, *args: str) -> list[dict[str, Any]]:
        """Run the bulk harvest; return its lines (counts, ``refused`` or ``error``)."""
        ran = self._compose(["--no-deps", "harvest", *args])
        return [json.loads(line) for line in ran.out.splitlines() if line.startswith("{")]

    def log_size(self) -> int:
        """The number of requests the edge has logged so far."""
        return len(self._log())

    def origin_log(self, since: int = 0) -> list[dict[str, Any]]:
        """The access log entries after the first ``since``."""
        return self._log()[since:]

    def _log(self) -> list[dict[str, Any]]:
        lines = (self.root / "var" / "log" / "origin" / "access.log").read_text().splitlines()
        return [json.loads(line) for line in lines if line]

    def crawler_key(self) -> ec.EllipticCurvePrivateKey:
        """The crawler's private key, written by ``just keys``."""
        return load_private_key(self.root / "var" / "keys" / "crawler.key.pem")

    def admin(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        """Call a gateway admin endpoint with the token from ``just keys``; return the JSON."""
        env = (self.root / "var" / "keys" / "admin.env").read_text().strip()
        headers = {"X-Admin-Token": env.partition("=")[2]}
        response = self.http.request(method, self.gateway + path, headers=headers, **kwargs)
        return dict(response.raise_for_status().json())

    def wait(self, done: Callable[[], bool], timeout: float) -> float | None:
        """Check ``done`` every half second. Return the seconds until it held, or None."""
        started = self.clock()
        while not done():
            if self.clock() - started >= timeout:
                return None
            self.sleep(0.5)
        return self.clock() - started
