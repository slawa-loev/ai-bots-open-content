"""Read the solution files of the docs and check their front matter.

Run as ``python -m dabgw.docs.solutions docs``. A file is read when it starts with a ``---``
YAML block. The block holds only judgements (``control``, ``effort``, ``step``, ``side_effects``,
``effect``, ``acts_on``, ``openness``, ``outcomes`` and ``kind: tool`` for tools such as Peil).
``acts_on`` and ``outcomes`` are lists that may be empty. ``openness`` maps each kind of
openness the solution changes to a direction (``restricts``, ``adds``, ``shifts``) and may be
empty. ``outcomes.py`` checks
the outcome names against the outcomes doc. Facts come from the body: the ``# `` title, the
"Family:" link, the "Last checked:" (or "Date updated:") date and the problem links under
"Problems it addresses" (anchors into ``research/problems.md``).

``step`` is the furthest Adoption row reached. The check is a consistency check, not a
derivation: ``step`` may not be below the furthest row whose State starts with "Yes", and not
beyond the furthest row whose State does not start with "No" (so "Not found" rows are never
reached). A row whose State starts with "Not applicable" is skipped: it is listed in
``not_applicable``, never blocks a later row, and ``step`` may not name it. Between the two
bounds the author judges.

``summary`` is required for a solution: one hand-written sentence that ends in a full stop.

A solution with ``control: needs-bots`` must list ``polite`` in ``acts_on``: it works only for
bots whose operators choose to follow it.
"""

import re
import sys
from dataclasses import dataclass, field
from datetime import date
from itertools import dropwhile, takewhile
from pathlib import Path

import yaml

CHOICES = {
    "control": ("host", "vendor", "needs-bots"),
    "effort": ("add-header", "change-config", "run-service", "sign-contract"),
    "step": ("specified", "built", "used-by-hosts", "followed-by-bots", "none"),
    "side_effects": ("low", "medium", "high"),
    "effect": ("untested", "stated", "shown", "no-effect"),
    "acts_on": ("polite", "naive", "disguised", "people"),
    "openness": ("rights", "availability", "service"),
    "outcomes": (
        "fortress",
        "vendor-rules",
        "legal-rules",
        "sector-front-door",
        "shared-defence",
        "selective-supply",
        "open-at-own-cost",
    ),
    "kind": ("solution", "tool"),
}
REQUIRED = {
    "solution": (
        "control",
        "effort",
        "step",
        "side_effects",
        "effect",
        "acts_on",
        "openness",
        "outcomes",
    ),
    "tool": ("control", "effort"),
}
LISTS = ("acts_on", "outcomes")
MAPS = ("openness",)
DIRECTIONS = ("restricts", "adds", "shifts")
TEXTS = ("summary",)
# Glossary group per field where it is not the field name capitalised.
GROUPS = {"step": "Adoption"}
ROWS = {
    "Specified": "specified",
    "Built": "built",
    "Used by hosts": "used-by-hosts",
    "Followed by bots": "followed-by-bots",
}
NOT_APPLICABLE = "Not applicable"
PROBLEM_LINK = re.compile(r"\]\([./]*problems\.md#([\w-]+)\)")
FAMILY = re.compile(r"^Family: \[([^\]]+)\]")
DATE = re.compile(r"(?:Last checked|Date updated): (\d{4}-\d{2}-\d{2})")
PROBLEMS_FILE = "research/problems.md"
REPORT_FILE = "report/report.md"
OUTCOMES_FILE = "report/outcomes.md"
DIRECTIONS_FILE = "report/directions.md"
GLOSSARY_FILE = "glossary.md"
ORGS = "Organisations, services and abbreviations"  # heading in GLOSSARY_FILE and glossary group
TERMS = "Terms"  # heading in GLOSSARY_FILE for terms the docs use without a home of their own


@dataclass
class Solution:
    """One file with front matter. Judgement fields are as written; the rest is parsed."""

    path: str
    title: str
    family: str
    last_checked: date | None
    problems: list[str]
    kind: str = "solution"
    control: str = ""
    effort: str = ""
    step: str = ""
    side_effects: str = ""
    effect: str = ""
    acts_on: list[str] = field(default_factory=list)
    openness: dict[str, str] = field(default_factory=dict)
    outcomes: list[str] = field(default_factory=list)
    summary: str = ""
    not_applicable: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


# key -> (term, definition, doc path#anchor of the definition)
Terms = dict[str, tuple[str, str, str]]
Glossary = dict[str, Terms]
TERM = re.compile(r"^(?:\d+\.|-) \*\*(.+?)\.\*\* (.+)$")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z(])")
# A homepage link at the end of an item, such as " ([ukb.nl](https://ukb.nl/))": not shown in tooltips
HOMEPAGE = re.compile(r" \(\[[^\]]+\]\(https?://[^)]+\)\)(?=\.$)")
# A direction heading in directions.md and the first sentence of its "What." item, if any.
DIRECTION = re.compile(r"^### ([A-G])\. (.+)\n+(?:- \*\*What\.\*\* (.+))?", re.M)
NOISE = re.compile(r"\[\^[\w.-]+\]|\[([^\]]*)\]\([^)]*\)")
README_FILE = "research/README.md"


