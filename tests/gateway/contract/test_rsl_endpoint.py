"""Contract tests for the gateway's RSL documents."""

from dabgw.spec.rsl import parse_rsl


def test_rsl_known_provider_returns_rsl_document(client):
    # Act
    response = client.get("/rsl/toy-repo.xml")

    # Assert
    assert response.status_code == 200
    assert response.headers["Content-Type"].startswith("application/rsl+xml")
    document = parse_rsl(response.content)
    assert [c.url for c in document.contents] == [
        "/files/open-data/",
        "/files/green-oa/",
        "/files/dvnl-cc0/",
        "/files/dvnl-cc-by/",
    ]


def test_rsl_unknown_provider_returns_404(client):
    # Act / Assert
    assert client.get("/rsl/nope.xml").status_code == 404


def test_healthz_returns_ok(client):
    # Act / Assert
    assert client.get("/healthz").json() == {"status": "ok"}


def test_index_names_service_and_links_docs(client):
    # Act
    response = client.get("/")

    # Assert
    assert response.status_code == 200
    body = response.json()
    assert body["service"] == "DAB gateway PoC"
    assert client.get(body["docs"]).status_code == 200
