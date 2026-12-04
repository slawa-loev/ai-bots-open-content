"""Unit tests for the gateway's ledger service."""

import threading
from datetime import UTC, datetime

import pytest

from dabgw.gateway.application.ledger import Ledger
from dabgw.spec.ledger import GENESIS, check_chain

AT = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)


@pytest.fixture
def ledger():
    return Ledger(clock=lambda: AT)


def test_record_first_entry_starts_the_chain(ledger):
    # Act
    entry = ledger.record("bot.registered", client_id="bot-1", data={"name": "Example crawler"})

    # Assert
    assert (entry.seq, entry.at, entry.prev_hash) == (1, AT, GENESIS)
    assert ledger.head() == entry


def test_record_many_entries_form_an_unbroken_chain(ledger):
    # Act
    for n in range(5):
        ledger.record("bot.registered", client_id=f"bot-{n}")

    # Assert
    assert check_chain(ledger.entries()).ok


def test_record_from_many_threads_keeps_the_chain(ledger):
    # Arrange: the API runs sync endpoints in a thread pool
    def write():
        for _ in range(50):
            ledger.record("token.issued", client_id="bot-1")

    threads = [threading.Thread(target=write) for _ in range(4)]

    # Act
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    # Assert
    entries = ledger.entries()
    assert len(entries) == 200
    assert check_chain(entries).ok


def test_entries_since_returns_only_later_entries(ledger):
    # Arrange
    for n in range(4):
        ledger.record("bot.registered", client_id=f"bot-{n}")

    # Act
    later = ledger.entries(since=2)

    # Assert
    assert [e.seq for e in later] == [3, 4]


def test_head_of_empty_ledger_is_none(ledger):
    # Act / Assert
    assert ledger.head() is None


def test_find_matches_kind_ids_and_data_fields(ledger):
    # Arrange
    ledger.record("terms.accepted", provider="p", client_id="bot-1", data={"collection": "a"})
    ledger.record("terms.accepted", provider="p", client_id="bot-1", data={"collection": "b"})
    ledger.record("terms.accepted", provider="p", client_id="bot-2", data={"collection": "a"})
    ledger.record("token.issued", provider="p", client_id="bot-1", data={"collection": "a"})

    # Act
    found = ledger.find("terms.accepted", provider="p", client_id="bot-1", collection="a")

    # Assert
    assert [e.seq for e in found] == [1]
