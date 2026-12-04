"""A fake stack for the demo, at its boundaries.

``FakeWorld`` answers HTTP on the published ports as the edge, the channel and
the gateway would, fakes ``docker compose run`` for the crawler, its steps and
the harvest, and writes the edge's access log, like the real stack. Its rules
are simplified: the throttle rule, and the block rule for undeclared bots,
serve two files and then answer 429. Revocations and takedowns take effect
after a lag on the world's own clock, which only ``sleep`` moves.
"""

import json
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx
import jwt
import pytest

from dabgw.bulk.domain import Manifest
from dabgw.crypto.keys import generate_key, public_jwk, write_keypair
from dabgw.demo.numbers import EDGE_CONFIG, SHARED_CHECKS, VERIFIER
from dabgw.demo.scenes import TERMS
from dabgw.demo.stack import COMPOSE_RUN, Ran, Stack
from dabgw.gateway.application.licensing import Signer
from dabgw.spec.index import CollectionIndex, IndexItem
from dabgw.spec.revocations import REVOKED
from dabgw.spec.tokens import NETWORK_AUDIENCE, issue_license_token
from support import bot_confirmation, license_claims

ITEMS = [f"/files/open-data/open-data-000{n}.csv" for n in (1, 2, 3)]
DECLARED = ("ExampleAIBot", "GPTBot")
LINKS = [
    '<http://gateway:8000/rsl/toy-repo.xml>; rel="license"',
    '<http://gateway:8000/directory>; rel="alternate"',
]
GREEN_ITEMS = [f"/files/green-oa/green-oa-000{n}.txt" for n in (1, 2, 3)]
RULES = {8080: "allow", 8081: "throttle", 8082: "block"}
SIGNER = Signer(generate_key(), "gateway-1", "http://gateway:8000")
REFUSED_RENEWAL = "token request answered 400 (invalid_license: the terms changed)"


def _index(collection: str, paths: list[str]) -> CollectionIndex:
    return CollectionIndex(
        provider="toy-repo",
        collection=collection,
        title=collection,
        items=[
            IndexItem(
                pid=f"pid-{n}",
                path=path,
                media_type="text/csv",
                size=100,
                sha256="0" * 64,
                licence="CC-BY-4.0",
                modified=datetime(2026, 1, 1, tzinfo=UTC),
            )
            for n, path in enumerate(paths)
        ],
    )


INDEX = _index("open-data", ITEMS)
INDEXES = {"open-data": INDEX, "green-oa": _index("green-oa", GREEN_ITEMS)}


def ua_declared(user_agent: str) -> bool:
    return any(name in user_agent for name in DECLARED)


