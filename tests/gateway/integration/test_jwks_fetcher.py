"""Tests for the HTTP JWKS fetcher, with a mocked HTTP transport."""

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
