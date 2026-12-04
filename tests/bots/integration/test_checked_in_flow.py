"""Integration test: the crawler's S1 path against the real gateway and verifier.

Fixtures (in-process gateway and channel, fake origin) are in conftest.py.
"""

import json

import pytest

from dabgw.bots.checked_in import BotIdentity, CrawlError, CrawlSession, SessionState, crawl, main
from dabgw.bots.trace import Trace
from dabgw.crypto.keys import generate_key, jwk_thumbprint, public_jwk

ORIGIN = "http://origin:8082"


def test_crawl_registers_gets_token_and_is_served_under_block_rule(client, identity, origin_files):
    # Act
    report = crawl(client, ORIGIN, "open-data", identity, limit=3, origin_only=True)

    # Assert
    assert report.client_id.startswith("bot-")
    assert report.statuses == {200: 3}
    assert report.token
    assert report.source == f"{ORIGIN}/metadata/open-data.json"
    assert len(origin_files) == 3


def test_crawl_reports_the_requests_and_time_until_the_token(client, identity):
    # Act
    report = crawl(client, ORIGIN, "open-data", identity, limit=1)

    # Assert: robots.txt, RSL, metadata index, check-in, token
    assert report.requests_to_token == 5
    assert report.seconds_to_token > 0


def test_crawl_mirrorable_collection_fetches_files_from_bulk_channel(
    client, identity, origin_files
):
    # Act: S1 with the channel, which holds three of the origin's five items
    report = crawl(client, ORIGIN, "open-data", identity, limit=10)

    # Assert: the token opens the channel's files; the origin serves none
    assert report.source == "http://bulk:8000/toy-repo/open-data/manifest.json"
    assert report.statuses == {200: 3}
    assert origin_files == []


def test_crawl_collection_without_channel_copy_fetches_from_origin(client, identity, origin_files):
    # Act: S4, green-oa is not mirrorable, so its RSL content names no alternate
    report = crawl(client, ORIGIN, "green-oa", identity, limit=2)

    # Assert
    assert report.source == f"{ORIGIN}/metadata/green-oa.json"
    assert report.statuses == {200: 2}
    assert origin_files == [
        "/files/green-oa/green-oa-0001.csv",
        "/files/green-oa/green-oa-0002.csv",
    ]


def test_crawl_falls_back_to_origin_when_channel_has_no_manifest(
    client, identity, origin_files, tmp_path
):
    # Arrange: the channel has not harvested the collection (yet)
    (tmp_path / "bulk" / "toy-repo" / "open-data" / "manifest.json").unlink()

    # Act
    report = crawl(client, ORIGIN, "open-data", identity, limit=2)

    # Assert
    assert report.source == f"{ORIGIN}/metadata/open-data.json"
    assert report.statuses == {200: 2}
    assert len(origin_files) == 2


def test_crawl_with_key_not_in_jwks_reports_token_error(client, identity):
    # Arrange: the bot signs proofs with a key its JWKS does not hold
    stranger = BotIdentity(**{**identity.__dict__, "key": generate_key()})

    # Act / Assert
    with pytest.raises(CrawlError, match="invalid_dpop_proof"):
        crawl(client, ORIGIN, "open-data", stranger, limit=1)


def test_crawl_unknown_collection_reports_metadata_status(client, identity):
    # Act / Assert: the fake origin answers 403 with no body for unknown paths
    with pytest.raises(CrawlError, match="metadata answered 403"):
        crawl(client, ORIGIN, "nope", identity, limit=1)


def test_crawl_zero_limit_raises(client, identity):
    # Act / Assert
    with pytest.raises(CrawlError, match="no items"):
        crawl(client, ORIGIN, "open-data", identity, limit=0)


