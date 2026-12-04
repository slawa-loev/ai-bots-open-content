"""Unit tests for statements built from the ledger."""

from datetime import UTC, datetime

from dabgw.spec.ledger import GENESIS, LedgerEntry, LedgerPage, chain
from dabgw.spec.statements import (
    GiveBackLine,
    StatementLine,
    WithoutTokenLine,
    build_statement,
    check_statement,
    main,
)

AT = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)


def _ledger(*events: tuple[str, str | None, str | None, dict]) -> list[LedgerEntry]:
    """Chain ``(kind, provider, client_id, data)`` events into ledger entries."""
    entries: list[LedgerEntry] = []
    for kind, provider, client_id, data in events:
        entries.append(
            chain(
                entries[-1] if entries else None,
                kind=kind,
                at=AT,
                provider=provider,
                client_id=client_id,
                data=data,
            )
        )
    return entries


def _usage(collection: str, files: int, size: int, *, provider: str = "toy-repo") -> tuple:
    data = {"collection": collection, "files": files, "bytes": size, "channel": "surf"}
    return ("usage.reported", provider, "bot-a", data)


S2_LEDGER = _ledger(
    ("bot.registered", None, "bot-a", {"name": "Example crawler"}),
    ("terms.accepted", "toy-repo", "bot-a", {"collection": "open-data", "terms_version": "v1"}),
    ("token.issued", "toy-repo", "bot-a", {"jti": "j1", "collection": "open-data"}),
    (
        "giveback.committed",
        "toy-repo",
        "bot-a",
        {
            "commitment": "gb-1",
            "collection": "open-data",
            "offer": "curation-fund",
            "kind": "contribution",
        },
    ),
    ("token.issued", "toy-repo", "bot-a", {"jti": "j2", "collection": "open-data"}),
    _usage("open-data", 3, 3072),
    _usage("open-data", 2, 1024),
    ("giveback.fulfilled", "toy-repo", "bot-a", {"commitment": "gb-1", "note": "paid"}),
    ("terms.changed", "toy-repo", None, {"from": "v1", "to": "v2", "collections": ["open-data"]}),
    ("terms.accepted", "toy-repo", "bot-a", {"collection": "open-data", "terms_version": "v2"}),
    ("terms.accepted", "toy-repo", "bot-a", {"collection": "open-data", "terms_version": "v2"}),
    ("token.issued", "toy-repo", "bot-b", {"jti": "j3", "collection": "green-oa"}),
    _usage("open-data", 9, 9999, provider="other-repo"),
)


def test_build_statement_sums_one_line_per_bot_and_collection():
    # Act
    statement = build_statement(S2_LEDGER, "toy-repo")

    # Assert
    assert (statement.provider, statement.terms_changes) == ("toy-repo", 1)
    assert (statement.head_seq, statement.head_hash) == (len(S2_LEDGER), S2_LEDGER[-1].hash)
    assert statement.lines == [
        StatementLine(
            client_id="bot-a",
            bot="Example crawler",
            collection="open-data",
            tokens=2,
            receipts=2,
            files=5,
            bytes=4096,
            terms_versions=["v1", "v2"],
            giveback=[
                GiveBackLine(
                    commitment="gb-1",
                    offer="curation-fund",
                    kind="contribution",
                    fulfilled=True,
                )
            ],
        ),
        StatementLine(client_id="bot-b", collection="green-oa", tokens=1),
    ]


def test_build_statement_other_provider_sees_only_its_own_usage():
    # Act
    statement = build_statement(S2_LEDGER, "other-repo")

    # Assert
    [line] = statement.lines
    assert (line.client_id, line.files, line.giveback) == ("bot-a", 9, [])
    assert statement.terms_changes == 0


def _unverified(agent: str | None, files: int, *, provider: str = "toy-repo") -> tuple:
    data = {
        "collection": "open-data",
        "declared_agent": agent,
        "files": files,
        "bytes": files * 10,
        "channel": "surf",
    }
    return ("usage.unverified", provider, None, data)


