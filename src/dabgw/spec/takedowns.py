"""The takedown feed: ``GET /takedowns`` at the gateway (failure demo F5).

A provider removes an item and asks every copy to go too. The gateway records
the request and lists it in this feed. A bulk channel polls the feed, removes
the item from its snapshot and confirms with
``POST /takedowns/{id}/confirmations``. The gateway records the confirmation
and lists it with the takedown, with the seconds it took.

So the delay between a takedown and its removal from the channel is the
channel's poll interval plus its work, and the ledger shows it.

Each takedown has a ``seq``: 1 for the first, counting all providers. A
channel asks for the takedowns after the last ``seq`` it applied
(``?since=N``).
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TakedownConfirmation(BaseModel):
    """A channel confirmed that it no longer serves the item, ``seconds`` after the takedown."""

    model_config = ConfigDict(frozen=True)

    channel: str
    at: datetime
    seconds: float


class Takedown(BaseModel):
    """One item a provider took down. ``path`` is the item's path on the origin."""

    model_config = ConfigDict(frozen=True)

    seq: int
    id: str
    provider: str
    collection: str
    path: str
    reason: str = ""
    at: datetime
    confirmations: list[TakedownConfirmation] = []


class TakedownFeed(BaseModel):
    """The body of ``GET /takedowns``: takedowns after ``since``, oldest first.

    ``last_seq`` is the newest takedown's ``seq``, or 0 if there is none.
    """

    model_config = ConfigDict(frozen=True)

    last_seq: int
    takedowns: list[Takedown]