class FakeWorld:
    """The running stack as the demo reaches it."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.log = root / "var" / "log" / "origin" / "access.log"
        self.log.parent.mkdir(parents=True)
        self.log.touch()
        self.key = write_keypair(root / "var" / "keys" / "crawler", "crawler-1")
        (root / "var" / "keys" / "admin.env").write_text("DABGW_ADMIN_TOKEN=admin-secret\n")
        self._write_repository_files()
        self.default_lane: Counter[str] = Counter()
        self.crawler_fails = False
        self.failing_step: str | None = None
        self.fails_only_after_terms_change = False
        self.commands: list[list[str]] = []
        self.now = 0.0
        self.terms: list[bytes] = []
        self.renewal_checks_terms = True
        self.rsl_read_since_change = True
        self.revocation_lag: float | None = 1.0
        self.revoked_at: float | None = None
        self.takedown_lag: float | None = 2.0
        self.taken_down: tuple[str, float] | None = None
        self.introspection_permits = True
        self.jwks = SIGNER.jwks()
        self.reported: Counter[str] = Counter()

    def _write_repository_files(self) -> None:
        files = {
            "fixtures/terms/toy-repo.yaml": "original terms",
            "fixtures/terms-variants/toy-repo-s5.yaml": "changed terms",
            EDGE_CONFIG[0]: "# the rules\nserver {\n\n    listen 8080;\n}\n",
            EDGE_CONFIG[1]: "location / {\n    proxy_pass http://origin;\n}\n",
            f"{VERIFIER}/__init__.py": '"""The verifier."""\n',
            f"{VERIFIER}/app.py": 'def app():\n    """Docs."""\n    # comment\n    return 1\n',
            **{path: "X = 1\n" for path in SHARED_CHECKS},
        }
        for path, text in files.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text)

    def clock(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds

    def token(self) -> str:
        now = int(time.time())
        claims = license_claims(
            iss=SIGNER.issuer,
            sub="bot-1",
            client_id="bot-1",
            aud=[NETWORK_AUDIENCE],
            iat=now,
            exp=now + 300,
            jti="jti-1",
            collections=["toy-repo/open-data", "toy-repo/green-oa"],
            usages=["ai-index", "search"],
            cnf=bot_confirmation(self.key),
        )
        return issue_license_token(claims, SIGNER.key, SIGNER.kid)

    def _revoked(self) -> bool:
        return self.revoked_at is not None and self.now >= self.revoked_at

    def _confirmed(self) -> bool:
        lag = self.takedown_lag
        return (
            self.taken_down is not None and lag is not None and self.now >= self.taken_down[1] + lag
        )

    def _logged(self, status: int, uri: str, *, ua: str = "", lane: str = "default") -> None:
        line = {"status": status, "uri": uri, "bytes": 100 if status == 200 else 10}
        with self.log.open("a") as log:
            log.write(json.dumps({**line, "ua": ua, "lane": lane}) + "\n")

    def _bot_key(self, request: httpx.Request) -> bool:
        proof = request.headers.get("DPoP")
        if proof is None:
            return False
        return bool(jwt.get_unverified_header(proof)["jwk"]["x"] == public_jwk(self.key, "")["x"])

    def _licensed(self, request: httpx.Request) -> httpx.Response:
        if self._revoked():
            return httpx.Response(
                401, headers={"WWW-Authenticate": f'License error_description="{REVOKED}"'}
            )
        return httpx.Response(200 if self._bot_key(request) else 401)

    def _edge(self, rule: str, request: httpx.Request) -> httpx.Response:
        ua = request.headers.get("User-Agent", "")
        headers: list[tuple[str, str]] = []
        if "Authorization" in request.headers:
            status, lane = self._licensed(request).status_code, "token"
        elif ua_declared(ua) and request.url.path in ITEMS:
            # The edge's redirect map: mirrorable files of a declared bot without a token.
            status, lane = 302, "default"
            headers.append(("Location", f"http://bulk:8000/toy-repo{request.url.path}"))
        elif rule == "block" and ua_declared(ua):
            status, lane = 403, "default"
        elif rule == "allow" or request.url.path.startswith("/metadata/"):
            status, lane = 200, "default"
        else:
            self.default_lane[rule] += 1
            status, lane = (200 if self.default_lane[rule] <= 2 else 429), "default"
        self._logged(status, request.url.path, ua=ua, lane=lane)
        headers += [("X-Edge-Lane", lane)] + [("Link", link) for link in LINKS if status != 200]
        if lane == "token" and status != 200:
            headers += self._licensed(request).headers.multi_items()
        if request.url.path.startswith("/metadata/"):
            index = INDEXES[request.url.path.removeprefix("/metadata/").removesuffix(".json")]
            return httpx.Response(status, headers=headers, content=index.model_dump_json())
        return httpx.Response(status, headers=headers)

    def _manifest(self) -> Manifest:
        gone = self.taken_down[0] if self._confirmed() and self.taken_down else None
        items = [item for item in INDEX.items if item.path != gone]
        return Manifest(
            provider="toy-repo",
            collection="open-data",
            channel="surf",
            origin="http://origin:8080",
            licence="CC-BY-4.0",
            harvested_at=datetime(2026, 1, 1, tzinfo=UTC),
            last_seq=3,
            items=items,
        )

    def _channel(self, request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/manifest.json"):
            return httpx.Response(200, content=self._manifest().model_dump_json())
        return self._licensed(request)

    def _admin(self, request: httpx.Request) -> httpx.Response:
        assert request.headers["X-Admin-Token"] == "admin-secret"
        path = request.url.path
        if path == TERMS:
            self.terms.append(request.content)
            self.rsl_read_since_change = False
            return httpx.Response(
                200, json={"previous_version": "sha256:1", "version": "sha256:2" * 4}
            )
        if path == "/admin/bots/bot-1/revocation":
            lag = self.revocation_lag
            self.revoked_at = None if lag is None else self.now + lag
            return httpx.Response(200, json={"bot": "bot-1", "revoked": True})
        assert path == "/admin/providers/toy-repo/takedowns", path
        self.taken_down = (json.loads(request.content)["path"], self.now)
        return httpx.Response(201, json={"seq": 4, "id": "td-1"})

    def _takedowns(self, request: httpx.Request) -> dict[str, Any]:
        assert request.url.params["since"] == "3"
        confirmations = [{"channel": "surf", "seconds": 2.04}] if self._confirmed() else []
        other = {"id": "td-0", "confirmations": [{"channel": "surf", "seconds": 1.0}]}
        return {"takedowns": [other, {"id": "td-1", "confirmations": confirmations}]}

    def _gateway(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path.startswith("/admin/"):
            return self._admin(request)
        answers: dict[str, Any] = {
            "/takedowns": lambda: self._takedowns(request),
            "/ledger": lambda: {
                "entries": [
                    {"kind": "bot.registered", "data": {}},
                    {"kind": "takedown.confirmed", "data": {"takedown": "td-1"}}
                    if self._confirmed()
                    else {"kind": "takedown.requested", "data": {"takedown": "td-1"}},
                ]
            },
            "/.well-known/jwks.json": lambda: self.jwks,
            "/reports": self._reports,
            "/register": lambda: {"client_id": "rs-1", "client_secret": "rs-secret"},
            "/olp/toy-repo/introspect": lambda: {
                "active": True,
                "permitted": self.introspection_permits,
                "reason": None if self.introspection_permits else "terms changed",
            },
        }
        return httpx.Response(200, json=answers[path]())

    def handle(self, request: httpx.Request) -> httpx.Response:
        """Answer as a real transport would: with an unread stream, so httpx times it."""
        answer = self._answer(request)
        stream = httpx.ByteStream(answer.content)
        return httpx.Response(answer.status_code, headers=answer.headers, stream=stream)

    def _answer(self, request: httpx.Request) -> httpx.Response:
        port = request.url.port
        if port in RULES:
            return self._edge(RULES[port], request)
        if port == 8100:  # noqa: PLR2004 - the gateway's port
            return self._gateway(request)
        assert port == 8090, request.url
        return self._channel(request)

    def _crawl(self, args: list[str]) -> Ran:
        if self.crawler_fails:
            return Ran(1, "", "the gateway is down\n")
        collection = args[2]
        self._logged(200, "/robots.txt")
        self._logged(200, f"/metadata/{collection}.json")
        from_origin = "--origin-only" in args or collection == "green-oa"
        for path in ITEMS if from_origin else []:
            self._logged(200, path, lane="token")
        giveback = "--giveback" in args
        report = {
            "client_id": "bot-1",
            "source": f"{args[1]}/metadata/{collection}.json"
            if from_origin
            else "http://bulk:8000/toy-repo/open-data/manifest.json",
            "statuses": {"200": len(ITEMS)},
            "retries": 0,
            "requests_to_token": 5,
            "seconds_to_token": 0.02,
            "token": self.token(),
            **({"commitment": "gb-1", "changes": 3} if giveback else {}),
        }
        return Ran(0, "Pulling\n" + json.dumps(report) + "\n", "")

    def _step(self, args: list[str]) -> Ran:
        name = args[0]
        if name == self.failing_step and (self.terms or not self.fails_only_after_terms_change):
            return Ran(1, "", f"{name}: the origin is down\n")
        if name == "rsl":
            self.rsl_read_since_change = True
        if name == "token" and self.renewal_checks_terms and not self.rsl_read_since_change:
            return Ran(1, "", f"Traceback\n{REFUSED_RENEWAL}\n")
        claims = {"usages": ["ai-index", "search"]}
        return Ran(0, json.dumps([{"decoded": {"licence_token": {"claims": claims}}}]), "")

    def _harvest(self, args: list[str]) -> Ran:
        only = args[args.index("--only") + 1]
        if only.endswith("green-oa"):
            return Ran(1, json.dumps({"refused": f"{only} is not mirrorable"}) + "\n", "")
        line = {"provider": "toy-repo", "collection": "open-data", "origin_requests": 1}
        return Ran(0, "Container created\n" + json.dumps({**line, "bytes_fetched": 0}) + "\n", "")

    def _reports(self) -> dict[str, Any]:
        """The gateway's usage totals without a token, as the channel reported them."""
        return {
            "without_token": [
                {"collection": "open-data", "declared_agent": n, "files_served": files}
                for n, files in self.reported.items()
            ],
        }

    def _not_checked_in(self, args: list[str]) -> Ran:
        """The not-checked-in bot inside the network: the folder page, then its files.

        A redirect counts as a file the channel served and reported.
        """
        start, ua = httpx.URL(args[0]), args[args.index("--user-agent") + 1]
        port, collection = start.port, start.path.split("/")[2]

        def get(path: str) -> int:
            request = httpx.Request("GET", f"http://x:{port}{path}", headers={"User-Agent": ua})
            return self._edge(RULES[port], request).status_code

        statuses: Counter[int] = Counter()
        served_by: Counter[str] = Counter()
        if get(start.path) == 200:  # noqa: PLR2004
            for item in INDEXES[collection].items:
                status = get(item.path)
                if status == 302:  # noqa: PLR2004
                    self.reported[next(n for n in DECLARED if n in ua)] += 1
                    status = 200
                    served_by["bulk:8000"] += 1
                elif status == 200:  # noqa: PLR2004
                    served_by[f"origin:{port}"] += 1
                statuses[status] += 1
        report = {"pages": 1, "statuses": statuses, "served_by": served_by, "disallowed": 0}
        return Ran(0, json.dumps(report) + "\n", "")

    def run(self, command: list[str]) -> Ran:
        self.commands.append(command)
        assert command[: len(COMPOSE_RUN)] == COMPOSE_RUN
        args = command[len(COMPOSE_RUN) :]
        if args[0] == "crawler":
            return self._crawl(args)
        if "dabgw.bots.not_checked_in" in args:
            assert args[:6] == [
                "--no-deps",
                "--entrypoint",
                "python",
                "crawler",
                "-m",
                "dabgw.bots.not_checked_in",
            ]
            return self._not_checked_in(args[6:])
        if args[0] == "--entrypoint":
            assert args[:5] == ["--entrypoint", "python", "crawler", "-m", "dabgw.bots.step"]
            return self._step(args[5:])
        assert args[:2] == ["--no-deps", "harvest"]
        return self._harvest(args)


@pytest.fixture
def world(tmp_path):
    return FakeWorld(tmp_path)


@pytest.fixture
def stack(world, tmp_path):
    return Stack(
        root=tmp_path,
        transport=httpx.MockTransport(world.handle),
        run=world.run,
        clock=world.clock,
        sleep=world.sleep,
    )
