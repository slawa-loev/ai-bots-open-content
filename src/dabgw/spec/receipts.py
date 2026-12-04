"""Usage receipts: what a bulk channel tells the gateway it served.

A channel sends a ``UsageReport`` to the gateway's ``POST /reports``. Each
``UsageReceipt`` counts the files and bytes one token fetched from one
collection in a period, or, without a token, what one declared AI bot fetched
(PoC addition: RSL 1.0 has no such receipt). The gateway keeps the receipts; M4 puts them in the
ledger. RSL 1.0 has a place to announce such an endpoint
(``<reporting type="telemetry">``, section 3.12); the format is the gateway's.

A channel authenticates with HTTP Basic: its channel ID and a shared secret.
Both sides read the secret from ``DABGW_CHANNEL_SECRET_<ID>``, see
:func:`channel_secret_variable`.
"""

import re
from datetime import datetime
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, NonNegativeInt, model_validator

from dabgw.spec.agents import AI_BOTS

MAX_RECEIPTS_PER_REPORT = 1000


class UsageReceipt(BaseModel):
    """Files and bytes one token fetched from one collection in a period.

    ``id`` is unique per channel. A receipt sent twice counts once, so a channel
    can resend a report after a network error.

    A receipt without a token has no ``client_id`` and no ``token_jti``. Its
    ``declared_agent`` is the AI bot the User-Agent named
    (:func:`dabgw.spec.agents.declared_ai_bot`, one of ``AI_BOTS``), or None
    for anyone else. That
    is a claim, not an identity (demo F2), so such a receipt is never
    attributed to a checked-in bot.
    """

    model_config = ConfigDict(frozen=True, extra="ignore")

    id: str = Field(min_length=1)
    channel: str
    provider: str
    collection: str
    client_id: str | None = None
    token_jti: str | None = None
    declared_agent: str | None = None
    files_served: NonNegativeInt
    bytes_served: NonNegativeInt
    period_start: datetime
    period_end: datetime

    @model_validator(mode="after")
    def _period_in_order(self) -> Self:
        if self.period_end < self.period_start:
            raise ValueError("period_end is before period_start")
        return self

    @model_validator(mode="after")
    def _token_fields_go_together(self) -> Self:
        if (self.client_id is None) != (self.token_jti is None):
            raise ValueError("client_id and token_jti are both set or both missing")
        if self.token_jti is not None and self.declared_agent is not None:
            raise ValueError("a receipt with a token has no declared_agent")
        if self.declared_agent is not None and self.declared_agent not in AI_BOTS:
            raise ValueError("declared_agent is not a listed AI bot")
        return self


class UsageReport(BaseModel):
    """The body of ``POST /reports``."""

    model_config = ConfigDict(frozen=True, extra="ignore")

    receipts: list[UsageReceipt] = Field(max_length=MAX_RECEIPTS_PER_REPORT)


class UsageTotal(BaseModel):
    """Sum of the receipts for one bot, collection and channel (``GET /reports``)."""

    model_config = ConfigDict(frozen=True)

    provider: str
    collection: str
    channel: str
    client_id: str
    files_served: int
    bytes_served: int
    receipts: int


class UnverifiedUsageTotal(BaseModel):
    """Sum of the receipts without a token for one declared agent, collection and channel.

    ``declared_agent`` is what the User-Agent claimed (None: no AI bot named).
    It is unverified and never tied to a checked-in bot.
    """

    model_config = ConfigDict(frozen=True)

    provider: str
    collection: str
    channel: str
    declared_agent: str | None
    files_served: int
    bytes_served: int
    receipts: int


def channel_secret_variable(channel_id: str) -> str:
    """Name of the environment variable that holds a channel's report secret.

    Examples
    --------
    >>> channel_secret_variable("surf")
    'DABGW_CHANNEL_SECRET_SURF'
    """
    return "DABGW_CHANNEL_SECRET_" + re.sub(r"[^A-Z0-9]", "_", channel_id.upper())
