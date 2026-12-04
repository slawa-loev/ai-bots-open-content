"""Fixtures for the crawler's S1 path against the real gateway and verifier.

The gateway and bulk channel apps run in-process. A fake origin stands in for
nginx: it serves robots.txt and the metadata index, and asks the real
``Verifier`` about every file request, refusing the default lane (the block
rule). The bot operator's web server is faked at the JWKS fetch.
"""

import hashlib
import time
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from dabgw.bots.checked_in import BotIdentity
from dabgw.bulk.api import create_app as create_channel_app
from dabgw.bulk.application.serving import SnapshotServer
from dabgw.bulk.domain import Change, Manifest
from dabgw.bulk.persistence.files import FileSnapshotStore
from dabgw.crypto.dpop import JtiCache
from dabgw.crypto.keys import public_jwk, write_keypair
from dabgw.gateway.api import create_app
from dabgw.spec.index import CollectionIndex, IndexItem
from dabgw.spec.tokens import NETWORK_AUDIENCE, TokenTrust
from dabgw.verifier.application import EdgeRequest, Verifier, VerifierConfig
from support import JWKS_URL, FakeJwksFetcher

ROOT = Path(__file__).parents[3]
ORIGIN = "http://origin:8082"


def _index(count: int, collection: str = "open-data") -> CollectionIndex:
    items = [
        IndexItem(
            pid=f"pid:{n}",
            path=f"/files/{collection}/{collection}-{n:04d}.csv",
            media_type="text/csv",
            size=1,
            sha256=hashlib.sha256(b"x").hexdigest(),
            licence="https://creativecommons.org/licenses/by/4.0/",
            modified=datetime(2026, 1, 1, tzinfo=UTC),
        )
        for n in range(1, count + 1)
    ]
    return CollectionIndex(provider="toy-repo", collection=collection, title="t", items=items)


@pytest.fixture
def bot_key(tmp_path):
    return write_keypair(tmp_path / "crawler", kid="crawler-1")


@pytest.fixture
def gateway(tmp_path, monkeypatch, bot_key):
    write_keypair(tmp_path / "issuer", kid="issuer-1")
    monkeypatch.setenv("DABGW_TERMS_DIR", str(ROOT / "fixtures" / "terms"))
    monkeypatch.setenv("DABGW_ISSUER", "http://gateway:8000")
    monkeypatch.setenv("DABGW_SIGNING_KEY_FILE", str(tmp_path / "issuer.key.pem"))
    return TestClient(
        create_app(jwks_fetcher=FakeJwksFetcher([public_jwk(bot_key, kid="crawler-1")]))
    )


@pytest.fixture
def throttle():
    """How many file requests the fake origin answers with 429 before serving."""
    return {"left": 0}


@pytest.fixture
def origin_files():
    """The file paths the fake origin served, in order."""
    return []


@pytest.fixture
def channel(tmp_path, gateway):
    """The bulk channel, after a harvest of the first three items of open-data."""
    index = _index(3)
    store = FileSnapshotStore(tmp_path / "bulk")
    store.put_object(index.items[0].sha256, b"x")
    store.save_manifest(
        Manifest(
            provider="toy-repo",
            collection="open-data",
            channel="surf",
            origin="http://origin:8080",
            licence=index.items[0].licence,
            harvested_at=datetime(2026, 1, 2, tzinfo=UTC),
            last_seq=3,
            items=index.items,
        )
    )
    store.append_changes(
        "toy-repo",
        "open-data",
        [
            Change(seq=n, op="create", path=item.path, sha256=item.sha256, at=item.modified)
            for n, item in enumerate(index.items, start=1)
        ],
    )
    trust = TokenTrust(
        issuer="http://gateway:8000",
        audience=NETWORK_AUDIENCE,
        jwks=gateway.get("/.well-known/jwks.json").json(),
    )
    with TestClient(create_channel_app(SnapshotServer(store, trust, JtiCache()))) as app:
        yield app


def _forward(app: TestClient, request: httpx.Request) -> httpx.Response:
    answer = app.request(
        request.method, str(request.url), headers=request.headers, content=request.content
    )
    return httpx.Response(answer.status_code, headers=answer.headers, content=answer.content)


@pytest.fixture
def client(gateway, channel, throttle, origin_files):
    """One HTTP client for the whole stack: routes by host to gateway, channel or origin."""
    verifier = Verifier(
        VerifierConfig(
            issuer="http://gateway:8000",
            audience=NETWORK_AUDIENCE,
            jwks=gateway.get("/.well-known/jwks.json").json(),
        ),
        "toy-repo",
        replay_cache=JtiCache(),
    )
    robots = (ROOT / "edge" / "origin" / "robots.txt").read_text()

    def origin(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path == "/robots.txt":
            return httpx.Response(200, text=robots)
        if path in ("/metadata/open-data.json", "/metadata/green-oa.json"):
            collection = path.removeprefix("/metadata/").removesuffix(".json")
            return httpx.Response(200, content=_index(5, collection).model_dump_json())
        decision = verifier.decide(
            EdgeRequest(
                method=request.method,
                url=str(request.url),
                authorization=request.headers.get("Authorization"),
                dpop=request.headers.get("DPoP"),
            ),
            now=time.time(),
        )
        if decision.status != 200 or decision.lane != "token":
            return httpx.Response(decision.status if decision.status != 200 else 403)
        if throttle["left"]:
            throttle["left"] -= 1
            return httpx.Response(429, headers={"Retry-After": "1"})
        origin_files.append(path)
        return httpx.Response(200, text="x")

    def route(request: httpx.Request) -> httpx.Response:
        if request.url.host == "gateway":
            return _forward(gateway, request)
        if request.url.host == "bulk":
            return _forward(channel, request)
        return origin(request)

    return httpx.Client(transport=httpx.MockTransport(route))


@pytest.fixture
def identity(bot_key):
    return BotIdentity(
        name="Example crawler",
        operator_domain="crawler.example.org",
        contact="mailto:bots@crawler.example.org",
        jwks_url=JWKS_URL,
        key=bot_key,
    )
