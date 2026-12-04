"""Unit tests for the channel's usage meter and report flushing."""

from datetime import UTC, datetime, timedelta

import pytest

from dabgw.bulk.application.ports import ReportFailed, ReportRejected
from dabgw.bulk.application.usage import UsageFlusher, UsageMeter

T0 = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)


class Clock:
    def __init__(self):
        self.now = T0

    def __call__(self):
        return self.now


class FakeReporter:
    """The gateway's ``/reports`` at the HTTP boundary."""

    def __init__(self, *failures):
        self.failures = list(failures)
        self.sent = []

    def send(self, receipts):
        if self.failures:
            raise self.failures.pop(0)
        self.sent.append(list(receipts))


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def meter(clock):
    ids = iter(f"r{n}" for n in range(1, 100))
    return UsageMeter("surf", clock=clock, new_id=lambda: next(ids))


def _serve(meter, *, jti="tok-1", client_id="bot-1", size=100):
    meter.record("toy-repo", "open-data", client_id=client_id, token_jti=jti, size=size)


def test_drain_sums_files_and_bytes_per_token_over_the_period(meter, clock):
    # Arrange
    _serve(meter, size=100)
    clock.now = T0 + timedelta(seconds=30)
    _serve(meter, size=50)

    # Act
    [receipt] = meter.drain()

    # Assert
    assert (receipt.id, receipt.channel, receipt.token_jti) == ("r1", "surf", "tok-1")
    assert (receipt.files_served, receipt.bytes_served) == (2, 150)
    assert (receipt.period_start, receipt.period_end) == (T0, T0 + timedelta(seconds=30))


def test_drain_without_token_counts_per_declared_agent_and_names_no_client(meter):
    # Arrange
    for agent in ("GPTBot", "GPTBot", "ClaudeBot", None):
        meter.record("toy-repo", "open-data", size=10, declared_agent=agent)

    # Act
    receipts = meter.drain()

    # Assert
    assert sorted(
        (r.declared_agent or "", r.files_served, r.client_id, r.token_jti) for r in receipts
    ) == [("", 1, None, None), ("ClaudeBot", 1, None, None), ("GPTBot", 2, None, None)]


def test_drain_keeps_token_and_anonymous_counts_apart(meter):
    # Arrange
    _serve(meter)
    meter.record("toy-repo", "open-data", size=100, declared_agent="GPTBot")

    # Act
    receipts = meter.drain()

    # Assert
    assert sorted((r.client_id or "", r.declared_agent or "") for r in receipts) == [
        ("", "GPTBot"),
        ("bot-1", ""),
    ]


def test_drain_gives_one_receipt_per_token_and_then_starts_over(meter):
    # Arrange
    _serve(meter, jti="tok-1")
    _serve(meter, jti="tok-2", client_id="bot-2")

    # Act
    first = meter.drain()
    second = meter.drain()

    # Assert
    assert sorted(r.token_jti for r in first) == ["tok-1", "tok-2"]
    assert second == []


def test_flush_sends_receipts_once(meter):
    # Arrange
    reporter = FakeReporter()
    _serve(meter)

    # Act
    sent = UsageFlusher(meter, reporter).flush()
    UsageFlusher(meter, reporter).flush()

    # Assert
    assert sent == 1
    assert len(reporter.sent) == 1


def test_flush_with_nothing_served_sends_nothing(meter):
    # Arrange
    reporter = FakeReporter()

    # Act
    sent = UsageFlusher(meter, reporter).flush()

    # Assert
    assert (sent, reporter.sent) == (0, [])


def test_flush_after_transient_failure_resends_same_receipt_ids(meter):
    # Arrange: the gateway is down for the first flush
    reporter = FakeReporter(ReportFailed("gateway down"))
    flusher = UsageFlusher(meter, reporter)
    _serve(meter)
    flusher.flush()
    _serve(meter, jti="tok-2")

    # Act
    sent = flusher.flush()

    # Assert: the kept receipt goes again with its ID, so the gateway counts it once
    assert sent == 2
    assert sorted(r.id for r in reporter.sent[0]) == ["r1", "r2"]


def test_flush_rejected_report_is_dropped(meter):
    # Arrange
    reporter = FakeReporter(ReportRejected("unknown token"))
    flusher = UsageFlusher(meter, reporter)
    _serve(meter)

    # Act
    sent = flusher.flush()
    flusher.flush()

    # Assert
    assert sent == 0
    assert reporter.sent == []
