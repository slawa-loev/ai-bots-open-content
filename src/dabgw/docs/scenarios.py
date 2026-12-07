"""Check the ``scenarios`` of each solution against the scenarios doc, and list them per scenario.

Run as ``python -m dabgw.docs.scenarios docs`` to check, or add ``--list`` to print the solutions
per scenario for review. The scenarios doc gives each scenario heading its name as id
(``### 1. Fortress by default {#fortress}``), and each row of its table "What each scenario
changes" links to that id and names the kinds of openness the scenario changes. A solution lists
the scenarios that need it, so its ``openness`` may only hold kinds those scenarios change.
"""

import re
import sys
from pathlib import Path

from dabgw.docs.solutions import CHOICES, load

SCENARIOS_FILE = "report/scenarios-from-research.md"
TABLE = "What each scenario changes"
HEADING_ID = re.compile(r"^#{2,6} .*\{#([\w-]+)\}\s*$", re.M)
ROW = re.compile(r"^\| \[[^\]]+\]\(#([\w-]+)\) \| ([^|]+)\|", re.M)
MOST = 8


def check(docs: Path) -> list[str]:
    """Return one message per scenario the doc lacks and per openness kind a scenario leaves alone.

    Raises ``FileNotFoundError`` when the scenarios doc is missing.
    """
    text = (docs / SCENARIOS_FILE).read_text()
    table = text.partition(f"\n## {TABLE}\n")[2].partition("\n## ")[0]
    rows = {m[1]: {k.strip().lower() for k in m[2].split(",")} for m in ROW.finditer(table)}
    ids = set(HEADING_ID.findall(text))
    names = CHOICES["scenarios"]
    errors = [f"{SCENARIOS_FILE}: no heading with id {{#{n}}}" for n in names if n not in ids]
    errors += [
        f"{SCENARIOS_FILE}: no row linking to #{n} under {TABLE!r}" for n in names if n not in rows
    ]
    return errors + [
        f"{s.path}: scenarios: {n!r} leaves {kind!r} alone in {SCENARIOS_FILE}"
        for s in load(docs)
        for n in s.scenarios
        for kind in s.openness
        if n in rows and kind not in rows[n]
    ]


def listing(docs: Path) -> list[str]:
    """Return per scenario a count line and the solution titles, then the solutions with none."""
    solutions = [s for s in load(docs) if s.kind == "solution"]
    lines = []
    for name in CHOICES["scenarios"]:
        titles = [s.title for s in solutions if name in s.scenarios]
        warning = f" (more than {MOST}: is each one needed?)" if len(titles) > MOST else ""
        lines += [f"{name}: {len(titles)}{warning}", *(f"  {t}" for t in titles)]
    none = [s.title for s in solutions if not s.scenarios]
    return [*lines, f"no scenario: {len(none)}", *(f"  {t}" for t in none)]


def main() -> None:
    """Check the docs directory in ``sys.argv[1]`` (exit 1 on errors), or list with ``--list``."""
    docs = Path(sys.argv[1])
    if "--list" in sys.argv:
        print("\n".join(listing(docs)))
        return
    errors = check(docs)
    print("\n".join(errors) or "ok")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