@pytest.mark.parametrize("print_token", [False, True])
def test_main_prints_json_report(client, tmp_path, monkeypatch, capsys, print_token):
    # Arrange
    monkeypatch.setattr("dabgw.bots.checked_in.httpx.Client", lambda **_: client)
    argv = [ORIGIN, "open-data", "--limit", "2", "--key-file", str(tmp_path / "crawler.key.pem")]

    # Act
    main(argv + (["--print-token"] if print_token else []))

    # Assert
    output = json.loads(capsys.readouterr().out)
    assert output["statuses"] == {"200": 2}
    assert output["source"].startswith("http://bulk:8000/")
    assert ("token" in output) is print_token
    assert output["requests_to_token"] == 5


def test_main_origin_only_flag_skips_the_channel(client, tmp_path, monkeypatch, capsys):
    # Arrange
    monkeypatch.setattr("dabgw.bots.checked_in.httpx.Client", lambda **_: client)
    argv = [ORIGIN, "open-data", "--key-file", str(tmp_path / "crawler.key.pem")]

    # Act
    main([*argv, "--limit", "2", "--origin-only"])

    # Assert
    assert json.loads(capsys.readouterr().out)["source"] == f"{ORIGIN}/metadata/open-data.json"


def test_crawl_waits_out_429_and_retries(client, identity, throttle):
    # Arrange
    throttle["left"] = 2
    waits = []

    # Act
    report = crawl(
        client, ORIGIN, "open-data", identity, limit=3, sleep=waits.append, origin_only=True
    )

    # Assert
    assert report.statuses == {200: 3}
    assert report.retries == 2
    assert waits == [1.0, 1.0]


def test_crawl_gives_up_on_a_file_after_three_429s(client, identity, throttle):
    # Arrange
    throttle["left"] = 5

    # Act
    report = crawl(
        client, ORIGIN, "open-data", identity, limit=2, sleep=lambda _: None, origin_only=True
    )

    # Assert: first file refused after three retries, second served after one
    assert report.statuses == {429: 1, 200: 1}
    assert report.retries == 4


def test_crawl_with_trace_records_every_step_in_order(client, identity):
    # Arrange
    trace = Trace()

    # Act
    crawl(client, ORIGIN, "open-data", identity, limit=2, trace=trace)

    # Assert
    names = [step["name"] for step in trace.steps]
    assert names == ["robots", "rsl", "metadata", "register", "token", "channel", "fetch", "fetch"]
    assert [step["step"] for step in trace.steps] == list(range(1, 9))
    assert trace.steps[-1]["reproduce"].startswith("just step fetch http://bulk:8000/")


def test_crawl_trace_shows_token_bound_to_the_bot_key_and_hides_the_secret(client, identity):
    # Arrange
    trace = Trace()
    session = CrawlSession(client, identity, SessionState(origin=ORIGIN, collection="open-data",
                                                          limit=1), trace=trace)  # fmt: skip

    # Act
    session.run(origin_only=True)

    # Assert
    token_step = next(step for step in trace.steps if step["name"] == "token")
    claims = token_step["decoded"]["licence_token"]["claims"]
    assert claims["cnf"]["jkt"] == jwk_thumbprint(public_jwk(identity.key, kid="k"))
    assert token_step["decoded"]["dpop_proof"]["claims"]["htm"] == "POST"
    assert session.state.client_secret not in json.dumps(trace.steps)


def test_crawl_origin_only_notes_the_skipped_channel(client, identity):
    # Arrange
    trace = Trace()

    # Act
    crawl(client, ORIGIN, "open-data", identity, limit=1, origin_only=True, trace=trace)

    # Assert
    channel = next(step for step in trace.steps if step["name"] == "channel")
    assert channel["note"] == "skipped: origin only"


def test_crawl_session_step_out_of_order_names_the_missing_step(client, identity):
    # Arrange
    session = CrawlSession(client, identity, SessionState(origin=ORIGIN, collection="open-data"))

    # Act / Assert
    with pytest.raises(CrawlError, match="just step register"):
        session.token()


