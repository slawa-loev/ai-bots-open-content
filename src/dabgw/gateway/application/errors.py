"""The gateway's refusals: one exception with an HTTP status, an error code and a description."""


class GatewayError(Exception):
    """A refused request. The API turns it into ``{"error", "error_description"}``.

    ``realm`` names the HTTP Basic realm sent with a 401. ``no_store`` asks for
    ``Cache-Control: no-store``, as OAuth token responses need.
    """

    realm: str | None = None
    no_store: bool = False

    def __init__(self, status: int, error: str, description: str) -> None:
        super().__init__(description)
        self.status = status
        self.error = error
        self.description = description
