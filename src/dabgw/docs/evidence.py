"""Read and check the documentation tag of each problem in ``research/problems.md``.

Run as ``python -m dabgw.docs.evidence docs``. Each problem section (all except Incentives, which
is a lens) has exactly one list item ``- **Where it is documented.** <value> <reason>``, where the value is
one of ``VALUES``. The reason ends in ``Last checked YYYY-MM-DD.``: the most recent date on
which a source behind the line was checked. The site shows the tag next to the problem name.
"""

import re
import sys
from datetime import date
from pathlib import Path

from dabgw.docs.solutions import PROBLEMS_FILE, _is_group, _key, _plain, _sections

VALUES = {
    "In the Netherlands.": "in-nl",
    "Outside the Netherlands only.": "outside-nl",
    "Not documented.": "none",
}
LABEL = "- **Where it is documented.**"
CHECKED = re.compile(r"\s*Last checked (\d{4}-\d{2}-\d{2})\.$")
Tag = tuple[str, str, str, date]


def _problem_sections(docs: Path) -> dict[str, list[str]]:
    """Return problem name -> lines of its section, leaving out the group headings."""
    return {name: lines for name, lines in _sections(docs).items() if not _is_group(name)}


def _tags(lines: list[str]) -> list[str]:
    return [line.removeprefix(LABEL).strip() for line in lines if line.startswith(LABEL)]


def check(docs: Path) -> list[str]:
    """Return one message per problem without exactly one tag that has a known value."""
    errors = []
    for name, lines in _problem_sections(docs).items():
        tags = _tags(lines)
        if not tags:
            errors.append(f"{PROBLEMS_FILE}: {name} has no documentation tag")
        elif len(tags) > 1:
            errors.append(f"{PROBLEMS_FILE}: {name} has {len(tags)} documentation tags")
        elif not any(tags[0].startswith(v) for v in VALUES):
            errors.append(f"{PROBLEMS_FILE}: {name} has an unknown documentation tag: {tags[0]}")
        elif not CHECKED.search(tags[0]):
            errors.append(
                f"{PROBLEMS_FILE}: {name} has no 'Last checked YYYY-MM-DD.' at the end of its tag"
            )
    return errors


def load(docs: Path) -> dict[str, Tag]:
    """Return anchor -> (key, value as written, reason, last checked) for each valid tag."""
    found: dict[str, Tag] = {}
    for name, lines in _problem_sections(docs).items():
        for text in _tags(lines)[:1]:
            checked = CHECKED.search(text)
            for value, key in VALUES.items():
                if checked and text.startswith(value):
                    reason = text[len(value) : checked.start()]
                    found[_key(name)] = (
                        key,
                        value,
                        _plain(re.sub(r"\s+", " ", reason)).replace("`", ""),
                        date.fromisoformat(checked[1]),
                    )
    return found


def main() -> None:
    """Print the errors under the directory in ``sys.argv[1]`` (or "ok"); exit 1 if any."""
    errors = check(Path(sys.argv[1]))
    print("\n".join(errors) or "ok")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
