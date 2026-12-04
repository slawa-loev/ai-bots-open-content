"""End-to-end: the gateway's RSL documents, licence server, issuer JWKS and directory."""

import json
from pathlib import Path

import httpx
import pytest

from dabgw.spec.rsl import parse_rsl

pytestmark = pytest.mark.e2e

GATEWAY_URL = "http://localhost:8100"


def test_robots_licence_line_resolves_to_rsl_whose_licence_server_answers(origin):
    # Arrange: robots.txt names the gateway by its in-stack host name
    lines = origin.get("/robots.txt").text.splitlines()
    line = next(row for row in lines if row.startswith("License:"))
    path = httpx.URL(line.split(":", 1)[1].strip()).path

    # Act: follow the licence line to the RSL document, then to its licence server
    response = httpx.get(GATEWAY_URL + path)
    document = parse_rsl(response.content)
    server = httpx.URL(document.contents[0].server)
    unauthenticated = httpx.post(GATEWAY_URL + server.path + "/token", data={"grant_type": "x"})

    # Assert
    assert response.status_code == 200
    assert {c.server for c in document.contents} == {"http://gateway:8000/olp/toy-repo"}
    assert unauthenticated.status_code == 401
    assert unauthenticated.json()["error"] == "invalid_client"


def test_gateway_jwks_matches_the_issuer_key_on_disk():
    # Arrange
    on_disk = json.loads(Path("var/keys/issuer.jwks.json").read_text())

    # Act
    response = httpx.get(GATEWAY_URL + "/.well-known/jwks.json")

    # Assert
    assert response.json() == on_disk


def test_directory_offers_open_data_on_the_surf_channel():
    # Act
    body = httpx.get(GATEWAY_URL + "/directory").json()

    # Assert
    collections = {c["collection"]: c for c in body["collections"]}
    assert [a["channel"] for a in collections["open-data"]["access"]] == [None, "surf"]
    assert [a["kind"] for a in collections["green-oa"]["access"]] == ["origin"]
