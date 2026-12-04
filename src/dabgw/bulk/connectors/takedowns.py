"""Read the gateway's takedown feed and confirm takedowns over HTTP."""

from urllib.parse import quote, quote_plus

import httpx
from pydantic import ValidationError

from dabgw.bulk.application.ports import TakedownFeedError
from dabgw.spec.takedowns import TakedownFeed


class HttpTakedownSource:
    """A ``TakedownSource``. ``url`` is the gateway's ``/takedowns``.

    Confirmations authenticate with the channel's ID and secret, as usage
    reports do.
    """

    def __init__(self, client: httpx.Client, url: str, *, channel_id: str, secret: str) -> None:
        self._client = client
        self._url = url
        self._auth = httpx.BasicAuth(quote_plus(channel_id), quote_plus(secret))

    def fetch(self, since: int) -> TakedownFeed:
        """GET the takedowns after ``since``. Raises TakedownFeedError."""
        try:
            response = self._client.get(self._url, params={"since": since})
            response.raise_for_status()
            return TakedownFeed.model_validate_json(response.content)
        except (httpx.HTTPError, ValidationError) as exc:
            raise TakedownFeedError(f"cannot read {self._url}: {exc}") from exc

    def confirm(self, takedown_id: str) -> None:
        """POST a confirmation. Raises TakedownFeedError."""
        url = f"{self._url}/{quote(takedown_id, safe='')}/confirmations"
        try:
            self._client.post(url, auth=self._auth).raise_for_status()
        except httpx.HTTPError as exc:
            raise TakedownFeedError(f"cannot confirm at {url}: {exc}") from exc
