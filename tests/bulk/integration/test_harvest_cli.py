"""Integration test: ``python -m dabgw.bulk.harvest`` against faked HTTP services.

The gateway's directory is built from the fixture terms; the origin serves a
small index. Both are faked at the HTTP boundary.
"""

import hashlib
import json
from pathlib import Path

import httpx
import pytest

from dabgw.bulk.harvest import main
from dabgw.gateway.domain.directory import build_directory, load_channels
from dabgw.terms.registry import load_terms

FIXTURES = Path(__file__).parents[3] / "fixtures"


def _handler(request):
    terms = load_terms(FIXTURES / "terms" / "toy-repo.yaml")
    if request.url.path == "/takedowns":
        takedown = {
            "seq": 1,
            "id": "td-1",
            "provider": "toy-repo",
            "collection": "open-data",
            "path": "/files/open-data/a.csv",
            "at": "2026-10-03T12:00:00Z",
        }
        return httpx.Response(200, content=json.dumps({"last_seq": 1, "takedowns": [takedown]}))
    if request.url.host == "gateway":
        channels = load_channels(FIXTURES / "channels.yaml")
        directory = build_directory([terms], channels, gateway_url="http://gateway:8000")
        return httpx.Response(200, content=directory.model_dump_json())
    if request.url.path.startswith("/metadata/"):
        collection = request.url.path.removeprefix("/metadata/").removesuffix(".json")
        item = {
            "pid": "pid:a",
            "path": f"/files/{collection}/a.csv",
            "media_type": "text/csv",
            "size": 3,
            "sha256": hashlib.sha256(b"aaa").hexdigest(),
            "licence": terms.collection(collection).licence,
            "modified": "2026-01-01T00:00:00Z",
        }
        index = {"provider": "toy-repo", "collection": collection, "title": "t", "items": [item]}
        return httpx.Response(200, content=json.dumps(index))
    return httpx.Response(200, content=b"aaa")


@pytest.fixture
def client():
    return httpx.Client(transport=httpx.MockTransport(_handler))


def _run(tmp_path, client, *extra):
    argv = ["--directory", "http://gateway:8000/directory", "--store", str(tmp_path), *extra]
    return main(argv, client=client)


def test_main_harvests_every_collection_offered_on_the_channel(tmp_path, client, capsys):
    # Act
    code = _run(tmp_path, client)

    # Assert
    assert code == 0
    lines = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [(r["collection"], r["created"]) for r in lines] == [
        ("open-data", 1),
        ("dvnl-cc0", 1),
        ("dvnl-cc-by", 1),
    ]
    assert (tmp_path / "toy-repo" / "open-data" / "manifest.json").exists()


def test_main_with_takedowns_leaves_taken_down_items_out(tmp_path, client, capsys):
    # Act
    code = _run(tmp_path, client, "--takedowns", "http://gateway:8000/takedowns")

    # Assert
    assert code == 0
    lines = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [(r["collection"], r["created"], r["taken_down"]) for r in lines] == [
        ("open-data", 0, 1),
        ("dvnl-cc0", 1, 0),
        ("dvnl-cc-by", 1, 0),
    ]


def test_main_only_green_oa_is_refused(tmp_path, client, capsys):
    # Act
    code = _run(tmp_path, client, "--only", "toy-repo/green-oa")

    # Assert: scenario S4
    assert code == 1
    result = json.loads(capsys.readouterr().out)
    assert result == {
        "provider": "toy-repo",
        "collection": "green-oa",
        "refused": "toy-repo/green-oa is not mirrorable",
    }


def test_main_only_unknown_collection_is_refused(tmp_path, client, capsys):
    # Act
    code = _run(tmp_path, client, "--only", "toy-repo/nope")

    # Assert
    assert code == 1
    assert "not in the directory" in capsys.readouterr().out


def test_main_origin_failure_is_reported_as_an_error(tmp_path, capsys):
    # Arrange: the origin refuses the index
    def handler(request):
        if request.url.host == "origin":
            return httpx.Response(503)
        return _handler(request)

    # Act
    code = _run(tmp_path, httpx.Client(transport=httpx.MockTransport(handler)))

    # Assert
    assert code == 1
    lines = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert all("503" in line["error"] for line in lines)


def test_main_with_redirects_writes_one_map_per_provider_folder_with_every_collection(
    tmp_path, client
):
    # Arrange: a first run harvests everything; the second only open-data
    store, redirects = tmp_path / "store", tmp_path / "redirects"
    _run(store, client, "--redirects", str(redirects))

    # Act
    _run(store, client, "--only", "toy-repo/open-data", "--redirects", str(redirects))

    # Assert
    text = (redirects / "toy-repo" / "surf.map").read_text()
    assert '"/files/open-data/a.csv" "http://bulk:8000/toy-repo/files/open-data/a.csv";' in text
    assert '"/files/dvnl-cc0/a.csv" "http://bulk:8000/toy-repo/files/dvnl-cc0/a.csv";' in text
    assert [p.name for p in redirects.iterdir()] == ["toy-repo"]
    assert [p.name for p in (redirects / "toy-repo").iterdir()] == ["surf.map"]


def test_main_with_redirects_leaves_taken_down_items_out(tmp_path, client):
    # Act
    _run(
        tmp_path / "store",
        client,
        "--takedowns",
        "http://gateway:8000/takedowns",
        "--redirects",
        str(tmp_path / "r"),
    )

    # Assert
    text = (tmp_path / "r" / "toy-repo" / "surf.map").read_text()
    assert "/files/open-data/a.csv" not in text
    assert "/files/dvnl-cc0/a.csv" in text
