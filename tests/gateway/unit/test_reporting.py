"""Unit tests for usage reports from bulk channels."""

from datetime import UTC, datetime

import pytest

from dabgw.gateway.application.channels import ChannelAuthenticator
from dabgw.gateway.application.licensing import ClientCredentials
from dabgw.gateway.application.reporting import ReportError, ReportingService
from dabgw.gateway.domain.licences import IssuedToken
from dabgw.spec.receipts import UsageReceipt, UsageReport

SURF = ClientCredentials("surf", "channel-secret")
START = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
END = datetime(2026, 1, 1, 12, 1, tzinfo=UTC)


@pytest.fixture
def service(ledger):
    issued = {
        jti: IssuedToken(
            jti=jti,
            provider="toy-repo",
            client_id=client_id,
            collection_id="open-data",
            license_xml="<license/>",
        )
        for jti, client_id in [("tok-1", "bot-1"), ("tok-2", "bot-2")]
    }
    served = {
        ("surf", "toy-repo", "open-data"),
        # served, so a receipt for these reaches the token check
        ("surf", "toy-repo", "green-oa"),
        ("surf", "other-repo", "open-data"),
    }
    return ReportingService(
        ChannelAuthenticator({"surf": "channel-secret"}),
        issued.get,
        serves=lambda *key: key in served,
        ledger=ledger,
    )


def _report(*receipts: UsageReceipt) -> UsageReport:
    return UsageReport(receipts=list(receipts))


def _receipt(**overrides) -> UsageReceipt:
    fields = {
        "id": "r1",
        "channel": "surf",
        "provider": "toy-repo",
        "collection": "open-data",
        "client_id": "bot-1",
        "token_jti": "tok-1",
        "files_served": 2,
        "bytes_served": 2048,
        "period_start": START,
        "period_end": END,
    }
    fields.update(overrides)
    return UsageReceipt(**fields)


def _refusal(call) -> ReportError:
    with pytest.raises(ReportError) as info:
        call()
    return info.value


def test_accept_valid_report_adds_to_totals(service):
    # Act
    outcome = service.accept(SURF, _report(_receipt(), _receipt(id="r2", files_served=3)))

    # Assert
    assert (outcome.accepted, outcome.duplicates) == (2, 0)
    [total] = service.totals()
    assert (total.client_id, total.files_served, total.bytes_served, total.receipts) == (
        "bot-1",
        5,
        4096,
        2,
    )


def test_accept_same_receipt_twice_counts_it_once(service):
    # Arrange: a channel retries a report the gateway already stored
    service.accept(SURF, _report(_receipt()))

    # Act
    outcome = service.accept(SURF, _report(_receipt()))

    # Assert
    assert (outcome.accepted, outcome.duplicates) == (0, 1)
    assert service.totals()[0].files_served == 2


def test_accept_records_each_new_receipt_once(service, ledger):
    # Arrange
    service.accept(SURF, _report(_receipt()))

    # Act: the retry and one new receipt
    service.accept(SURF, _report(_receipt(), _receipt(id="r2", files_served=1)))

    # Assert
    entries = ledger.find("usage.reported", provider="toy-repo", client_id="bot-1")
    assert [e.data["receipt"] for e in entries] == ["r1", "r2"]
    assert entries[0].data == {
        "channel": "surf",
        "receipt": "r1",
        "collection": "open-data",
        "token_jti": "tok-1",
        "files": 2,
        "bytes": 2048,
        "period_start": START.isoformat(),
        "period_end": END.isoformat(),
    }


@pytest.mark.parametrize(
    "credentials", [None, ClientCredentials("surf", "wrong"), ClientCredentials("other", "x")]
)
def test_accept_without_channel_secret_is_refused(service, credentials):
    # Act
    error = _refusal(lambda: service.accept(credentials, _report(_receipt())))

    # Assert
    assert (error.status, error.error) == (401, "invalid_client")


@pytest.mark.parametrize(
    ("overrides", "reason"),
    [
        ({"channel": "other"}, "from channel other"),
        ({"token_jti": "tok-unknown"}, "unknown token"),
        ({"client_id": "bot-2"}, "does not match its token"),
        ({"collection": "green-oa"}, "does not match its token"),
        ({"provider": "other-repo"}, "does not match its token"),
    ],
)
def test_accept_report_with_bad_receipt_stores_nothing(service, overrides, reason):
    # Act
    error = _refusal(
        lambda: service.accept(SURF, _report(_receipt(id="ok"), _receipt(id="bad", **overrides)))
    )

    # Assert: all or nothing
    assert (error.status, error.error) == (400, "invalid_request")
    assert reason in error.description
    assert "bad" in error.description
    assert service.totals() == []


def test_totals_are_grouped_per_bot_and_collection(service):
    # Arrange
    second = _receipt(id="c", client_id="bot-2", token_jti="tok-2")
    service.accept(SURF, _report(second, _receipt(id="a"), _receipt(id="b")))

    # Act
    totals = service.totals()

    # Assert
    assert [(t.client_id, t.receipts) for t in totals] == [("bot-1", 2), ("bot-2", 1)]


