"""Data shapes for the toy origin repository's fixture generation.

The index shapes that the services share live in ``dabgw.spec.index``.
"""

from datetime import datetime

from pydantic import BaseModel


class CollectionSpec(BaseModel):
    """One fixture collection, as declared in ``fixtures/collections.yaml``."""

    id: str
    title: str
    licence: str | None
    """Licence URI for every item, or ``None`` for "free to read, no reuse licence"."""
    item_licences: dict[int, str | None] = {}
    """Licence for single items, by item number, where it differs from the collection's."""
    items: int
    item_size: int
    media_type: str
    extension: str


class FixtureSpec(BaseModel):
    """The whole fixture file: one provider with its collections."""

    provider: str
    pid_prefix: str
    modified: datetime
    collections: list[CollectionSpec]