def _key(term: str) -> str:
    return re.sub(r"[^\w -]", "", term.lower()).replace(" ", "-")


def _plain(text: str) -> str:
    """Strip footnote references and turn Markdown links into their text."""
    return NOISE.sub(lambda m: m.group(1) or "", text).replace("  ", " ").strip()


def _sentences(text: str, n: int) -> str:
    """Return the first ``n`` sentences of ``text``."""
    return " ".join(SENTENCE_END.split(text)[:n])


def _read_doc(docs: Path, path: str) -> str:
    return (docs / path).read_text() if (docs / path).exists() else ""


def _is_group(heading: str) -> bool:
    """A group heading in problems.md: "Problems of <who>" or "<Who> problems"."""
    return heading.startswith("Problems of ") or heading.endswith(" problems")


def _sections(docs: Path) -> dict[str, list[str]]:
    """Return heading -> lines for each ``## `` heading of problems.md, in file order.

    Starts at the first group heading and stops at "Further reading".
    """
    sections: dict[str, list[str]] = {}
    lines: list[str] = []
    for line in (docs / PROBLEMS_FILE).read_text().splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()
            if heading == "Further reading":
                break
            inside = sections or _is_group(heading)
            lines = sections.setdefault(heading, []) if inside else []
        else:
            lines.append(line)
    return sections


def _definitions(docs: Path) -> list[tuple[str, str]]:
    """Return (heading, first prose paragraph) for each section of problems.md."""
    return [
        (name, _plain(" ".join(takewhile(str.strip, dropwhile(_blank, body)))))
        for name, body in _sections(docs).items()
    ]


def _problems(docs: Path) -> Terms:
    """Return anchor -> (name, definition): the first prose paragraph under each problem heading."""
    return {
        _key(name): (name, text, f"{PROBLEMS_FILE}#{_key(name)}")
        for name, text in _definitions(docs)
        if not _is_group(name)
    }


def _groups(docs: Path) -> Terms:
    """Return key -> (heading, definition) for the group headings that have a definition."""
    return {
        _key(name): (name, text, f"{PROBLEMS_FILE}#{_key(name)}")
        for name, text in _definitions(docs)
        if _is_group(name) and text
    }


def problem_groups(docs: Path) -> list[dict[str, object]]:
    """Return the problem groups of problems.md in file order: label, glossary key, problems.

    The label is the heading without "Problems of" or "problems": "Reusers", "Shared".
    """
    groups: list[dict[str, object]] = []
    problems: list[str] = []
    for name in _sections(docs):
        if _is_group(name):
            label = name.removeprefix("Problems of ").removesuffix(" problems").capitalize()
            problems = []
            groups.append({"name": label, "key": _key(name), "problems": problems})
        else:
            problems.append(_key(name))
    return groups


def _blank(line: str) -> bool:
    return not line.strip()


def terms(text: str, heading: str, default: str, path: str = README_FILE) -> Glossary:
    """Return group -> {key: (term, text, link)} for the ``**Term.** text`` items under ``## heading``.

    A ``### `` heading starts a new group; items before one go to ``default``. The link is
    ``path`` and the anchor of the nearest heading above the item.
    """
    found: Glossary = {}
    group = default
    inside = False
    anchor = ""
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip() == heading
            anchor = _key(line[3:].strip())
        elif inside and line.startswith("### "):
            group = line[4:].strip()
            anchor = _key(group)
        elif inside and (m := TERM.match(line)):
            found.setdefault(group, {})[_key(m[1])] = (m[1], _plain(m[2]), f"{path}#{anchor}")
    return found


def _items(text: str, heading: str, path: str, sentences: int = 0) -> Terms:
    """Return key -> (term, text, link) for the ``**Term.** text`` items under ``heading``.

    The heading may be of any level, and the items end at the next heading. With
    ``sentences``, the text is cut to that many sentences.
    """
    found: Terms = {}
    inside = False
    for line in text.splitlines():
        if line.startswith("#"):
            inside = line.lstrip("#").strip() == heading
        elif inside and (m := TERM.match(line)):
            definition = _plain(HOMEPAGE.sub("", m[2]))
            definition = _sentences(definition, sentences) if sentences else definition
            found[_key(m[1])] = (m[1], definition, f"{path}#{_key(heading)}")
    return found


