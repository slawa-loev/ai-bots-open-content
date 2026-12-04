"""End-to-end: a provider's statement after an S2 crawl, checked against the ledger."""

import json
import os
import subprocess
import time

import httpx
import pytest

from dabgw.spec.statements import Statement, StatementLine, main

pytestmark = pytest.mark.e2e

GATEWAY_URL = os.environ.get("DABGW_E2E_GATEWAY", "http://localhost:8100")


def _s2_crawl() -> dict:
    command = ["docker", "compose", "run", "--rm", "--quiet-pull", "crawler"]
    args = ["http://origin:8082", "open-data", "--limit", "3", "--giveback"]
    result = subprocess.run(  # noqa: S603 - fixed command, test input only
        [*command, *args], capture_output=True, text=True, timeout=120, check=True
    )
    return json.loads(result.stdout.strip().splitlines()[-1])


def _line(client_id: str) -> StatementLine | None:
    statement = Statement.model_validate(httpx.get(GATEWAY_URL + "/statements/toy-repo").json())
    return next((line for line in statement.lines if line.client_id == client_id), None)


def test_statement_after_s2_crawl_shows_usage_and_matches_the_ledger(capsys):
    # Arrange: S2, then wait for the channel's usage report (every 2 s in compose)
    client_id = _s2_crawl()["client_id"]
    deadline = time.monotonic() + 10
    while (line := _line(client_id)) is not None and not line.receipts:
        if time.monotonic() > deadline:
            break
        time.sleep(0.5)

    # Act
    line = _line(client_id)
    status = main([GATEWAY_URL, "toy-repo"])

    # Assert
    assert line is not None
    assert (line.collection, line.files) == ("open-data", 3)
    assert [g.offer for g in line.giveback] == ["curation-fund"]
    assert len(line.terms_versions) == 1
    assert status == 0, capsys.readouterr().out
