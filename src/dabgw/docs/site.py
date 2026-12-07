"""Build one self-contained HTML page from the solution files of the docs.

Run as ``python -m dabgw.docs.site docs var/site``. The page is a view: every fact comes from
the docs (see ``solutions.py``), and the page labels the judgement fields as such. The data is
embedded as JSON in ``site.html``, which holds the styles and the script.
"""

import argparse
import json
import re
from dataclasses import asdict
from datetime import date
from pathlib import Path

from dabgw.docs import followup
from dabgw.docs.evidence import load as evidence
from dabgw.docs.scenarios import SCENARIOS_FILE
from dabgw.docs.solutions import PROBLEMS_FILE, glossary, load, problem_groups

TEMPLATE = Path(__file__).with_name("site.html")
STALE_DAYS = 183
CATEGORY = re.compile(r"^Category: \[([^\]]+)\]", re.M)
CATEGORY_ROW = re.compile(r"^\| \[([^\]]+)\]\(", re.M)
SOLUTIONS_README = "research/solutions/README.md"
REPLAY = "gateway/replay.html"


def _page(path: str) -> str:
    """Return the MkDocs page of a doc: README.md is its folder's index.html."""
    page = Path(path)
    return str(
        page.with_name("index.html") if page.name == "README.md" else page.with_suffix(".html")
    )


def _link(base: str | None, path: str) -> str:
    """Return the link to a doc: under ``base`` + docs/ if given, else its MkDocs page."""
    return f"{base.rstrip('/')}/docs/{path}" if base else _page(path)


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
        "glossary": glossary(docs),
        "evidence": {
            k: [key, value, reason, checked.isoformat(), (today - checked).days > STALE_DAYS]
            for k, (key, value, reason, checked) in evidence(docs).items()
        },
        "problems": _link(base, PROBLEMS_FILE),
        "scenarios": _link(base, SCENARIOS_FILE),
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


def abbreviations(docs: Path, target: Path) -> Path:
    """Write the glossary as ``*[Term]: definition`` lines, for the MkDocs abbr extension."""
    lines = [
        f"*[{name}]: {text}" for group in glossary(docs).values() for name, text in group.values()
    ]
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
