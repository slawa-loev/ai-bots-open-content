"""Unit tests for the ledger's wire format and hash chain."""

from datetime import UTC, datetime

from dabgw.spec.ledger import GENESIS, LedgerEntry, LedgerPage, chain, check_chain, main

AT = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)


def _entries(count: int) -> list[LedgerEntry]:
    entries: list[LedgerEntry] = []
    for n in range(count):
        entries.append(
            chain(
                entries[-1] if entries else None,
                kind="bot.registered",
                at=AT,
                client_id=f"bot-{n}",
                data={"name": f"bot-{n}"},
            )
        )
    return entries


def test_chain_first_entry_links_to_genesis():
    # Act
    [entry] = _entries(1)

    # Assert
    assert (entry.seq, entry.prev_hash) == (1, GENESIS)
    assert entry.hash.startswith("sha256:")
    assert entry.hash != GENESIS


def test_chain_next_entry_links_to_previous_hash():
    # Act
    first, second = _entries(2)

    # Assert
    assert (second.seq, second.prev_hash) == (2, first.hash)


def test_check_chain_intact_entries_is_ok():
    # Act
    result = check_chain(_entries(3))

    # Assert
    assert result.ok
    assert (result.entries, result.broken_at, result.reason) == (3, None, None)


def test_check_chain_survives_json_round_trip():
    # Arrange: what a reader gets from GET /ledger
    entries = [LedgerEntry.model_validate_json(e.model_dump_json()) for e in _entries(3)]

    # Act / Assert
    assert check_chain(entries).ok


def test_check_chain_changed_data_is_broken_at_that_entry():
    # Arrange: someone edits the second entry after the fact
    entries = _entries(3)
    entries[1] = entries[1].model_copy(update={"data": {"name": "forged"}})

    # Act
    result = check_chain(entries)

    # Assert
    assert (result.ok, result.broken_at, result.reason) == (False, 2, "hash does not match")


def test_check_chain_removed_entry_is_broken_at_the_gap():
    # Arrange
    first, _, third = _entries(3)

    # Act
    result = check_chain([first, third])

    # Assert
    assert (result.ok, result.broken_at, result.reason) == (False, 3, "seq should be 2")


def test_check_chain_rehashed_entry_is_broken_at_the_next_link():
    # Arrange: the edited entry is rehashed, so the next one no longer links to it
    entries = _entries(3)
    edited = entries[1].model_copy(update={"data": {"name": "forged"}})
    entries[1] = edited.model_copy(update={"hash": edited.compute_hash()})

    # Act
    result = check_chain(entries)

    # Assert
    assert (result.ok, result.broken_at, result.reason) == (
        False,
        3,
        "prev_hash does not match entry 2",
    )


def test_check_chain_empty_list_is_ok():
    # Act / Assert
    assert check_chain([]).ok


def _page_url(tmp_path, entries, head_hash=None):
    page = LedgerPage(
        entries=entries,
        head_seq=len(entries),
        head_hash=head_hash or (entries[-1].hash if entries else GENESIS),
    )
    path = tmp_path / "ledger.json"
    path.write_text(page.model_dump_json())
    return path.as_uri()


def test_main_intact_ledger_exits_zero(tmp_path, capsys):
    # Act
    status = main([_page_url(tmp_path, _entries(3))])

    # Assert
    assert status == 0
    assert capsys.readouterr().out.startswith("ok: 3 entries, head 3 sha256:")


def test_main_broken_ledger_exits_one(tmp_path, capsys):
    # Arrange
    entries = _entries(3)
    entries[1] = entries[1].model_copy(update={"data": {"name": "forged"}})

    # Act
    status = main([_page_url(tmp_path, entries)])

    # Assert
    assert status == 1
    assert capsys.readouterr().out == "broken at entry 2: hash does not match\n"


def test_main_wrong_head_exits_one(tmp_path, capsys):
    # Act
    status = main([_page_url(tmp_path, _entries(2), head_hash=GENESIS)])

    # Assert
    assert status == 1
    assert "head_hash" in capsys.readouterr().out


def test_main_without_url_prints_usage(capsys):
    # Act / Assert
    assert main([]) == 2
    assert "usage" in capsys.readouterr().err
