"""Contract tests for ``PUT /admin/providers/{provider}/terms`` (scenario S5)."""

from pathlib import Path

import pytest

from dabgw.spec.rsl import parse_rsl
from dabgw.terms.registry import load_terms

FIXTURES = Path(__file__).parents[3] / "fixtures"
VARIANT_FILE = FIXTURES / "terms-variants" / "toy-repo-s5.yaml"
URL = "/admin/providers/toy-repo/terms"


def _put(client, token, body, url=URL):
    return client.put(url, content=body, headers={"X-Admin-Token": token})


def _open_data(client):
    entries = client.get("/directory").json()["collections"]
    return next(e for e in entries if e["collection"] == "open-data")


def test_put_terms_changes_rsl_and_records_it(client, admin_token):
    # Act
    response = _put(client, admin_token, VARIANT_FILE.read_text())

    # Assert
    assert response.status_code == 200
    body = response.json()
    assert (body["changed"], body["collections"]) == (True, ["open-data"])
    assert body["version"] != body["previous_version"]
    rsl = parse_rsl(client.get("/rsl/toy-repo.xml").content)
    assert len(rsl.contents[0].licences) == 2
    changes = [e for e in client.get("/ledger").json()["entries"] if e["kind"] == "terms.changed"]
    assert [e["data"]["to"] for e in changes] == [body["version"]]


def test_put_terms_as_json_updates_the_directory(client, admin_token):
    # Arrange: the variant without open-data's give-back offer, sent as JSON
    variant = load_terms(VARIANT_FILE)
    open_data = variant.collection("open-data").model_copy(update={"giveback": []})
    others = [c for c in variant.collections if c.id != "open-data"]
    terms = variant.model_copy(update={"collections": [open_data, *others]})

    # Act
    response = _put(client, admin_token, terms.model_dump_json())

    # Assert
    assert response.status_code == 200
    entry = _open_data(client)
    assert (entry["giveback"], entry["giveback_url"]) == ([], None)


def test_put_same_terms_changes_nothing(client, admin_token):
    # Act
    response = _put(client, admin_token, (FIXTURES / "terms" / "toy-repo.yaml").read_text())

    # Assert
    assert response.status_code == 200
    assert response.json()["changed"] is False


@pytest.mark.parametrize(
    ("url", "replace", "status"),
    [
        (URL, ("collections:", "collections: ["), 400),
        (URL, ("collections:", "unknown_key: 1\ncollections:"), 400),
        ("/admin/providers/other/terms", None, 400),
        ("/admin/providers/nobody/terms", ("provider: toy-repo", "provider: nobody"), 404),
    ],
)
def test_put_bad_terms_is_refused(client, admin_token, url, replace, status):
    # Arrange: broken YAML, an unknown field, another provider's terms, an unknown provider
    body = VARIANT_FILE.read_text()
    if replace is not None:
        body = body.replace(*replace, 1)

    # Act
    response = _put(client, admin_token, body, url)

    # Assert
    assert response.status_code == status


def test_put_terms_without_admin_token_returns_403(client):
    # Act
    response = client.put(URL, content=VARIANT_FILE.read_text())

    # Assert
    assert response.status_code == 403
