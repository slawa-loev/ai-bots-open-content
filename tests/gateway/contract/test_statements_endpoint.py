"""Contract tests for ``GET /statements/{provider}``."""

from pathlib import Path

import jwt
import pytest

from dabgw.crypto.dpop import create_proof
from dabgw.spec.ledger import LedgerPage
from dabgw.spec.rsl import license_xml
from dabgw.spec.statements import Statement, build_statement
from dabgw.terms.registry import load_terms
from support import basic_auth

TERMS_FILE = Path(__file__).parents[3] / "fixtures" / "terms" / "toy-repo.yaml"
OPEN_DATA = load_terms(TERMS_FILE).collection("open-data")


@pytest.fixture
def s2_run(client, registered, bot_key, channel_secret):
    """S2 at the gateway: a give-back commitment, a token, one usage receipt."""
    bot_auth = {"Authorization": basic_auth(registered["client_id"], registered["client_secret"])}
    client.post(
        "/giveback/toy-repo/commitments",
        json={"collection": "open-data", "offer": "curation-fund"},
        headers=bot_auth,
    )
    form = {
        "grant_type": "client_credentials",
        "license": license_xml(OPEN_DATA.licences[0]),
        "resource": OPEN_DATA.url,
    }
    proof = create_proof(bot_key, "POST", "http://testserver/olp/toy-repo/token")
    response = client.post("/olp/toy-repo/token", data=form, headers={**bot_auth, "DPoP": proof})
    claims = jwt.decode(response.json()["access_token"], options={"verify_signature": False})
    receipt = {
        "id": "r1",
        "channel": "surf",
        "provider": "toy-repo",
        "collection": "open-data",
        "client_id": registered["client_id"],
        "token_jti": claims["jti"],
        "files_served": 3,
        "bytes_served": 3072,
        "period_start": "2026-01-01T12:00:00Z",
        "period_end": "2026-01-01T12:01:00Z",
    }
    client.post(
        "/reports",
        json={"receipts": [receipt]},
        headers={"Authorization": basic_auth("surf", channel_secret)},
    )
    return registered["client_id"], claims["terms_version"]


def test_get_statement_after_s2_has_the_bots_line(client, s2_run):
    # Arrange
    client_id, terms_version = s2_run

    # Act
    response = client.get("/statements/toy-repo")

    # Assert
    assert response.status_code == 200
    [line] = Statement.model_validate(response.json()).lines
    assert (line.client_id, line.bot, line.collection) == (
        client_id,
        "Example crawler",
        "open-data",
    )
    assert (line.tokens, line.receipts, line.files, line.bytes) == (1, 1, 3, 3072)
    assert line.terms_versions == [terms_version]
    assert [(g.offer, g.fulfilled) for g in line.giveback] == [("curation-fund", False)]


def test_get_statement_matches_one_computed_from_the_ledger(client, s2_run):
    # Act
    statement = Statement.model_validate(client.get("/statements/toy-repo").json())

    # Assert: anyone with the ledger gets the same statement
    page = LedgerPage.model_validate(client.get("/ledger").json())
    assert statement == build_statement(page.entries, "toy-repo")
    assert statement.head_hash == page.head_hash


def test_get_statement_unknown_provider_returns_404(client):
    # Act / Assert
    assert client.get("/statements/nobody").status_code == 404
