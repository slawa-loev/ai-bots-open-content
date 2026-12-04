"""Integration tests for the HTTP origin reader, with the origin faked by httpx."""

import json

import httpx
import pytest

from dabgw.bulk.application.ports import OriginError
from dabgw.bulk.connectors.http import HARVESTER_USER_AGENT, HttpOrigin

INDEX = {"provider": "toy-repo", "collection": "open-data", "title": "t", "items": []}


def _origin(handler, **kwargs):
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return HttpOrigin(client, sleep=lambda _: None, **kwargs)


def test_index_parses_the_collection_index_and_names_the_harvester():
    # Arrange
    seen = []

    def handler(request):
        seen.append(request.headers["user-agent"])
        return httpx.Response(200, content=json.dumps(INDEX))

    # Act
    index = _origin(handler).index("http://origin:8080/metadata/open-data.json")

    # Assert
    assert index.collection == "open-data"
    assert seen == [HARVESTER_USER_AGENT]


def test_file_waits_out_a_429_and_returns_the_bytes():
    # Arrange
    answers = iter([httpx.Response(429), httpx.Response(200, content=b"abc")])

    # Act
    data = _origin(lambda request: next(answers)).file("http://origin:8080/files/open-data/a")

    # Assert
    assert data == b"abc"


@pytest.mark.parametrize(
    ("response", "message"),
    [
        (httpx.Response(404), "404"),
        (httpx.Response(200, content=b"x" * 11), "larger than 10 bytes"),
    ],
)
def test_file_refusal_or_oversize_raises_origin_error(response, message):
    # Act / Assert
    with pytest.raises(OriginError, match=message):
        _origin(lambda request: response, max_bytes=10).file("http://origin:8080/files/a")


def test_index_that_is_not_an_index_raises_origin_error():
    # Act / Assert
    with pytest.raises(OriginError, match="not a collection index"):
        _origin(lambda request: httpx.Response(200, content=b"[]")).index("http://o/m.json")


def test_network_error_raises_origin_error():
    # Arrange
    def handler(request):
        raise httpx.ConnectError("refused")

    # Act / Assert
    with pytest.raises(OriginError, match="refused"):
        _origin(handler).file("http://origin:8080/files/a")