def test_main_with_trace_writes_steps_and_private_session(client, tmp_path, monkeypatch):
    # Arrange
    monkeypatch.setattr("dabgw.bots.checked_in.httpx.Client", lambda **_: client)
    key_file = str(tmp_path / "crawler.key.pem")

    # Act
    main([ORIGIN, "open-data", "--limit", "1", "--key-file", key_file, "--trace", str(tmp_path)])

    # Assert
    lines = (tmp_path / "steps.jsonl").read_text().splitlines()
    assert json.loads(lines[0])["name"] == "robots"
    state = SessionState.load(tmp_path / "session.json")
    assert state.token
    assert (tmp_path / "session.json").stat().st_mode & 0o077 == 0


def test_crawl_trace_notes_retries_on_the_fetch_that_needed_them(client, identity, throttle):
    # Arrange
    throttle["left"] = 1
    trace = Trace()

    # Act
    crawl(client, ORIGIN, "open-data", identity, limit=2, sleep=lambda _: None,
          origin_only=True, trace=trace)  # fmt: skip

    # Assert
    fetches = [step for step in trace.steps if step["name"] == "fetch"]
    assert [step.get("note") for step in fetches] == ["answered after 1 retry on 429", None]


def _session(client, identity, collection="open-data", **state):
    trace = Trace()
    state = SessionState(origin=ORIGIN, collection=collection, limit=2, **state)
    return CrawlSession(client, identity, state, trace=trace)


def test_crawl_with_giveback_reads_the_change_feed(client, identity):
    # Arrange
    session = _session(client, identity)

    # Act: S2, commit to the collection's first offer before the token
    report = session.run(giveback=True)

    # Assert
    assert report.commitment.startswith("gb-")
    assert report.changes == 3
    assert report.statuses == {200: 2}
    names = [step["name"] for step in session.trace.steps]
    assert names[3:9] == ["register", "giveback", "giveback", "token", "channel", "changes"]


def test_giveback_named_offer_is_committed(client, identity, gateway):
    # Arrange
    session = _session(client, identity, offer="curation-fund")
    for step in ("robots", "rsl", "metadata", "register"):
        getattr(session, step)()

    # Act
    commitment = session.giveback()

    # Assert
    [listed] = gateway.get("/giveback/toy-repo/commitments").json()["commitments"]
    assert (listed["id"], listed["offer"]) == (commitment, "curation-fund")


def test_giveback_unknown_offer_reports_the_gateways_error(client, identity):
    # Arrange
    session = _session(client, identity, offer="nothing")
    for step in ("robots", "rsl", "metadata", "register"):
        getattr(session, step)()

    # Act / Assert
    with pytest.raises(CrawlError, match="commitment answered 400"):
        session.giveback()


def test_giveback_collection_without_offers_raises(client, identity):
    # Arrange: green-oa lists no give-back offers
    session = _session(client, identity, collection="green-oa")
    for step in ("robots", "rsl", "metadata", "register"):
        getattr(session, step)()

    # Act / Assert
    with pytest.raises(CrawlError, match="no give-back offers"):
        session.giveback()


def test_changes_without_a_channel_raises(client, identity):
    # Arrange: green-oa is not mirrorable, so no channel and no feed
    session = _session(client, identity, collection="green-oa")
    session.run()

    # Act / Assert
    with pytest.raises(CrawlError, match="no bulk channel"):
        session.changes()


def test_main_giveback_flag_prints_commitment_and_changes(client, tmp_path, monkeypatch, capsys):
    # Arrange
    monkeypatch.setattr("dabgw.bots.checked_in.httpx.Client", lambda **_: client)
    argv = [ORIGIN, "open-data", "--key-file", str(tmp_path / "crawler.key.pem")]

    # Act
    main([*argv, "--limit", "1", "--giveback", "--print-token"])

    # Assert
    output = json.loads(capsys.readouterr().out)
    assert output["commitment"].startswith("gb-")
    assert output["changes"] == 3
