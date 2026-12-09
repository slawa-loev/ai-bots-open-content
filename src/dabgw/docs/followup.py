"""Collect what the Follow-up projects view needs to find out and to act, from the docs.

``dabgw.docs.site`` embeds the result in the overview, next to the solutions. The view takes the
evidence per outcome from the solutions themselves; this module adds these sources, and raises
``ValueError`` when a table it reads is missing:

- the report's grid of the outcome each scenario leads to, per answer to the two questions;
- the conditions that would change the ranking of the directions, and which directions they move;
- the possible order of the directions;
- per direction and owner, the practices that need work in the practices table;
- the rows of the claims list that the view names (``FIND_OUT_CLAIMS``).

``link`` turns a doc path into the href the page uses for it.
"""

import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from dabgw.docs.solutions import _key, _plain

DIRECTIONS_FILE = "report/directions.md"
PRACTICES_FILE = "report/practices.md"
CLAIMS_FILE = "research/claims.md"
GATEWAY_FILE = "gateway/direction.md"
REPORT_FILE = "report/report.md"
PRACTICES_SECTION = "\n## Practices under each direction\n"
ORDER_SECTION = "\n## A possible order\n"
DIRECTION = re.compile(r"^### ([A-Z])\. (.+)$", re.M)
# The first "Direction X" or "Directions X and Y" of a step: the directions it starts.
STARTS = re.compile(r"[Dd]irections? ([A-G])(?: and ([A-G]))?")
LETTER = re.compile(r"\b([A-G])\b")
BOLD = re.compile(r"\*\*([^*]+?)\.?\*\*")
# Claims the view shows under Find out; the rest stay in the claims list.
FIND_OUT_CLAIMS = ("U62",)
OWNERS = ("team", "platform", "vendor", "sector")
NO_WORK = ("stays", "n/a")


def _text(cell: str) -> str:
    return _plain(cell).replace("`", "").replace("**", "")


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _tables(text: str, header: str, path: str) -> list[tuple[list[str], list[list[str]]]]:
    """Return the header cells and body rows of each table whose header starts ``header``."""
    lines = text.splitlines()
    starts = [n for n, line in enumerate(lines) if line.startswith(header)]
    if not starts:
        raise ValueError(f"{path}: no table starting {header!r}")
    found = []
    for start in starts:
        rows = []
        for line in lines[start + 2 :]:
            if not line.startswith("|"):
                break
            rows.append(_cells(line))
        found.append((_cells(lines[start]), rows))
    return found


def _table(text: str, header: str, path: str) -> tuple[list[str], list[list[str]]]:
    return _tables(text, header, path)[0]


def _owners(value: str, practice: str) -> list[str]:
    """Return who does the work a cell names: none for ``NO_WORK``, else one or more ``OWNERS``."""
    if value in NO_WORK:
        return []
    owners = [o.strip() for o in value.split(",")]
    if not set(owners) <= set(OWNERS):
        raise ValueError(f"{PRACTICES_FILE}: {practice}: unknown value {value!r}")
    return owners


def _practices(docs: Path, link: Callable[[str], str]) -> list[dict[str, object]]:
    """Return per direction and owner the practices that need work.

    The section can hold several tables, each with some of the directions as columns; they are
    joined on the practice name and must list the same practices.
    """
    names = dict(DIRECTION.findall((docs / DIRECTIONS_FILE).read_text()))
    text = (docs / PRACTICES_FILE).read_text()
    section = text.partition(PRACTICES_SECTION)[2].partition("\n## ")[0]
    tables = _tables(section, "| Practice |", PRACTICES_FILE)
    practices = [r[0] for r in tables[0][1]]
    columns: dict[str, dict[str, str]] = {}
    for header, rows in tables:
        if sorted(r[0] for r in rows) != sorted(practices):
            raise ValueError(f"{PRACTICES_FILE}: the tables list different practices")
        for column, letter in enumerate(header[1:], 1):
            columns[letter] = {r[0]: r[column] for r in rows}
    found = []
    for letter, values in columns.items():
        if letter not in names:
            raise ValueError(f"{DIRECTIONS_FILE}: no heading '### {letter}. ...'")
        heading = f"{letter}. {names[letter]}"
        owners = {p: _owners(values[p], p) for p in practices}
        found.append(
            {
                "direction": letter,
                "name": names[letter],
                "href": link(DIRECTIONS_FILE) + f"#{_key(heading)}",
                "needs_work": {o: [p for p in practices if o in owners[p]] for o in OWNERS},
            }
        )
    missing = sorted(names.keys() - columns.keys())
    if missing:
        raise ValueError(f"{PRACTICES_FILE}: no column for {', '.join(missing)}")
    return found


