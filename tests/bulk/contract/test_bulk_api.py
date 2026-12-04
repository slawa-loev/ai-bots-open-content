"""Contract tests for the bulk channel's HTTP interface, as bots use it."""

import json
import threading

import httpx
import pytest
from fastapi.testclient import TestClient

from dabgw.bulk.api import Background, create_app
from dabgw.bulk.application.serving import SnapshotServer
from dabgw.bulk.application.takedowns import TakedownApplier
from dabgw.bulk.application.usage import UsageFlusher, UsageMeter
from dabgw.bulk.connectors.takedowns import HttpTakedownSource
from dabgw.crypto.dpop import JtiCache
from dabgw.spec.revocations import REVOKED, RevocationList, Revocations, RevokedBot
from dabgw.spec.takedowns import Takedown, TakedownFeed

BASE = "http://bulk:8000"
FILE_URL = BASE + "/toy-repo/files/open-data/a.csv"
FEED_URL = BASE + "/toy-repo/open-data/changes.json"


@pytest.fixture
def client(store, trust):
    app = create_app(SnapshotServer(store, trust, JtiCache()))
    with TestClient(app, base_url=BASE) as client:
        yield client


def test_manifest_is_open_json(client):
    # Act
    response = client.get("/toy-repo/open-data/manifest.json")

    # Assert
    assert response.status_code == 200
    assert response.json()["items"][0]["path"] == "/files/open-data/a.csv"


def test_unknown_manifest_is_404_with_error_body(client):
    # Act
    response = client.get("/toy-repo/other/manifest.json")

    # Assert
    assert response.status_code == 404
    assert response.json()["error"] == "not_found"


def test_file_with_token_returns_content_type_and_checksum(client, make_token, auth):
    # Act
    response = client.get(FILE_URL, headers=auth(FILE_URL, make_token()))

    # Assert
    assert response.status_code == 200
    assert response.content == b"a,b\n1,2\n"
    assert response.headers["content-type"].startswith("text/csv")
    manifest = client.get("/toy-repo/open-data/manifest.json").json()
    assert response.headers["etag"] == f'"{manifest["items"][0]["sha256"]}"'


def test_file_with_token_has_canonical_and_licence_links(client, make_token, auth):
    # Act
    response = client.get(FILE_URL, headers=auth(FILE_URL, make_token()))

    # Assert
    assert response.headers["link"] == (
        '<http://origin:8080/files/open-data/a.csv>; rel="canonical", '
        '<https://creativecommons.org/licenses/by/4.0/>; rel="license"'
    )


def test_file_without_token_is_served_with_canonical_and_licence_links(client):
    # Act
    response = client.get(FILE_URL)

    # Assert
    assert response.status_code == 200
    assert response.content == b"a,b\n1,2\n"
    assert response.headers["link"] == (
        '<http://origin:8080/files/open-data/a.csv>; rel="canonical", '
        '<https://creativecommons.org/licenses/by/4.0/>; rel="license"'
    )


def test_file_never_held_is_404(client):
    # Act
    response = client.get(BASE + "/toy-repo/files/open-data/b.csv")

    # Assert
    assert response.status_code == 404
    assert response.json()["error"] == "not_found"


def test_file_with_invalid_token_is_401_with_license_challenge(client):
    # Act
    response = client.get(FILE_URL, headers={"Authorization": "License junk"})

    # Assert
    assert response.status_code == 401
    assert response.headers["www-authenticate"].startswith('License error="invalid_token"')


def test_file_outside_token_is_403_without_challenge(client, make_token, auth):
    # Act
    response = client.get(FILE_URL, headers=auth(FILE_URL, make_token(collections=["toy-repo/x"])))

    # Assert
    assert response.status_code == 403
    assert response.json()["error"] == "insufficient_scope"
    assert "www-authenticate" not in response.headers


def test_changes_since_query_parameter_filters_feed(client, make_token, auth):
    # Arrange
    url = FEED_URL + "?since=1"

    # Act
    response = client.get(url, headers=auth(url, make_token()))

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "provider": "toy-repo",
        "collection": "open-data",
        "last_seq": 1,
        "changes": [],
    }


def test_healthz_returns_ok(client):
    # Act / Assert
    assert client.get("/healthz").json() == {"status": "ok"}


