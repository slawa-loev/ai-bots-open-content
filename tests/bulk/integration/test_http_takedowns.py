"""Integration tests: the takedown feed over HTTP, faked at the transport."""

import base64
import json

import httpx
import pytest

from dabgw.bulk.application.ports import TakedownFeedError
from dabgw.bulk.connectors.takedowns import HttpTakedownSource

URL = "http://gateway:8000/takedowns"
TAKEDOWN = {
    "seq": 2,
    "id": "td-2",
    "provider": "toy-repo",
    "collection": "open-data",
    "path": "/files/open-data/a.csv",
    "at": "2026-10-03T12:00:00Z",
}


class FakeGateway:
    """The gateway's ``/takedowns`` at the HTTP boundary."""

    def __init__(self, status=200, body=None):
        self.status = status
        self.body = (
            body if body is not None else json.dumps({"last_seq": 2, "takedowns": [TAKEDOWN]})
        )
        self.requests = []

    def handle(self, request):
        self.requests.append(request)
        if request.method == "POST":
            return httpx.Response(self.status, json={"channel": "surf"})
        return httpx.Response(self.status, content=self.body)

    def source(self):
        client = httpx.Client(transport=httpx.MockTransport(self.handle))
        return HttpTakedownSource(client, URL, channel_id="surf", secret="s3cret")


def test_fetch_asks_since_and_parses_the_feed():
    # Arrange
    gateway = FakeGateway()

    # Act
    feed = gateway.source().fetch(1)

    # Assert
    assert [t.id for t in feed.takedowns] == ["td-2"]
    assert str(gateway.requests[0].url) == URL + "?since=1"


@pytest.mark.parametrize(("status", "body"), [(500, ""), (200, "[]")])
def test_fetch_failure_raises(status, body):
    # Act / Assert
    with pytest.raises(TakedownFeedError):
        FakeGateway(status, body).source().fetch(0)


def test_confirm_posts_with_the_channel_credentials():
    # Arrange
    gateway = FakeGateway()

    # Act
    gateway.source().confirm("td-2")

    # Assert
    [request] = gateway.requests
    assert (request.method, str(request.url)) == ("POST", URL + "/td-2/confirmations")
    assert request.headers["Authorization"] == "Basic " + base64.b64encode(b"surf:s3cret").decode()


def test_confirm_refused_raises():
    # Act / Assert
    with pytest.raises(TakedownFeedError):
        FakeGateway(status=401).source().confirm("td-2")
