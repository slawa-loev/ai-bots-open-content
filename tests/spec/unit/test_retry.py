"""Unit tests for polite GETs that wait out 429s."""

import httpx
import pytest

from dabgw.spec.retry import MAX_RETRIES, get_with_retry, retry_after

URL = "http://origin:8080/files/open-data/open-data-0001.csv"


def _client(statuses, seen):
    """A client whose server answers with ``statuses`` in turn (a system boundary)."""
    answers = iter(statuses)

    def handler(request):
        seen.append(dict(request.headers))
        return httpx.Response(next(answers), headers={"Retry-After": "2"})

    return httpx.Client(transport=httpx.MockTransport(handler))


@pytest.mark.parametrize(
    ("header", "expected"),
    [(None, 1.0), ("2", 2.0), ("0", 0.0), ("600", 10.0), ("Wed, 21 Oct 2026 07:28:00 GMT", 1.0)],
)
def test_retry_after_reads_seconds_with_default_and_cap(header, expected):
    assert retry_after(header) == expected


def test_get_with_retry_waits_out_429_with_fresh_headers():
    # Arrange
    seen, waits, counter = [], [], iter(range(10))
    client = _client([429, 200], seen)

    # Act
    response, retries = get_with_retry(
        client, URL, headers=lambda: {"X-N": str(next(counter))}, sleep=waits.append
    )

    # Assert
    assert (response.status_code, retries) == (200, 1)
    assert waits == [2.0]
    assert [h["x-n"] for h in seen] == ["0", "1"]


def test_get_with_retry_returns_the_last_429_after_max_retries():
    # Arrange
    seen, waits = [], []
    client = _client([429] * (MAX_RETRIES + 1), seen)

    # Act
    response, retries = get_with_retry(client, URL, sleep=waits.append)

    # Assert
    assert (response.status_code, retries) == (429, MAX_RETRIES)
    assert len(seen) == MAX_RETRIES + 1