def _claims(docs: Path) -> list[dict[str, str]]:
    _, rows = _table((docs / CLAIMS_FILE).read_text(), "| # | Claim |", CLAIMS_FILE)
    return [
        {"id": r[0], "claim": _text(r[1]), "status": r[2], "check": _text(r[4])}
        for r in rows
        if r[0] in FIND_OUT_CLAIMS
    ]


def _grid(docs: Path) -> dict[str, list[dict[str, Any]]]:
    """Return the scenario grid: a column per answer to the two questions, a row per scenario.

    Each cell keeps its text and the outcome keys of its bold names (``vendor-rules``).
    """
    header, rows = _table((docs / REPORT_FILE).read_text(), "| Scenario |", REPORT_FILE)
    columns = []
    for name in header[1:]:
        load, incentive = (part.strip().lower() for part in name.split(","))
        columns.append({"load": load, "incentive": "no" if incentive.startswith("no") else "yes"})
    return {
        "columns": columns,
        "rows": [
            {
                "scenario": _text(r[0]),
                "cells": [
                    {"outcomes": [_key(n) for n in BOLD.findall(c)], "text": _text(c)}
                    for c in r[1:]
                ],
            }
            for r in rows
        ],
    }


def _order(docs: Path) -> list[dict[str, Any]]:
    """Return each step of the possible order with the directions it starts."""
    text = (docs / DIRECTIONS_FILE).read_text()
    section = text.partition(ORDER_SECTION)[2].partition("\n## ")[0]
    steps = re.findall(r"^\d+\. (.+)$", section, re.M)
    if not steps:
        raise ValueError(f"{DIRECTIONS_FILE}: no numbered list under {ORDER_SECTION.strip()!r}")
    found = []
    for step in steps:
        match = STARTS.search(step)
        if not match:
            raise ValueError(f"{DIRECTIONS_FILE}: step names no direction: {step!r}")
        found.append({"text": _text(step), "directions": [d for d in match.groups() if d]})
    return found


def _ranking(docs: Path) -> list[dict[str, Any]]:
    """Return each condition that would change the ranking, with the directions it moves."""
    _, rows = _table((docs / DIRECTIONS_FILE).read_text(), "| Condition |", DIRECTIONS_FILE)
    return [
        {
            "condition": _text(r[0]),
            "find_out": _text(r[1]),
            "rises": LETTER.findall(r[2]),
            "falls": LETTER.findall(r[3]),
            "rises_text": _text(r[2]),
            "falls_text": _text(r[3]),
        }
        for r in rows
    ]


def data(docs: Path, link: Callable[[str], str]) -> dict[str, Any]:
    """Return the grid, ranking, order, practices and claims, and links to their sources."""
    return {
        "grid": _grid(docs),
        "ranking": _ranking(docs),
        "order": _order(docs),
        "practices": _practices(docs, link),
        "claims": _claims(docs),
        "links": {
            "practices": link(PRACTICES_FILE) + "#practices-under-each-direction",
            "claims": link(CLAIMS_FILE),
            "gateway": link(GATEWAY_FILE) + "#items",
            "measure": link(REPORT_FILE) + "#5-how-to-test-them",
            "next_step": link(GATEWAY_FILE) + "#the-direction-in-one-sentence",
            "grid": link(REPORT_FILE) + "#where-each-scenario-leads",
            "order": link(DIRECTIONS_FILE) + "#a-possible-order",
            "ranking": link(DIRECTIONS_FILE) + "#what-would-change-the-ranking",
        },
    }
