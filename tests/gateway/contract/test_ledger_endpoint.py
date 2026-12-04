"""Contract tests for GET /ledger."""

from dabgw.spec.ledger import GENESIS, LedgerPage, check_chain


def test_get_ledger_empty_has_genesis_head(client):
    # Act
    response = client.get("/ledger")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"entries": [], "head_seq": 0, "head_hash": GENESIS}


def test_get_ledger_after_check_in_holds_a_checkable_chain(client, registered, admin_token):
    # Arrange
    client.put(
        f"/admin/bots/{registered['client_id']}/revocation",
        json={},
        headers={"X-Admin-Token": admin_token},
    )

    # Act
    page = LedgerPage.model_validate(client.get("/ledger").json())

    # Assert
    assert [e.kind for e in page.entries] == ["bot.registered", "bot.revoked"]
    assert check_chain(page.entries).ok
    assert (page.head_seq, page.head_hash) == (2, page.entries[-1].hash)


def test_get_ledger_since_returns_only_later_entries(client, registered, admin_token):
    # Arrange
    client.put(
        f"/admin/bots/{registered['client_id']}/revocation",
        json={},
        headers={"X-Admin-Token": admin_token},
    )

    # Act
    page = client.get("/ledger", params={"since": 1}).json()

    # Assert
    assert [e["seq"] for e in page["entries"]] == [2]
    assert page["head_seq"] == 2


def test_get_ledger_negative_since_is_rejected(client):
    # Act / Assert
    assert client.get("/ledger", params={"since": -1}).status_code == 422
