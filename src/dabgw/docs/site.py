"""Build one self-contained HTML page from the solution files of the docs.

Run as ``python -m dabgw.docs.site docs var/site``. The page is a view: every fact comes from
the docs (see ``solutions.py``), and the page labels the judgement fields as such. The data is
embedded as JSON in ``site.html``, which holds the styles and the script.
"""

import argparse
import json
import posixpath
import re
from dataclasses import asdict
from datetime import date
from pathlib import Path

from dabgw.docs import followup
from dabgw.docs.evidence import load as evidence
from dabgw.docs.solutions import (
    ORGS,
    OUTCOMES_FILE,
    PROBLEMS_FILE,
    TERMS,
    Glossary,
    glossary,
    load,
    problem_groups,
)

TEMPLATE = Path(__file__).with_name("site.html")
STALE_DAYS = 183
CATEGORY = re.compile(r"^Category: \[([^\]]+)\]", re.M)
CATEGORY_ROW = re.compile(r"^\| \[([^\]]+)\]\(", re.M)
SOLUTIONS_README = "research/solutions/README.md"
REPLAY = "gateway/replay.html"
# Glossary groups whose terms are names; the first mention per page links to the definition.
# The field values (Low, Service, None) are also ordinary words and get only the tooltip.
NAMES = ("Problems", "Problem groups", "Outcomes", "Scenarios", "Directions", ORGS, TERMS)
SOLUTIONS = "Solutions"
# A link or heading tag, or an abbreviation with its text (see link_first).
MARKUP = re.compile(r"<(/?)(a|h[1-6])\b[^>]*>|<abbr\b[^>]*>([^<]+)</abbr>")


def _page(path: str) -> str:
    """Return the MkDocs page of a doc: README.md is its folder's index.html."""
    page = Path(path)
    return str(
        page.with_name("index.html") if page.name == "README.md" else page.with_suffix(".html")
    )


def _link(base: str | None, path: str) -> str:
    """Return the link to a doc (and #anchor): under ``base`` + docs/ if given, else its MkDocs page."""
    path, _, anchor = path.partition("#")
    url = f"{base.rstrip('/')}/docs/{path}" if base else _page(path)
    return f"{url}#{anchor}" if anchor else url


def _category(docs: Path, path: str) -> str:
    """Return the category named by the README of the solution's folder (its family), or ""."""
    readme = (docs / path).with_name("README.md")
    found = CATEGORY.search(readme.read_text()) if readme.exists() else None
    return found.group(1) if found else ""


def _categories(docs: Path) -> list[str]:
    """Return the category names in the order of the table in the solutions README."""
    readme = docs / SOLUTIONS_README
    return CATEGORY_ROW.findall(readme.read_text()) if readme.exists() else []


def _data(docs: Path, base: str | None, today: date) -> dict[str, object]:
    solutions = []
    for s in load(docs):
        row = asdict(s)
        del row["errors"]
        row["last_checked"] = s.last_checked.isoformat() if s.last_checked else None
        row["stale"] = bool(s.last_checked and (today - s.last_checked).days > STALE_DAYS)
        row["category"] = _category(docs, s.path)
        row["href"] = _link(base, s.path)
        solutions.append(row)
    return {
        "built": today.isoformat(),
        "home": _link(base, "README.md"),
        # The replay runs only on the docs site (hooks/site.py publishes its viewer page).
        "replay": None if base else REPLAY,
        "glossary": {
            group: {k: (name, text, _link(base, href)) for k, (name, text, href) in items.items()}
            for group, items in glossary(docs).items()
        },
        "evidence": {
            k: [key, value, reason, checked.isoformat(), (today - checked).days > STALE_DAYS]
            for k, (key, value, reason, checked) in evidence(docs).items()
        },
        "problems": _link(base, PROBLEMS_FILE),
        "outcomes": _link(base, OUTCOMES_FILE),
        "problem_groups": problem_groups(docs),
        "categories": _categories(docs),
        "solutions": solutions,
        "follow_up": followup.data(docs, lambda path: _link(base, path)),
    }


def build(docs: Path, out: Path, today: date, base_url: str | None) -> Path:
    """Write ``index.html`` into ``out`` and return its path.

    Links are ``base_url`` + docs/<path>. Without a base URL they are the MkDocs pages
    (<path> with ``.html``), relative to a page at the site root.
    """
    payload = json.dumps(_data(docs, base_url, today), ensure_ascii=False).replace("</", "<\\/")
    out.mkdir(parents=True, exist_ok=True)
    target = out / "index.html"
    target.write_text(TEMPLATE.read_text().replace("/*DATA*/", payload))
    return target


def _entries(docs: Path, groups: tuple[str, ...] | None = None) -> list[tuple[str, str, str]]:
    """Return (name, definition, doc path#anchor) for the glossary and the potential solutions.

    A solution's name is its title and its definition its summary. A name that starts in lower
    case ("direction A") comes twice, the second time capitalised as at the start of a sentence.
    """
    found: Glossary = glossary(docs)
    found[SOLUTIONS] = {s.path: (s.title, s.summary, s.path) for s in load(docs) if s.summary}
    entries = [
        entry
        for group, items in found.items()
        if groups is None or group in groups
        for entry in items.values()
    ]
    return entries + [(n[0].upper() + n[1:], t, h) for n, t, h in entries if n[:1].islower()]


def term_links(docs: Path) -> dict[str, str]:
    """Return name -> doc path#anchor of its definition, for the names in ``NAMES`` and the solutions."""
    return {name: href for name, _, href in _entries(docs, (*NAMES, SOLUTIONS))}


def link_first(html: str, here: str, links: dict[str, str]) -> str:
    """Link the first mention of each term on the page of doc ``here`` to its definition.

    A mention is an ``<abbr>`` whose text is in ``links``. Mentions in headings are skipped, and a
    mention inside a link counts as linked. A definition on this page gets no link.
    """
    seen: set[str] = set()
    inside = {"a": 0, "h": 0}  # open links and open headings

    def visit(m: re.Match[str]) -> str:
        if m[2]:
            inside[m[2][0]] += -1 if m[1] else 1
            return m[0]
        href = links.get(m[3])
        if not href or href in seen or inside["h"]:
            return m[0]
        seen.add(href)
        path, _, anchor = href.partition("#")
        if inside["a"] or path == here:
            return m[0]
        url = posixpath.relpath(_page(path), posixpath.dirname(_page(here)) or ".")
        return f'<a href="{url}{"#" + anchor if anchor else ""}">{m[0]}</a>'

    return MARKUP.sub(visit, html)


def abbreviations(docs: Path, target: Path) -> Path:
    """Write the glossary and solutions as ``*[Term]: definition`` lines, for the abbr extension."""
    lines = [f"*[{name}]: {text}" for name, text, _ in _entries(docs)]
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines) + "\n")
    return target


def main() -> None:
    """Build the page from the docs directory into the output directory (see the arguments)."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docs", type=Path)
    parser.add_argument("out", type=Path)
    links = parser.add_mutually_exclusive_group(required=True)
    links.add_argument("--base-url", help="prefix of every link to a doc")
    links.add_argument(
        "--site-links", action="store_true", help="link to the MkDocs pages (x.html)"
    )
    parser.add_argument(
        "--abbreviations", type=Path, help="also write the glossary as MkDocs abbreviations"
    )
    args = parser.parse_args()
    print(build(args.docs, args.out, date.today(), args.base_url))
    if args.abbreviations:
        print(abbreviations(args.docs, args.abbreviations))


if __name__ == "__main__":
    main()
