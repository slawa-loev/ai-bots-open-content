"""Send usage receipts to the gateway's ``POST /reports`` over HTTP."""

from collections.abc import Sequence
from urllib.parse import quote_plus

import httpx

from dabgw.bulk.application.ports import ReportFailed, ReportRejected
from dabgw.spec.receipts import UsageReceipt, UsageReport


class HttpUsageReporter:
    """A ``UsageReporter`` that authenticates with the channel's ID and secret.

    400 and other client errors mean the gateway refused the receipts. 401
    counts as a failure to retry instead: the secret is wrong until an operator
    fixes it, and the receipts are still good.
    """

    def __init__(self, client: httpx.Client, url: str, *, channel_id: str, secret: str) -> None:
        self._client = client
        self._url = url
        self._auth = httpx.BasicAuth(quote_plus(channel_id), quote_plus(secret))

    def send(self, receipts: Sequence[UsageReceipt]) -> None:
        """POST the receipts. Raises ReportFailed or ReportRejected."""
        body = UsageReport(receipts=list(receipts)).model_dump_json()
        try:
            response = self._client.post(
                self._url,
                content=body,
                headers={"Content-Type": "application/json"},
                auth=self._auth,
            )
        except httpx.HTTPError as exc:
            raise ReportFailed(f"cannot reach {self._url}: {exc}") from exc
        if response.is_success:
            return
        detail = f"{self._url} answered {response.status_code}: {response.text[:200]}"
        if response.status_code == httpx.codes.UNAUTHORIZED or response.is_server_error:
            raise ReportFailed(detail)
        raise ReportRejected(detail)
