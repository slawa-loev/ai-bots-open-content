"""Contract tests for revoking a bot and the revocation list (failure demo F4)."""

import base64
from pathlib import Path

from dabgw.crypto.dpop import create_proof
from dabgw.spec.revocations import RevocationList
from dabgw.spec.rsl import license_xml
from dabgw.terms.registry import load_terms

OPEN_DATA = load_terms(
    Path(__file__).parents[3] / "fixtures" / "terms" / "toy-repo.yaml"
).collection("open-data")


def _revoke(client, client_id, token, reason="ignored the terms"):
    return client.put(
        f"/admin/bots/{client_id}/revocation",
        json={"reason": reason},
        headers={"X-Admin-Token": token},
    )


def test_revoke_lists_the_bot_records_it_and_refuses_new_tokens(
    client, registered, bot_key, admin_token
):
    # Act
    response = _revoke(client, registered["client_id"], admin_token)

    # Assert
    assert response.status_code == 200
    assert response.json()["reason"] == "ignored the terms"
    listed = RevocationList.model_validate(client.get("/revocations").json())
    assert [bot.client_id for bot in listed.revoked] == [registered["client_id"]]
    kinds = [e["kind"] for e in client.get("/ledger").json()["entries"]]
    assert kinds[-1] == "bot.revoked"
    secret = f"{registered['client_id']}:{registered['client_secret']}"
    token = client.post(
        "/olp/toy-repo/token",
        data={
            "grant_type": "client_credentials",
            "license": license_xml(OPEN_DATA.licences[0]),
            "resource": OPEN_DATA.url,
        },
        headers={
            "Authorization": "Basic " + base64.b64encode(secret.encode()).decode(),
            "DPoP": create_proof(bot_key, "POST", "http://testserver/olp/toy-repo/token"),
        },
    )
    assert (token.status_code, token.json()["error"]) == (401, "invalid_client")


def test_revocations_is_empty_at_start(client):
    # Act / Assert
    assert client.get("/revocations").json() == {"revoked": []}


def test_revoke_unknown_bot_returns_404(client, admin_token):
    # Act / Assert
    assert _revoke(client, "bot-nope", admin_token).status_code == 404


def test_revoke_with_wrong_admin_token_returns_403(client, registered):
    # Act / Assert
    assert _revoke(client, registered["client_id"], "wrong").status_code == 403
