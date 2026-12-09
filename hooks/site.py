"""MkDocs hooks for the docs site (see `just docs-build`).

- Put a link to overview.html, labelled "Problems and Solutions overview" (written after the build), after the Report section.
- Order the part sections as docs/README.md does: report, research, peil, gateway, then the rest.
- Label the report section and give its pages short sidebar labels, in reading order.
- Point relative folder links (`solutions/`, as GitHub renders them) at the folder's
  README.md, so MkDocs turns them into that folder's index.html.
- Link the first mention of each named term on a page to its definition (see
  `dabgw.docs.site.link_first`); the abbr extension gives every mention its tooltip.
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
from dabgw.docs.site import link_first, term_links

FOLDER_LINK = re.compile(r"\]\((?![a-z]+:|#|/)([^)\s]*/)(#[^)\s]*)?\)")


# Name -> doc path#anchor of its definition, read from the docs once per build
LINKS: dict[str, str] = {}
PART_ORDER = ["Report", "Research", "Peil", "Gateway"]
REPORT_LABEL = "Report: AI, Bots and Open Access"
# Sidebar labels of the report docs, in reading order; each page keeps its H1 as heading
REPORT_PAGES = {
    "report/summary.md": "Executive summary",
    "report/report.md": "Main report",
    "report/directions.md": "Directions",
    "report/practices.md": "Practices",
    "report/outcomes.md": "Outcomes",
}


def on_nav(nav, config, files):  # type: ignore[no-untyped-def]
    # Pages and links first, then the four parts, then the other sections (archive, guides)
    nav.items.sort(
        key=lambda item: (
            item.is_section,
            PART_ORDER.index(item.title) if item.title in PART_ORDER else len(PART_ORDER),
        )
    )
    report = next((i for i, item in enumerate(nav.items) if item.title == "Report"), -1)
    nav.items.insert(report + 1, Link("Problems and Solutions overview", "overview.html"))
    for section in (item for item in nav.items if item.is_section and item.title == "Report"):
        section.title = REPORT_LABEL
        section.children.sort(key=lambda child: list(REPORT_PAGES).index(child.file.src_uri))
        for child in section.children:
            child.title = REPORT_PAGES[child.file.src_uri]
    return nav


def on_page_markdown(markdown, page, config, files):  # type: ignore[no-untyped-def]
    return FOLDER_LINK.sub(lambda m: f"]({m[1]}README.md{m[2] or ''})", markdown)


def on_config(config):  # type: ignore[no-untyped-def]
    LINKS.clear()
    LINKS.update(term_links(Path(config.docs_dir)))


def on_page_content(html, page, config, files):  # type: ignore[no-untyped-def]
    return link_first(html, page.file.src_uri, LINKS)


def on_post_build(config):  # type: ignore[no-untyped-def]
    root = Path(config.config_file_path).parent
    build(root / "src/dabgw/peil", Path(config.site_dir) / "peil/peil-kit.zip")
    viewer = resources.files("dabgw.bots").joinpath("viewer.html").read_text()
    Path(config.site_dir, "gateway", "replay", "viewer.html").write_text(page(viewer))
