"""Tests for the HTTP JWKS fetcher, with a mocked HTTP transport."""

import gzip

import httpx
import pytest

from dabgw.gateway.application.ports import JwksFetchError
from dabgw.gateway.connectors.jwks import HttpJwksFetcher

URL = "http://crawler.example.org/jwks.json"


def _fetcher(response: httpx.Response | Exception) -> HttpJwksFetcher:
    def handler(request: httpx.Request) -> httpx.Response:
        if isinstance(response, Exception):
            raise response
        return response

    return HttpJwksFetcher(httpx.Client(transport=httpx.MockTransport(handler)))


def test_fetch_valid_jwks_returns_key_objects_only():
    # Arrange
    fetcher = _fetcher(httpx.Response(200, json={"keys": [{"kty": "EC"}, "junk"]}))

    # Act / Assert
    assert fetcher.fetch(URL) == {"keys": [{"kty": "EC"}]}


def test_fetch_oversized_chunked_body_raises_before_reading_it_all():
    # Arrange: a 1 MB body; a fetcher that respects the cap stops after ~64 chunks
    read = 0

    def endless():
        nonlocal read
        for _ in range(1000):
            read += 1
            yield b"x" * 1024

    # Act / Assert
    with pytest.raises(JwksFetchError, match="too large"):
        _fetcher(httpx.Response(200, content=endless())).fetch(URL)
    assert read < 100


def test_fetch_request_asks_for_identity_encoding():
    # Arrange
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"keys": []})

    fetcher = HttpJwksFetcher(httpx.Client(transport=httpx.MockTransport(handler)))

    # Act
    fetcher.fetch(URL)

    # Assert
    assert seen[0].headers["Accept-Encoding"] == "identity"


def test_fetch_compressed_answer_raises_before_decompressing_it():
    # Arrange: a small gzip body that would expand far past the cap
    bomb = gzip.compress(b"x" * 10_000_000)
    response = httpx.Response(200, content=bomb, headers={"Content-Encoding": "gzip"})

    # Act / Assert
    with pytest.raises(JwksFetchError, match="encoded"):
        _fetcher(response).fetch(URL)


def test_fetch_declared_length_over_cap_raises_before_reading():
    # Arrange
    response = httpx.Response(200, content=b"{}", headers={"Content-Length": "70000"})

    # Act / Assert
    with pytest.raises(JwksFetchError, match="too large"):
        _fetcher(response).fetch(URL)


@pytest.mark.parametrize(
    ("response", "message"),
    [
        (httpx.ConnectError("refused"), "cannot fetch"),
        (httpx.Response(302, headers={"Location": "http://evil/"}), "302"),
        (httpx.Response(200, content=b"x" * 70_000), "too large"),
        (httpx.Response(200, content=b"not json"), "not JSON"),
        (httpx.Response(200, json={"keys": "nope"}), "not a JWKS"),
        (httpx.Response(200, json=[1, 2]), "not a JWKS"),
    ],
)
def test_fetch_bad_answer_raises(response, message):
    # Act / Assert
    with pytest.raises(JwksFetchError, match=message):
        _fetcher(response).fetch(URL)