def _anonymous(**overrides) -> UsageReceipt:
    fields = {"client_id": None, "token_jti": None, "declared_agent": "GPTBot"}
    fields.update(overrides)
    return _receipt(**fields)


def test_accept_receipt_without_token_is_totalled_apart_from_checked_in_bots(service):
    # Act
    service.accept(SURF, _report(_receipt(), _anonymous(id="r2", files_served=7)))

    # Assert
    assert [(t.client_id, t.files_served) for t in service.totals()] == [("bot-1", 2)]
    [unverified] = service.totals_without_token()
    assert (unverified.declared_agent, unverified.files_served, unverified.receipts) == (
        "GPTBot",
        7,
        1,
    )


def test_accept_receipt_without_token_records_unverified_entry_with_no_client(service, ledger):
    # Act
    service.accept(SURF, _report(_anonymous()))

    # Assert
    assert ledger.find("usage.reported") == []
    [entry] = ledger.find("usage.unverified", provider="toy-repo")
    assert entry.client_id is None
    assert (entry.data["declared_agent"], entry.data["files"]) == ("GPTBot", 2)


def test_accept_same_receipt_without_token_twice_counts_it_once(service):
    # Arrange
    service.accept(SURF, _report(_anonymous()))

    # Act
    outcome = service.accept(SURF, _report(_anonymous()))

    # Assert
    assert (outcome.accepted, outcome.duplicates) == (0, 1)
    assert service.totals_without_token()[0].files_served == 2


def test_accept_receipt_without_token_from_another_channel_is_refused(service):
    # Act
    error = _refusal(lambda: service.accept(SURF, _report(_anonymous(channel="other"))))

    # Assert
    assert (error.status, error.error) == (400, "invalid_request")


@pytest.mark.parametrize("overrides", [{"provider": "unlisted-repo"}, {"collection": "unlisted"}])
def test_accept_receipt_without_token_for_collection_channel_does_not_serve_is_refused(
    service, overrides
):
    # Act: without a token nothing ties the receipt to a collection but the directory
    error = _refusal(lambda: service.accept(SURF, _report(_anonymous(**overrides))))

    # Assert
    assert (error.status, error.error) == (400, "invalid_request")
    assert "does not serve" in error.description
    assert service.totals_without_token() == []


@pytest.fixture
def narrow_service(ledger):
    """A channel the directory lists for no collection, with tokens that name the one below."""
    token = IssuedToken(
        jti="tok-1",
        provider="toy-repo",
        client_id="bot-1",
        collection_id="open-data",
        license_xml="<license/>",
    )
    return ReportingService(
        ChannelAuthenticator({"surf": "channel-secret"}),
        {"tok-1": token}.get,
        serves=lambda *key: False,
        ledger=ledger,
    )


def test_accept_receipt_with_token_for_provider_channel_does_not_serve_is_refused(narrow_service):
    # Act: the token is genuine, but the directory does not list the channel for it
    error = _refusal(lambda: narrow_service.accept(SURF, _report(_receipt())))

    # Assert
    assert (error.status, error.error) == (400, "invalid_request")
    assert "does not serve" in error.description
    assert narrow_service.totals() == []


def test_accept_receipt_with_token_for_collection_channel_serves_is_counted(service):
    # Act
    outcome = service.accept(SURF, _report(_receipt()))

    # Assert
    assert outcome.accepted == 1
    assert service.totals()[0].files_served == 2


def test_accept_receipt_with_token_for_other_collection_channel_does_not_serve_is_refused(ledger):
    # Arrange: the channel serves open-data; the token and receipt both name green-oa
    token = IssuedToken(
        jti="tok-g",
        provider="toy-repo",
        client_id="bot-1",
        collection_id="green-oa",
        license_xml="<license/>",
    )
    service = ReportingService(
        ChannelAuthenticator({"surf": "channel-secret"}),
        {"tok-g": token}.get,
        serves=lambda *key: key == ("surf", "toy-repo", "open-data"),
        ledger=ledger,
    )

    # Act
    error = _refusal(
        lambda: service.accept(SURF, _report(_receipt(token_jti="tok-g", collection="green-oa")))
    )

    # Assert
    assert (error.status, error.error) == (400, "invalid_request")
    assert "does not serve" in error.description
    assert service.totals() == []


def test_totals_without_token_group_per_declared_agent_and_undeclared_comes_last_apart(service):
    # Act
    service.accept(
        SURF,
        _report(
            _anonymous(id="r1"),
            _anonymous(id="r2", declared_agent=None),
            _anonymous(id="r3", declared_agent="ClaudeBot"),
            _anonymous(id="r4"),
        ),
    )

    # Assert
    assert [(t.declared_agent, t.receipts) for t in service.totals_without_token()] == [
        (None, 1),
        ("ClaudeBot", 1),
        ("GPTBot", 2),
    ]
