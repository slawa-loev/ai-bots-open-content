"""The origin's licence per item, as an nginx map.

Run it after the content and metadata are in place::

    python -m dabgw.origin.licences /srv/origin

It reads every ``metadata/*.json`` index under the directory and writes
``licences.map`` next to it: one ``"<path>" "<licence URL>";`` line per item
that has a licence. The edge includes it in a ``map $uri $item_licence`` block
and answers every file with ``Link: <licence URL>; rel="license"``.

PoC addition: RSL 1.0 gives the licence of a whole collection (the RSL
document). A per-item ``Link rel="license"`` is not something RSL 1.0 defines.
The bulk channel serves the same link, so a bot sees the item's own licence at
the origin and on the channel. Items without a licence get no link.
"""

import sys
from collections.abc import Iterable
from pathlib import Path

from dabgw.spec.index import CollectionIndex
from dabgw.spec.nginx import nginx_quoted


def render_licence_map(indexes: Iterable[CollectionIndex]) -> str:
    """One nginx ``map`` line per item with a licence nginx can carry unchanged."""
    lines = []
    for index in indexes:
        for item in index.items:
            if item.licence is None:
                continue
            key, value = nginx_quoted(item.path), nginx_quoted(item.licence)
            if key is not None and value is not None:
                lines.append(f"{key} {value};\n")
    return "".join(lines)


def write_licence_map(origin_dir: Path) -> None:
    """Write ``licences.map`` in ``origin_dir`` from its ``metadata/*.json`` indexes."""
    indexes = [
        CollectionIndex.model_validate_json(path.read_text())
        for path in sorted((origin_dir / "metadata").glob("*.json"))
    ]
    (origin_dir / "licences.map").write_text(render_licence_map(indexes))


def main(argv: list[str]) -> None:  # pragma: no cover - thin CLI wrapper
    """Command-line entry point: ``licences <origin_dir>``."""
    write_licence_map(Path(argv[0]))


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