def test_create_app_from_environment_serves_store(monkeypatch, store, trust, tmp_path):
    # Arrange
    jwks_file = tmp_path / "issuer.jwks.json"
    jwks_file.write_text(json.dumps(trust.jwks))
    monkeypatch.setenv("DABGW_ISSUER", trust.issuer)
    monkeypatch.setenv("DABGW_AUDIENCE", trust.audience)
    monkeypatch.setenv("DABGW_ISSUER_JWKS_FILE", str(jwks_file))
    monkeypatch.delenv("DABGW_ISSUER_JWKS_URL", raising=False)
    monkeypatch.setenv("DABGW_BULK_STORE", str(tmp_path / "bulk"))
    monkeypatch.delenv("DABGW_REPORTS_URL", raising=False)

    # Act
    response = TestClient(create_app()).get("/toy-repo/open-data/manifest.json")

    # Assert
    assert response.status_code == 200


def test_create_app_without_store_setting_raises(monkeypatch):
    # Arrange
    monkeypatch.delenv("DABGW_BULK_STORE", raising=False)

    # Act / Assert
    with pytest.raises(RuntimeError, match="DABGW_BULK_STORE"):
        create_app()


class FakeReporter:
    """The gateway's ``/reports`` at the HTTP boundary."""

    def __init__(self, fail_first=False):
        self.fail_first = fail_first
        self.sent = []
        self.failed = threading.Event()
        self.received = threading.Event()

    def send(self, receipts):
        if self.fail_first:
            self.fail_first = False
            self.failed.set()
            raise RuntimeError("bug in one flush")
        self.sent.extend(receipts)
        self.received.set()


def _reporting_app(store, trust, reporter, interval):
    meter = UsageMeter("surf")
    server = SnapshotServer(store, trust, JtiCache(), meter=meter)
    return create_app(
        server,
        background=Background(flusher=UsageFlusher(meter, reporter), report_interval=interval),
    )


def test_usage_is_reported_at_shutdown(store, trust, make_token, auth):
    # Arrange
    reporter = FakeReporter()
    app = _reporting_app(store, trust, reporter, interval=3600)

    # Act
    with TestClient(app, base_url=BASE) as client:
        client.get(FILE_URL, headers=auth(FILE_URL, make_token()))

    # Assert
    [receipt] = reporter.sent
    assert (receipt.client_id, receipt.files_served) == ("bot-1", 1)


def test_usage_is_reported_while_running_even_after_a_failed_flush(store, trust, make_token, auth):
    # Arrange
    reporter = FakeReporter(fail_first=True)
    app = _reporting_app(store, trust, reporter, interval=0.01)

    # Act: the first flush hits a bug; the next one still runs
    with TestClient(app, base_url=BASE) as client:
        client.get(FILE_URL, headers=auth(FILE_URL, make_token()))
        failed = reporter.failed.wait(timeout=5)
        client.get(FILE_URL, headers=auth(FILE_URL, make_token(jti="tok-2")))
        received = reporter.received.wait(timeout=5)

    # Assert
    assert failed
    assert received
    assert reporter.sent[0].token_jti == "tok-2"


@pytest.fixture
def channel_env(monkeypatch, trust, tmp_path):
    jwks_file = tmp_path / "issuer.jwks.json"
    jwks_file.write_text(json.dumps(trust.jwks))
    monkeypatch.setenv("DABGW_ISSUER", trust.issuer)
    monkeypatch.setenv("DABGW_AUDIENCE", trust.audience)
    monkeypatch.setenv("DABGW_ISSUER_JWKS_FILE", str(jwks_file))
    monkeypatch.delenv("DABGW_ISSUER_JWKS_URL", raising=False)
    monkeypatch.setenv("DABGW_BULK_STORE", str(tmp_path / "bulk"))
    monkeypatch.setenv("DABGW_REPORTS_URL", "http://gateway:8000/reports")
    monkeypatch.delenv("DABGW_CHANNEL_ID", raising=False)
    monkeypatch.delenv("DABGW_TAKEDOWNS_URL", raising=False)


def test_create_app_with_reports_url_needs_channel_secret(channel_env, monkeypatch):
    # Arrange
    monkeypatch.delenv("DABGW_CHANNEL_SECRET_SURF", raising=False)

    # Act / Assert
    with pytest.raises(RuntimeError, match="DABGW_CHANNEL_SECRET_SURF"):
        create_app()


def test_create_app_with_reports_url_and_secret_serves(channel_env, monkeypatch, store):
    # Arrange
    monkeypatch.setenv("DABGW_CHANNEL_SECRET_SURF", "s3cret")

    # Act
    response = TestClient(create_app()).get("/toy-repo/open-data/manifest.json")

    # Assert
    assert response.status_code == 200


