"""Integration tests: the channel sends usage receipts to the gateway over HTTP.

The gateway is faked at the HTTP boundary.
"""

import base64
import json
from datetime import UTC, datetime

import httpx
import pytest

from dabgw.bulk.application.ports import ReportFailed, ReportRejected
from dabgw.bulk.connectors.reports import HttpUsageReporter
from dabgw.spec.receipts import UsageReceipt

URL = "http://gateway:8000/reports"
RECEIPT = UsageReceipt(
    id="r1",
    channel="surf",
    provider="toy-repo",
    collection="open-data",
    client_id="bot-1",
    token_jti="tok-1",
    files_served=1,
    bytes_served=10,
    period_start=datetime(2026, 1, 1, tzinfo=UTC),
    period_end=datetime(2026, 1, 1, tzinfo=UTC),
)


def _reporter(handler):
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return HttpUsageReporter(client, URL, channel_id="surf", secret="s3cret")


def test_send_posts_receipts_with_channel_basic_auth():
    # Arrange
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(202, json={"accepted": 1, "duplicates": 0})

    # Act
    _reporter(handler).send([RECEIPT])

    # Assert
    [request] = seen
    assert str(request.url) == URL
    assert request.headers["authorization"] == "Basic " + base64.b64encode(b"surf:s3cret").decode()
    assert json.loads(request.content)["receipts"][0]["id"] == "r1"


def test_send_refused_by_gateway_raises_rejected():
    # Arrange
    reporter = _reporter(
        lambda _: httpx.Response(400, json={"error_description": "receipt r1 names an unknown"})
    )

    # Act / Assert
    with pytest.raises(ReportRejected, match="400"):
        reporter.send([RECEIPT])


@pytest.mark.parametrize("status", [401, 503])
def test_send_auth_or_server_failure_raises_failed(status):
    # Arrange: a wrong secret is an operator error that a fix and a retry can cure
    reporter = _reporter(lambda _: httpx.Response(status))

    # Act / Assert
    with pytest.raises(ReportFailed, match=str(status)):
        reporter.send([RECEIPT])


def test_send_network_error_raises_failed():
    # Arrange
    def handler(request):
        raise httpx.ConnectError("refused", request=request)

    # Act / Assert
    with pytest.raises(ReportFailed, match="refused"):
        _reporter(handler).send([RECEIPT])
