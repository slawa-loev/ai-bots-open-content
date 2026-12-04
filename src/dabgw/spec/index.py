"""The origin's metadata index: the wire format that origin, bulk channel and bots share.

``CollectionIndex`` is what a repository API would tell the gateway about each
item. The fixture builder writes it for fixture collections; the committed
DataverseNL snapshot (M3b) uses the same shape, so the gateway and the bulk
channel do not care where items came from.
"""

from datetime import datetime

from pydantic import BaseModel

# Licences that allow copying and redistribution, so a bulk channel may mirror.
# The terms registry checks mirrorable collections against it and the bulk
# channel harvests only items under these licences.
MIRRORABLE_LICENCES = frozenset(
    {
        "https://creativecommons.org/publicdomain/zero/1.0/",
        "https://creativecommons.org/licenses/by/4.0/",
        "https://creativecommons.org/licenses/by-sa/4.0/",
    }
)


class Upstream(BaseModel):
    """Where a snapshot item came from, as the source repository describes it.

    A bot or channel can check the bytes against the repository's own checksum,
    e.g. ``checksum_type`` ``SHA-1`` on DataverseNL.
    """

    dataset: str
    """DOI of the dataset, e.g. ``doi:10.34894/UKFQIN``."""
    url: str
    """Download URL at the source repository."""
    name: str
    """File name at the source repository."""
    checksum_type: str
    checksum: str


class IndexItem(BaseModel):
    """One item in a collection index. ``upstream`` is set for the DataverseNL snapshot."""

    pid: str
    path: str
    """Path on the origin, e.g. ``/files/open-data/open-data-0001.csv``."""
    media_type: str
    size: int
    sha256: str
    licence: str | None
    modified: datetime
    upstream: Upstream | None = None


class CollectionIndex(BaseModel):
    """The origin's metadata index for one collection."""

    provider: str
    collection: str
    title: str
    items: list[IndexItem]
