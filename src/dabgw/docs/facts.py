"""Check that a style edit kept the facts of the docs it changed.

Run as ``python -m dabgw.docs.facts <base-ref>`` from the repository root. For each ``docs/**.md``
file that differs from ``<base-ref>`` (new and untracked files included), it compares footnote
definitions, footnote references, claim labels, numbers and link targets, each counted. It prints
``path: lost|added kind: value`` per difference and exits 1, or prints "ok". A style pass may move
these within a file and reword around them, but it does not add, drop or change any.
"""

import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

from dabgw.docs.style import CLAIM_LABELS

FACTS = {
    "footnote": re.compile(r"^\[\^([^\]]+)\]:", re.M),
    "footnote-ref": re.compile(r"\[\^([^\]]+)\](?!:)"),
    "claim-label": re.compile(rf"\*\*({'|'.join(CLAIM_LABELS)})\.\*\*"),
    "number": re.compile(r"(\d[\d,.]*\d%?|\d%?)"),
    "link": re.compile(r"\]\(([^)\s]+)|(?<!\()(https?://[^\s)>\]]+)"),
}


def _facts(text: str) -> Counter[str]:
    return Counter(
        f"{kind}: {m.group(m.lastindex or 0)}"
        for kind, p in FACTS.items()
        for m in p.finditer(text)
    )


def compare(old: str, new: str) -> list[str]:
    """Return ``lost|added kind: value`` for each fact counted differently in ``old`` and ``new``."""
    before, after = _facts(old), _facts(new)
    return [f"lost {f}" for f in (before - after).elements()] + [
        f"added {f}" for f in (after - before).elements()
    ]


def _git(*args: str) -> subprocess.CompletedProcess[str]:
    command = ["git", *args]
    return subprocess.run(command, capture_output=True, text=True, check=False)  # noqa: S603 - fixed command


def main() -> None:
    """Compare the docs changed since ``sys.argv[1]``; exit 1 if any fact changed."""
    base = sys.argv[1]
    changed = _git("diff", "--name-only", base, "--", "docs").stdout.split()
    changed += _git("ls-files", "--others", "--exclude-standard", "--", "docs").stdout.split()
    lines = []
    for path in sorted(p for p in set(changed) if p.endswith(".md")):
        old = _git("show", f"{base}:{path}")
        text = Path(path).read_text() if Path(path).exists() else ""
        lines += [f"{path}: {c}" for c in compare(old.stdout if old.returncode == 0 else "", text)]
    print("\n".join(lines) if lines else "ok")
    sys.exit(1 if lines else 0)


if __name__ == "__main__":
    main()