def _directions(docs: Path) -> Terms:
    """Return letter -> ("direction X", name and first sentence of its "What." item, link)."""
    return {
        letter.lower(): (
            f"direction {letter}",
            f"{name}. {_sentences(_plain(what), 1)}" if what else f"{name}.",
            f"{DIRECTIONS_FILE}#{_key(f'{letter}. {name}')}",
        )
        for letter, name, what in DIRECTION.findall(_read_doc(docs, DIRECTIONS_FILE))
    }


def glossary(docs: Path) -> Glossary:
    """Return every definition the docs hold, by group.

    The groups are the problems, the steps, the field values, the scenarios, the directions,
    the organisations and the other terms of the glossary page. Each term links to where the docs define it; an outcome links to
    its heading in the outcomes doc.
    """
    readme = _read_doc(docs, README_FILE)
    found: Glossary = {"Problems": _problems(docs), "Problem groups": _groups(docs)}
    for part in (
        terms(readme, "The adoption ladder", "Adoption"),
        terms(readme, "Fields the site reads", "Fields"),
    ):
        for group, items in part.items():
            found.setdefault(group, {}).update(items)
    for key, (name, text, _) in found.get("Outcomes", {}).items():
        found["Outcomes"][key] = (name, text, f"{OUTCOMES_FILE}#{key}")
    found["Scenarios"] = _items(_read_doc(docs, REPORT_FILE), "The scenarios", REPORT_FILE, 2)
    found["Directions"] = _directions(docs)
    for heading in (ORGS, TERMS):
        found[heading] = _items(_read_doc(docs, GLOSSARY_FILE), heading, GLOSSARY_FILE)
    return found


def _split(text: str) -> tuple[dict[str, object], list[str], int] | None:
    """Return (front matter, body lines, number of lines before the body) or None."""
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        return None
    end = lines.index("---", 1)
    front = yaml.safe_load("\n".join(lines[1:end])) or {}
    return front, lines[end + 1 :], end + 1


def _row(line: str) -> dict[str, str]:
    """Return {step: state} for an Adoption table row, else nothing."""
    cells = [c.strip() for c in line.strip("|").split("|")]
    return {ROWS[cells[0]]: cells[1]} if line.startswith("|") and cells[0] in ROWS else {}


def _facts(
    s: Solution, body: list[str], offset: int
) -> tuple[dict[str, str], list[tuple[int, str]]]:
    """Fill the parsed facts of ``s`` from the body; return its Adoption rows and problem links."""
    section = ""
    rows: dict[str, str] = {}
    problem_lines: list[tuple[int, str]] = []
    for n, line in enumerate(body, offset + 1):
        if line.startswith("# ") and not s.title:
            s.title = line[2:].strip()
        elif line.startswith("## "):
            section = line[3:].strip()
        elif m := FAMILY.match(line):
            s.family = m.group(1)
        if m := DATE.search(line):
            s.last_checked = date.fromisoformat(m.group(1))
        if section == "Problems it addresses":
            problem_lines += [(n, a) for a in PROBLEM_LINK.findall(line)]
        if section == "Adoption":
            rows.update(_row(line))
    return rows, problem_lines


def _read(rel: str, text: str, gloss: Glossary) -> Solution | None:
    split = _split(text)
    if split is None:
        return None
    front, body, offset = split
    keys = {
        k: n for n, line in enumerate(text.splitlines()[:offset], 1) if (k := line.split(":")[0])
    }
    s = Solution(rel, "", "", None, [])
    for k, v in front.items():
        if k in LISTS:
            setattr(s, k, [str(a) for a in v] if isinstance(v, list) else [])
        elif k in MAPS:
            setattr(s, k, {str(a): str(b) for a, b in v.items()} if isinstance(v, dict) else {})
        elif k in CHOICES or k in TEXTS:
            setattr(s, k, str(v))
    rows, problem_lines = _facts(s, body, offset)
    s.problems = [a for _, a in problem_lines]
    s.not_applicable = [r for r, state in rows.items() if state.startswith(NOT_APPLICABLE)]
    s.errors = _errors(rel, s, front, keys, rows, problem_lines, gloss["Problems"])
    s.errors += _gloss_errors(rel, s, keys, gloss)
    return s


def _summary_errors(
    rel: str, kind: str, front: dict[str, object], keys: dict[str, int]
) -> list[str]:
    if "summary" not in front:
        return [f"{rel}:1: summary: missing"] if kind == "solution" else []
    if not _one_sentence(front["summary"]):
        return [f"{rel}:{keys['summary']}: summary: must be one sentence that ends in a full stop"]
    return []