def test_build_statement_counts_files_without_token_apart_from_bots_per_declared_agent():
    # Arrange
    entries = _ledger(
        ("token.issued", "toy-repo", "bot-a", {"jti": "j1", "collection": "open-data"}),
        _usage("open-data", 3, 3072),
        _unverified("GPTBot", 4),
        _unverified("GPTBot", 1),
        _unverified(None, 2),
        _unverified("GPTBot", 9, provider="other-repo"),
    )

    # Act
    statement = build_statement(entries, "toy-repo")

    # Assert
    [line] = statement.lines
    assert (line.client_id, line.files) == ("bot-a", 3)
    assert statement.without_token == [
        WithoutTokenLine(collection="open-data", receipts=1, files=2, bytes=20),
        WithoutTokenLine(
            collection="open-data", declared_agent="GPTBot", receipts=2, files=5, bytes=50
        ),
    ]


def test_build_statement_empty_ledger_has_genesis_head():
    # Act
    statement = build_statement([], "toy-repo")

    # Assert
    assert (statement.head_seq, statement.head_hash, statement.lines) == (0, GENESIS, [])


def test_check_statement_built_from_an_earlier_head_finds_no_problem():
    # Arrange
    statement = build_statement(S2_LEDGER[:-2], "toy-repo")
    head = S2_LEDGER[-1]
    page = LedgerPage(entries=S2_LEDGER, head_seq=head.seq, head_hash=head.hash)

    # Act / Assert
    assert check_statement(statement, page, "toy-repo") is None


def test_check_statement_for_another_provider_finds_a_problem():
    # Arrange: a correct statement, but for a provider other than the one asked for
    statement = build_statement(S2_LEDGER, "other-repo")
    head = S2_LEDGER[-1]
    page = LedgerPage(entries=S2_LEDGER, head_seq=head.seq, head_hash=head.hash)

    # Act
    problem = check_statement(statement, page, "toy-repo")

    # Assert
    assert problem is not None
    assert "other-repo" in problem


def _gateway(tmp_path, entries, statement):
    """Write what ``GET /ledger`` and ``GET /statements/toy-repo`` answer; return the base URL."""
    head = entries[-1]
    page = LedgerPage(entries=entries, head_seq=head.seq, head_hash=head.hash)
    (tmp_path / "ledger").write_text(page.model_dump_json())
    (tmp_path / "statements").mkdir()
    (tmp_path / "statements" / "toy-repo").write_text(statement.model_dump_json())
    return tmp_path.as_uri() + "/"


def test_main_statement_matching_the_ledger_exits_zero(tmp_path, capsys):
    # Arrange: the statement was built before the last two entries were appended
    statement = build_statement(S2_LEDGER[:-2], "toy-repo")
    base = _gateway(tmp_path, S2_LEDGER, statement)

    # Act
    status = main([base, "toy-repo"])

    # Assert
    assert status == 0
    assert (
        capsys.readouterr().out
        == f"ok: 1 lines match the ledger up to entry {len(S2_LEDGER) - 2}\n"
    )


def test_main_statement_with_inflated_usage_exits_one(tmp_path, capsys):
    # Arrange
    statement = build_statement(S2_LEDGER, "toy-repo")
    inflated = statement.lines[0].model_copy(update={"files": 500})
    forged = statement.model_copy(update={"lines": [inflated, *statement.lines[1:]]})

    # Act
    status = main([_gateway(tmp_path, S2_LEDGER, forged), "toy-repo"])

    # Assert
    assert status == 1
    assert capsys.readouterr().out.startswith("statement differs from the ledger:")


def test_main_broken_ledger_exits_one(tmp_path, capsys):
    # Arrange
    entries = list(S2_LEDGER)
    entries[5] = entries[5].model_copy(update={"data": {"collection": "open-data", "files": 1}})
    statement = build_statement(S2_LEDGER, "toy-repo")

    # Act
    status = main([_gateway(tmp_path, entries, statement), "toy-repo"])

    # Assert
    assert status == 1
    assert capsys.readouterr().out == "ledger broken at entry 6: hash does not match\n"


def test_main_without_arguments_prints_usage(capsys):
    # Act / Assert
    assert main(["http://localhost:8100"]) == 2
    assert "usage" in capsys.readouterr().err
