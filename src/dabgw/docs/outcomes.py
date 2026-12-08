"""Check the ``outcomes`` of each solution against the outcomes doc, and list them per outcome.

Run as ``python -m dabgw.docs.outcomes docs`` to check, or add ``--list`` to print the solutions
per outcome for review. The outcomes doc gives each outcome heading its id
(``### Fortress {#fortress}``), and each row of its table "What each outcome
changes" links to that id and names the kinds of openness the outcome narrows or moves. A solution
lists the outcomes that need it, so each kind its ``openness`` restricts or shifts must be one those
outcomes change. A kind the solution adds is not checked, because the table does not record what
an outcome widens (Open at Own Cost says "None" though service capacity goes up).
"""

import re
import sys
from pathlib import Path

from dabgw.docs.solutions import CHOICES, load

OUTCOMES_FILE = "report/outcomes.md"
TABLE = "What each outcome changes"
HEADING_ID = re.compile(r"^#{2,6} .*\{#([\w-]+)\}\s*$", re.M)
ROW = re.compile(r"^\| \[[^\]]+\]\(#([\w-]+)\) \| ([^|]+)\|", re.M)
MOST = 8


def check(docs: Path) -> list[str]:
    """Return one message per outcome the doc lacks and per openness kind an outcome leaves alone.

    Raises ``FileNotFoundError`` when the outcomes doc is missing.
    """
    text = (docs / OUTCOMES_FILE).read_text()
    table = text.partition(f"\n## {TABLE}\n")[2].partition("\n## ")[0]
    rows = {m[1]: {k.strip().lower() for k in m[2].split(",")} for m in ROW.finditer(table)}
    ids = set(HEADING_ID.findall(text))
    names = CHOICES["outcomes"]
    errors = [f"{OUTCOMES_FILE}: no heading with id {{#{n}}}" for n in names if n not in ids]
    errors += [
        f"{OUTCOMES_FILE}: no row linking to #{n} under {TABLE!r}" for n in names if n not in rows
    ]
    return errors + [
        f"{s.path}: outcomes: {n!r} leaves {kind!r} alone in {OUTCOMES_FILE}"
        for s in load(docs)
        for n in s.outcomes
        for kind, direction in s.openness.items()
        if direction != "adds" and n in rows and kind not in rows[n]
    ]


def listing(docs: Path) -> list[str]:
    """Return per outcome a count line and the solution titles, then the solutions with none."""
    solutions = [s for s in load(docs) if s.kind == "solution"]
    lines = []
    for name in CHOICES["outcomes"]:
        titles = [s.title for s in solutions if name in s.outcomes]
        warning = f" (more than {MOST}: is each one needed?)" if len(titles) > MOST else ""
        lines += [f"{name}: {len(titles)}{warning}", *(f"  {t}" for t in titles)]
    none = [s.title for s in solutions if not s.outcomes]
    return [*lines, f"no outcome: {len(none)}", *(f"  {t}" for t in none)]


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
