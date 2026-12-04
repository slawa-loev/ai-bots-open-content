"""Polite GETs: wait for ``Retry-After`` on a 429 and try again (RFC 9110, 6585).

Bots and the bulk channel's harvester use this, so neither hammers an origin
that has asked it to slow down.
"""

import time
from collections.abc import Callable, Mapping

import httpx

MAX_RETRIES = 3
DEFAULT_RETRY_SECONDS = 1.0
MAX_RETRY_SECONDS = 10.0


def retry_after(header: str | None) -> float:
    """Seconds to wait for a ``Retry-After`` header, capped at ``MAX_RETRY_SECONDS``.

    Only the delay-seconds form is read; a missing header or an HTTP date gives
    the default.

    Examples
    --------
    >>> retry_after("3"), retry_after(None), retry_after("600")
    (3.0, 1.0, 10.0)
    """
    if header is None or not header.strip().isdigit():
        return DEFAULT_RETRY_SECONDS
    return min(float(header), MAX_RETRY_SECONDS)


def get_with_retry(
    client: httpx.Client,
    url: str,
    *,
    headers: Callable[[], Mapping[str, str]] = dict,
    sleep: Callable[[float], None] = time.sleep,
) -> tuple[httpx.Response, int]:
    """GET ``url``, waiting out up to ``MAX_RETRIES`` 429s. Returns (response, retries).

    ``headers`` is called before every attempt, so single-use headers such as a
    DPoP proof are fresh each time.
    """
    retries = 0
    while True:
        response = client.get(url, headers=dict(headers()))
        if response.status_code != httpx.codes.TOO_MANY_REQUESTS or retries == MAX_RETRIES:
            return response, retries
        sleep(retry_after(response.headers.get("Retry-After")))
        retries += 1