def _errors(
    rel: str,
    s: Solution,
    front: dict[str, object],
    keys: dict[str, int],
    rows: dict[str, str],
    problem_lines: list[tuple[int, str]],
    names: Terms,
) -> list[str]:
    known = (*CHOICES, *TEXTS)
    errors = [f"{rel}:{keys.get(k, 1)}: {k}: unknown field" for k in front if k not in known]
    errors += _summary_errors(rel, s.kind, front, keys)
    if s.kind not in CHOICES["kind"]:
        return errors + [f"{rel}:{keys['kind']}: kind: {s.kind!r} is not one of solution, tool"]
    for name in REQUIRED[s.kind]:
        if name not in front:
            errors.append(f"{rel}:1: {name}: missing")
        elif name in LISTS:
            errors += _list_errors(rel, name, front[name], keys[name])
        elif name in MAPS:
            errors += _map_errors(rel, name, front[name], keys[name])
        elif (value := getattr(s, name)) not in CHOICES[name]:
            allowed = ", ".join(CHOICES[name])
            errors.append(f"{rel}:{keys[name]}: {name}: {value!r} is not one of {allowed}")
    if s.kind == "solution":
        errors += _step_errors(rel, s, keys, rows)
        if s.control == "needs-bots" and "acts_on" in keys and "polite" not in s.acts_on:
            msg = "acts_on: control is needs-bots, so it must include polite"
            errors.append(f"{rel}:{keys['acts_on']}: {msg}")
    errors += [
        f"{rel}:{n}: problem {a!r} is not in problems.md"
        for n, a in problem_lines
        if a not in names
    ]
    return errors


def _one_sentence(value: object) -> bool:
    return isinstance(value, str) and value.endswith(".") and ". " not in value


def _list_errors(rel: str, name: str, value: object, line: int) -> list[str]:
    if not isinstance(value, list):
        return [f"{rel}:{line}: {name}: {value!r} is not a list"]
    allowed = ", ".join(CHOICES[name])
    return [
        f"{rel}:{line}: {name}: {v!r} is not one of {allowed}"
        for v in value
        if v not in CHOICES[name]
    ]


def _map_errors(rel: str, name: str, value: object, line: int) -> list[str]:
    if not isinstance(value, dict):
        return [f"{rel}:{line}: {name}: {value!r} is not a mapping of kind to direction"]
    allowed = ", ".join(DIRECTIONS)
    return _list_errors(rel, name, list(value), line) + [
        f"{rel}:{line}: {name}: {k}: {d!r} is not one of {allowed}"
        for k, d in value.items()
        if d not in DIRECTIONS
    ]


def _gloss_errors(rel: str, s: Solution, keys: dict[str, int], gloss: Glossary) -> list[str]:
    errors = []
    for f in REQUIRED.get(s.kind, ()):
        known = gloss.get(GROUPS.get(f, f.replace("_", " ").capitalize()), {})
        values = list(getattr(s, f)) if f in LISTS + MAPS else [getattr(s, f)]
        errors += [
            f"{rel}:{keys[f]}: {f}: {v!r} has no glossary entry"
            for v in values
            if v in CHOICES[f] and v not in known
        ]
    directions = gloss.get("Direction", {})
    errors += [
        f"{rel}:{keys['openness']}: openness: {k}: {d!r} has no glossary entry"
        for k, d in s.openness.items()
        if d in DIRECTIONS and d not in directions
    ]
    return errors


def _step_errors(rel: str, s: Solution, keys: dict[str, int], rows: dict[str, str]) -> list[str]:
    if s.step not in CHOICES["step"] or "step" not in keys:
        return []
    if s.step in s.not_applicable:
        return [f"{rel}:{keys['step']}: step: {s.step} is not applicable in the Adoption table"]
    steps = list(ROWS.values())
    yes = [i for i, r in enumerate(steps) if rows.get(r, "").startswith("Yes")]
    open_ = [i for i, r in enumerate(steps) if not rows.get(r, "No").startswith("No")]
    low = yes[-1] if yes else -1
    high = open_[-1] if open_ else -1
    at = -1 if s.step == "none" else steps.index(s.step)
    if low <= at <= high:
        return []
    got = f"step: {s.step} but the Adoption table"
    if at < low:
        return [f"{rel}:{keys['step']}: {got} says Yes up to {steps[low]}"]
    return [f"{rel}:{keys['step']}: {got} stops at {steps[high] if high >= 0 else 'none'}"]


def _all(docs: Path) -> list[Solution]:
    gloss = glossary(docs)
    found = (
        _read(str(p.relative_to(docs)), p.read_text(), gloss) for p in sorted(docs.rglob("*.md"))
    )
    return [s for s in found if s]


def load(docs: Path) -> list[Solution]:
    """Return the files under ``docs`` that start with front matter."""
    return _all(docs)


def check(docs: Path) -> list[str]:
    """Return one message per problem in the front matter under ``docs``."""
    return [e for s in _all(docs) for e in s.errors]


def main() -> None:
    """Print the errors under the directory in ``sys.argv[1]`` (or "ok"); exit 1 if any."""
    errors = check(Path(sys.argv[1]))
    print("\n".join(errors) or "ok")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
