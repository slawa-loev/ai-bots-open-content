"""Check footnote citations in the docs.

Run as ``python -m dabgw.docs.citations docs``. Rules: no "References" section is left;
each ``[^slug]:`` definition is unique, names a kind and is cited; each cited slug is defined
in the same file; external links in prose only appear under "Further reading" (links to this
project's own repository are code links and allowed, and so is a link whose text is its own host,
which names a site that was tested; code spans and fenced blocks are ignored;
``archive/`` and ``guides/`` are skipped); slug and URL map one to
one across all files.
"""

import re
import sys
from collections import defaultdict
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import urlsplit

SKIP = ("archive/", "guides/")
REPO_URL = "https://github.com/slawa-loev/ai-bots-open-content/"
LINK = re.compile(r"(?<!!)\[([^\]]*)\]\((https?://[^)\s]+)\)")
DEF = re.compile(r"^\[\^([\w.-]+)\]:\s*(.*)$")
REF = re.compile(r"\[\^([\w.-]+)\]")
KIND = re.compile(r"\b(Primary|Secondary|Study|Observation|Vendor)\b")

Index = defaultdict[str, set[str]]


def _outside_fences(text: str) -> Iterator[tuple[int, str]]:
    fence = False
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("```"):
            fence = not fence
        elif not fence:
            yield n, line


def _definition(
    rel: str, n: int, slug: str, text: str, defs: dict[str, int], slug_url: Index, url_slug: Index
) -> list[str]:
    errors = []
    if slug in defs:
        errors.append(f"{rel}:{n}: [^{slug}] defined twice")
    defs[slug] = n
    if not KIND.search(text):
        errors.append(f"{rel}:{n}: [^{slug}] names no kind")
    if m := LINK.search(text):
        slug_url[slug].add(m.group(2))
        url_slug[m.group(2)].add(slug)
    return errors


def _check_file(rel: str, text: str, slug_url: Index, url_slug: Index) -> list[str]:
    errors: list[str] = []
    defs: dict[str, int] = {}
    refs: set[str] = set()
    section = None
    for n, line in _outside_fences(text):
        if line.startswith("#"):
            section = line.lstrip("#").strip()
            if section == "References":
                errors.append(f"{rel}:{n}: References section left")
        if d := DEF.match(line):
            slug, definition = d.groups()
            errors += _definition(rel, n, slug, definition, defs, slug_url, url_slug)
            refs.update(REF.findall(definition))
            continue
        prose = re.sub(r"`[^`]*`", "", line)
        refs.update(REF.findall(prose))
        if section != "Further reading":
            errors += [
                f"{rel}:{n}: external link outside a footnote: {url}"
                for text, url in LINK.findall(prose)
                if not url.startswith(REPO_URL) and text != urlsplit(url).hostname
            ]
    errors += [f"{rel}: [^{s}] has no definition" for s in sorted(refs - defs.keys())]
    errors += [f"{rel}:{defs[s]}: [^{s}] is not cited" for s in sorted(defs.keys() - refs)]
    return errors


def check(root: Path) -> list[str]:
    """Return one message per citation problem in the Markdown files under ``root``."""
    errors: list[str] = []
    slug_url: Index = defaultdict(set)
    url_slug: Index = defaultdict(set)
    for path in sorted(root.rglob("*.md")):
        rel = str(path.relative_to(root))
        if not rel.startswith(SKIP):
            errors += _check_file(rel, path.read_text(), slug_url, url_slug)
    errors += [
        f"slug {s} names several URLs: {sorted(urls)}"
        for s, urls in slug_url.items()
        if len(urls) > 1
    ]
    errors += [
        f"URL {u} has several slugs: {sorted(slugs)}"
        for u, slugs in url_slug.items()
        if len(slugs) > 1
    ]
    return errors


def main() -> None:
    """Print the errors under the directory in ``sys.argv[1]`` (or "ok"); exit 1 if any."""
    errors = check(Path(sys.argv[1]))
    print("\n".join(errors) or "ok")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