def test_create_app_with_takedowns_url_serves(channel_env, monkeypatch, store):
    # Arrange
    monkeypatch.setenv("DABGW_CHANNEL_SECRET_SURF", "s3cret")
    monkeypatch.setenv("DABGW_TAKEDOWNS_URL", "http://gateway:8000/takedowns")
    monkeypatch.setenv("DABGW_TAKEDOWNS_INTERVAL_SECONDS", "3600")

    # Act
    response = TestClient(create_app()).get("/toy-repo/open-data/manifest.json")

    # Assert
    assert response.status_code == 200


def test_item_taken_down_while_the_channel_runs_is_gone_after_the_next_poll(
    store, trust, make_token, auth
):
    # Arrange: F5, the provider takes a.csv down after the channel started
    takedowns = []
    confirmed = threading.Event()

    def gateway(request):
        if request.method == "POST":
            confirmed.set()
            return httpx.Response(201, json={})
        return httpx.Response(
            200,
            content=TakedownFeed(last_seq=len(takedowns), takedowns=takedowns).model_dump_json(),
        )

    source = HttpTakedownSource(
        httpx.Client(transport=httpx.MockTransport(gateway)),
        "http://gateway:8000/takedowns",
        channel_id="surf",
        secret="s3cret",
    )
    background = Background(takedowns=TakedownApplier(store, source), takedown_interval=0.01)
    app = create_app(SnapshotServer(store, trust, JtiCache()), background=background)

    # Act
    with TestClient(app, base_url=BASE) as client:
        before = client.get(FILE_URL, headers=auth(FILE_URL, make_token()))
        takedowns.append(
            Takedown(
                seq=1,
                id="td-1",
                provider="toy-repo",
                collection="open-data",
                path="/files/open-data/a.csv",
                at="2026-10-03T12:00:00Z",
            )
        )
        assert confirmed.wait(timeout=5)
        after = client.get(FILE_URL, headers=auth(FILE_URL, make_token(jti="tok-2")))
        manifest = client.get("/toy-repo/open-data/manifest.json").json()

    # Assert
    assert before.status_code == 200
    assert after.status_code == 410
    assert after.json()["error"] == "gone"
    assert manifest["items"] == []


def test_bot_revoked_while_the_channel_runs_is_refused_after_the_next_poll(
    store, trust, make_token, auth
):
    # Arrange: F4, the gateway revokes bot-1 after the channel started
    revoked = []
    polled = threading.Event()

    def gateway(request):
        polled.set()
        body = RevocationList(
            revoked=[RevokedBot(client_id=c, at="2026-01-01T00:00:00Z") for c in revoked]
        )
        return httpx.Response(200, content=body.model_dump_json())

    revocations = Revocations(
        "http://gateway:8000/revocations",
        client=httpx.Client(transport=httpx.MockTransport(gateway)),
        interval=0.01,
    )
    server = SnapshotServer(store, trust, JtiCache(), revoked=revocations)

    # Act
    with TestClient(
        create_app(server, background=Background(revocations=revocations)), base_url=BASE
    ) as client:
        before = client.get(FILE_URL, headers=auth(FILE_URL, make_token()))
        revoked.append("bot-1")
        polled.clear()
        polled.wait(timeout=5)
        polled.clear()
        polled.wait(timeout=5)
        after = client.get(FILE_URL, headers=auth(FILE_URL, make_token(jti="tok-2")))

    # Assert
    assert before.status_code == 200
    assert after.status_code == 401
    assert after.json()["error_description"] == REVOKED


def test_file_without_token_is_reported_for_the_user_agent_it_declares(store, trust):
    # Arrange
    reporter = FakeReporter()
    app = _reporting_app(store, trust, reporter, interval=3600)

    # Act
    with TestClient(app, base_url=BASE) as client:
        client.get(FILE_URL, headers={"User-Agent": "Mozilla/5.0 (compatible; ClaudeBot/1.0)"})
        client.get(FILE_URL, headers={"User-Agent": "Mozilla/5.0 (Macintosh) Safari/605.1.15"})

    # Assert
    assert sorted((r.declared_agent or "", r.files_served, r.client_id) for r in reporter.sent) == [
        ("", 1, None),
        ("ClaudeBot", 1, None),
    ]
