"""What the channel needs from the outside: the origin, a snapshot store and the gateway."""

from collections.abc import Sequence
from pathlib import Path
from typing import Protocol

from dabgw.bulk.domain import Change, Manifest
from dabgw.spec.index import CollectionIndex
from dabgw.spec.receipts import UsageReceipt
from dabgw.spec.takedowns import TakedownFeed


class OriginError(Exception):
    """The origin did not answer as expected."""


class OriginReader(Protocol):
    """Reads a repository's metadata index and files. Raises OriginError."""

    def index(self, url: str) -> CollectionIndex: ...

    def file(self, url: str) -> bytes: ...


class SnapshotStore(Protocol):
    """Holds harvested files by SHA-256, plus each collection's manifest and feed."""

    def manifest(self, provider: str, collection: str) -> Manifest | None: ...

    def manifests(self) -> list[Manifest]: ...

    def save_manifest(self, manifest: Manifest) -> None: ...

    def changes(self, provider: str, collection: str) -> list[Change]: ...

    def append_changes(self, provider: str, collection: str, changes: list[Change]) -> None: ...

    def has_object(self, sha256: str) -> bool: ...

    def put_object(self, sha256: str, data: bytes) -> None: ...

    def object_path(self, sha256: str) -> Path: ...

    def prune(self) -> int: ...


class ReportFailed(Exception):
    """The gateway could not take a report now (network error, 5xx). Try again later."""


class ReportRejected(Exception):
    """The gateway refused a report (4xx). Sending it again will not help."""


class UsageReporter(Protocol):
    """Sends usage receipts to the gateway. Raises ReportFailed or ReportRejected."""

    def send(self, receipts: Sequence[UsageReceipt]) -> None: ...


class TakedownFeedError(Exception):
    """The gateway's takedown feed could not be read, or a confirmation not sent."""


class TakedownSource(Protocol):
    """The gateway's takedown feed. Raises TakedownFeedError."""

    def fetch(self, since: int) -> TakedownFeed: ...

    def confirm(self, takedown_id: str) -> None: ...
