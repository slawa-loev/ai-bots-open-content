"""Read an origin over HTTP: its metadata index and its files.

The harvester names itself in ``User-Agent``, fetches one file at a time and
waits out 429s (``dabgw.spec.retry``). Files larger than ``max_bytes`` are refused.
"""

import time
from collections.abc import Callable

import httpx
from pydantic import ValidationError

from dabgw.bulk.application.ports import OriginError
from dabgw.spec.index import CollectionIndex
from dabgw.spec.retry import get_with_retry

HARVESTER_USER_AGENT = "SURFBulkHarvester/0.1 (+http://bulk:8000/)"
MAX_FILE_BYTES = 512 * 1024 * 1024


class HttpOrigin:
    """An ``OriginReader`` over one HTTP client."""

    def __init__(
        self,
        client: httpx.Client,
        *,
        max_bytes: int = MAX_FILE_BYTES,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._client = client
        self._max_bytes = max_bytes
        self._sleep = sleep

    def _get(self, url: str) -> bytes:
        headers = {"User-Agent": HARVESTER_USER_AGENT}
        try:
            response, _ = get_with_retry(
                self._client, url, headers=lambda: headers, sleep=self._sleep
            )
        except httpx.HTTPError as exc:
            raise OriginError(f"{url}: {exc}") from exc
        if response.status_code != httpx.codes.OK:
            raise OriginError(f"{url} answered {response.status_code}")
        if len(response.content) > self._max_bytes:
            raise OriginError(f"{url} is larger than {self._max_bytes} bytes")
        return response.content

    def index(self, url: str) -> CollectionIndex:
        """Fetch and parse a collection's metadata index."""
        try:
            return CollectionIndex.model_validate_json(self._get(url))
        except ValidationError as exc:
            raise OriginError(f"{url} is not a collection index") from exc

    def file(self, url: str) -> bytes:
        """Fetch one file's bytes."""
        return self._get(url)
