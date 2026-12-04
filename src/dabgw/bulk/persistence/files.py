"""Snapshot store on the file system.

Layout under the root::

    objects/<sha256[:2]>/<sha256>          file content, stored once per checksum
    <provider>/<collection>/manifest.json  the collection's manifest
    <provider>/<collection>/changes.jsonl  the change feed, one change per line

Files are stored by checksum, never by a path from the origin, so an origin
cannot make the channel write outside its root. Provider and collection IDs
come from the gateway's directory.
"""

import os
from pathlib import Path

from dabgw.bulk.domain import Change, Manifest


class FileSnapshotStore:
    """A ``SnapshotStore`` under one root directory."""

    def __init__(self, root: Path) -> None:
        self._root = root

    def _collection_dir(self, provider: str, collection: str) -> Path:
        return self._root / provider / collection

    def manifest(self, provider: str, collection: str) -> Manifest | None:
        """Return the collection's manifest, or None before its first harvest."""
        path = self._collection_dir(provider, collection) / "manifest.json"
        if not path.exists():
            return None
        return Manifest.model_validate_json(path.read_bytes())

    def manifests(self) -> list[Manifest]:
        """Return every collection's manifest, in provider and collection order."""
        paths = sorted(self._root.glob("*/*/manifest.json"))
        return [Manifest.model_validate_json(path.read_bytes()) for path in paths]

    def save_manifest(self, manifest: Manifest) -> None:
        """Replace the manifest atomically, so readers never see half a file."""
        directory = self._collection_dir(manifest.provider, manifest.collection)
        directory.mkdir(parents=True, exist_ok=True)
        temporary = directory / "manifest.json.tmp"
        temporary.write_text(manifest.model_dump_json(indent=2))
        os.replace(temporary, directory / "manifest.json")

    def changes(self, provider: str, collection: str) -> list[Change]:
        """Return the whole change feed, oldest first."""
        path = self._collection_dir(provider, collection) / "changes.jsonl"
        if not path.exists():
            return []
        return [Change.model_validate_json(line) for line in path.read_text().splitlines()]

    def append_changes(self, provider: str, collection: str, changes: list[Change]) -> None:
        """Add changes to the end of the feed."""
        directory = self._collection_dir(provider, collection)
        directory.mkdir(parents=True, exist_ok=True)
        with (directory / "changes.jsonl").open("a") as feed:
            feed.writelines(change.model_dump_json() + "\n" for change in changes)

    def object_path(self, sha256: str) -> Path:
        """Where the content with this checksum is (or would be) stored."""
        return self._root / "objects" / sha256[:2] / sha256

    def has_object(self, sha256: str) -> bool:
        """Whether content with this checksum is stored."""
        return self.object_path(sha256).exists()

    def put_object(self, sha256: str, data: bytes) -> None:
        """Store content under its checksum. The caller has checked the checksum."""
        path = self.object_path(sha256)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def prune(self) -> int:
        """Delete objects no manifest refers to; return how many were deleted."""
        referenced = {item.sha256 for manifest in self.manifests() for item in manifest.items}
        removed = 0
        for path in self._root.glob("objects/*/*"):
            if path.name not in referenced:
                path.unlink()
                removed += 1
        return removed
