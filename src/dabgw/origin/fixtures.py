"""Build the fixture files and metadata index that the toy origin serves.

Run it as::

    python -m dabgw.origin.fixtures fixtures/collections.yaml var/origin

This writes ``files/<collection>/<item>.<ext>`` and ``metadata/<collection>.json``
under the output directory. Content is generated from the item ID, so every run
gives the same bytes and the same checksums.
"""

import hashlib
import sys
from pathlib import Path

import yaml

from dabgw.origin.models import CollectionSpec, FixtureSpec
from dabgw.spec.index import CollectionIndex, IndexItem


def load_spec(path: Path) -> FixtureSpec:
    """Read a fixture spec from a YAML file."""
    return FixtureSpec.model_validate(yaml.safe_load(path.read_text()))


def item_content(item_id: str, size: int) -> bytes:
    """Return ``size`` bytes of deterministic CSV-like content for one item.

    Each line is ``<line number>,<sha256 of item ID and line number>``.

    Examples
    --------
    >>> item_content("a", 20)
    b'0,0ed32d3352f0cddd88'
    """
    lines: list[bytes] = []
    total = 0
    line_no = 0
    while total < size:
        digest = hashlib.sha256(f"{item_id}:{line_no}".encode()).hexdigest()
        line = f"{line_no},{digest}\n".encode()
        lines.append(line)
        total += len(line)
        line_no += 1
    return b"".join(lines)[:size]


def _build_collection(
    spec: FixtureSpec, collection: CollectionSpec, out_dir: Path
) -> CollectionIndex:
    files_dir = out_dir / "files" / collection.id
    files_dir.mkdir(parents=True, exist_ok=True)
    items: list[IndexItem] = []
    for n in range(1, collection.items + 1):
        item_id = f"{collection.id}-{n:04d}"
        content = item_content(item_id, collection.item_size)
        (files_dir / f"{item_id}.{collection.extension}").write_bytes(content)
        items.append(
            IndexItem(
                pid=f"{spec.pid_prefix}{item_id.upper()}",
                path=f"/files/{collection.id}/{item_id}.{collection.extension}",
                media_type=collection.media_type,
                size=len(content),
                sha256=hashlib.sha256(content).hexdigest(),
                licence=collection.item_licences.get(n, collection.licence),
                modified=spec.modified,
            )
        )
    return CollectionIndex(
        provider=spec.provider, collection=collection.id, title=collection.title, items=items
    )


def build_fixtures(spec: FixtureSpec, out_dir: Path) -> list[CollectionIndex]:
    """Write files and one metadata index per collection; return the indexes."""
    metadata_dir = out_dir / "metadata"
    metadata_dir.mkdir(parents=True, exist_ok=True)
    indexes = []
    for collection in spec.collections:
        index = _build_collection(spec, collection, out_dir)
        (metadata_dir / f"{collection.id}.json").write_text(index.model_dump_json(indent=2))
        indexes.append(index)
    return indexes


def main(argv: list[str]) -> None:  # pragma: no cover - thin CLI wrapper
    """Command-line entry point: ``fixtures <spec.yaml> <out_dir>``."""
    spec_path, out_dir = Path(argv[0]), Path(argv[1])
    indexes = build_fixtures(load_spec(spec_path), out_dir)
    for index in indexes:
        print(f"{index.collection}: {len(index.items)} items")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
