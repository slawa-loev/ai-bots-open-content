"""MkDocs hooks for the docs site (see `just docs-build`).

- Put a link to overview.html, labelled "Problems and Solutions" (written after the build), first in the nav.
- Order the part sections as docs/README.md does: report, research, peil, gateway, then the rest.
- Point relative folder links (`solutions/`, as GitHub renders them) at the folder's
  README.md, so MkDocs turns them into that folder's index.html.
- Zip the Peil modules into peil/peil-kit.zip, which the in-browser page peil/browser.html loads.
- Publish the gateway viewer with the replay stub as gateway/replay/viewer.html
  (see `dabgw.docs.replay`).
"""

import re
from importlib import resources
from pathlib import Path

from mkdocs.structure.nav import Link

from dabgw.docs.peil_kit import build
from dabgw.docs.replay import page

FOLDER_LINK = re.compile(r"\]\((?![a-z]+:|#|/)([^)\s]*/)(#[^)\s]*)?\)")


PART_ORDER = ["Report", "Research", "Peil", "Gateway"]


def on_nav(nav, config, files):  # type: ignore[no-untyped-def]
    nav.items.insert(0, Link("Problems and Solutions", "overview.html"))
    # Pages and links first, then the four parts, then the other sections (archive, guides)
    nav.items.sort(
        key=lambda item: (
            item.is_section,
            PART_ORDER.index(item.title) if item.title in PART_ORDER else len(PART_ORDER),
        )
    )
    return nav


def on_page_markdown(markdown, page, config, files):  # type: ignore[no-untyped-def]
    return FOLDER_LINK.sub(lambda m: f"]({m[1]}README.md{m[2] or ''})", markdown)


def on_post_build(config):  # type: ignore[no-untyped-def]
    root = Path(config.config_file_path).parent
    build(root / "src/dabgw/peil", Path(config.site_dir) / "peil/peil-kit.zip")
    viewer = resources.files("dabgw.bots").joinpath("viewer.html").read_text()
    Path(config.site_dir, "gateway", "replay", "viewer.html").write_text(page(viewer))
