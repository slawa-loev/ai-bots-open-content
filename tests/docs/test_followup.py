from pathlib import Path

import pytest
from docs_tree import PRACTICES, tree

from dabgw.docs.followup import PRACTICES_FILE, data

REAL_DOCS = Path(__file__).parents[2] / "docs"


def link(path: str) -> str:
    return f"https://example.org/docs/{path}"


def test_data_practices_lists_needs_work_per_direction_and_owner(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    practices = data(tmp_path, link)["practices"]

    # Assert
    assert practices == [
        {
            "direction": "A",
            "name": "Measure first",
            "needs_work": {"team": [], "platform": [], "vendor": [], "sector": []},
        },
        {
            "direction": "B",
            "name": "A way in for research crawlers",
            "needs_work": {
                "team": ["Rate limits", "Allow-lists"],
                "platform": [],
                "vendor": [],
                "sector": ["Rate limits"],
            },
        },
    ]


@pytest.mark.parametrize("value", ["needs work", "lost", "team, SURF"])
def test_data_practices_unknown_cell_value_raises_value_error(tmp_path: Path, value: str) -> None:
    # Arrange
    tree(
        tmp_path,
        practices=PRACTICES.replace("| Allow-lists | team |", f"| Allow-lists | {value} |"),
    )

    # Act / Assert
    with pytest.raises(ValueError, match="Allow-lists"):
        data(tmp_path, link)


def test_data_practices_without_table_raises_value_error(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, practices=PRACTICES.replace("| Practice |", "Practice |"))

    # Act / Assert
    with pytest.raises(ValueError, match=PRACTICES_FILE):
        data(tmp_path, link)


def test_data_practices_column_without_direction_heading_raises_value_error(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path, practices=PRACTICES.replace("| Practice | B A way", "| Practice | Z A way"))

    # Act / Assert
    with pytest.raises(ValueError, match="Z"):
        data(tmp_path, link)


def test_data_practices_direction_without_column_raises_value_error(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, practices=PRACTICES.partition("\n| Practice | B ")[0] + "\n## Notes\n")

    # Act / Assert
    with pytest.raises(ValueError, match="no column for B"):
        data(tmp_path, link)


def test_data_practices_tables_with_different_practices_raises_value_error(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(
        tmp_path,
        practices=PRACTICES.replace("| Allow-lists | team |", "| Allow lists | team |"),
    )

    # Act / Assert
    with pytest.raises(ValueError, match="different practices"):
        data(tmp_path, link)


def test_data_assumptions_reads_each_assumption_with_its_state_and_kind(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    assumptions = data(tmp_path, link)["assumptions"]

    # Assert
    assert assumptions == [
        {
            "id": "P1",
            "assumption": "Disguised scrapers (group 3) cause the overload",
            "state": "Plausible, not measured",
            "kind": "open",
        },
        {
            "id": "P10",
            "assumption": "An incentive makes bots follow terms",
            "state": "One works: a vendor's CDN default",
            "kind": "supported",
        },
    ]


def test_data_grid_reads_the_outcomes_per_scenario_and_column(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    grid = data(tmp_path, link)["grid"]

    # Assert
    assert grid["columns"] == [
        {"load": "polite", "incentive": "yes"},
        {"load": "polite", "incentive": "no"},
        {"load": "disguised", "incentive": "yes"},
        {"load": "disguised", "incentive": "no"},
    ]
    assert grid["rows"][0] == {
        "scenario": "No Decision",
        "cells": [
            {
                "outcomes": ["vendor-rules", "legal-rules"],
                "text": "Vendor Rules, or Legal Rules once enforced.",
            },
            {"outcomes": ["fortress"], "text": "Fortress. Bots obey."},
            {"outcomes": ["fortress"], "text": "Fortress."},
            {"outcomes": ["fortress"], "text": "Fortress. On its own."},
        ],
    }
    assert grid["rows"][1]["cells"][3]["outcomes"] == ["open-at-own-cost", "fortress"]


def test_data_order_reads_each_step_with_its_directions_and_whether_it_waits(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    order = data(tmp_path, link)["order"]

    # Assert
    assert order == [
        {"text": "Direction A first. It is cheap.", "directions": ["A"], "conditional": False},
        {
            "text": "Directions B and E in parallel. Both are cheap.",
            "directions": ["B", "E"],
            "conditional": False,
        },
        {
            "text": "Direction D only if direction A shows small repositories cannot cope alone.",
            "directions": ["D"],
            "conditional": True,
        },
    ]


def test_data_ranking_reads_each_condition_with_the_directions_it_moves(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    ranking = data(tmp_path, link)["ranking"]

    # Assert
    assert ranking == [
        {
            "condition": "Disguised traffic dominates",
            "find_out": "Measure: Peil on the logs (direction A)",
            "rises": ["B", "C", "D"],
            "falls": ["G"],
            "rises_text": "Directions B, C and D",
            "falls_text": "Direction G",
        },
        {
            "condition": "The CJEU rules in C-250/25",
            "find_out": "Watch: the judgment",
            "rises": ["E"],
            "falls": ["E"],
            "rises_text": "Direction E's work, with one answer",
            "falls_text": "The same work",
        },
    ]


def test_data_without_scenario_grid_raises_value_error(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)
    (tmp_path / "report/report.md").write_text("# Report\n")

    # Act / Assert
    with pytest.raises(ValueError, match="report/report.md"):
        data(tmp_path, link)


def test_data_links_to_the_sources_through_the_link_function(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    found = data(tmp_path, link)

    # Assert
    assert found["links"] == {
        "practices": "https://example.org/docs/report/practices.md#practices-under-each-direction",
        "assumptions": "https://example.org/docs/report/report.md#table-4-1",
        "gateway": "https://example.org/docs/gateway/direction.md#items",
        "measure": "https://example.org/docs/report/report.md#5-how-to-test-them",
        "grid": "https://example.org/docs/report/report.md#where-each-scenario-leads",
        "order": "https://example.org/docs/report/directions.md#a-possible-order",
        "ranking": "https://example.org/docs/report/directions.md#what-would-change-the-ranking",
    }


def test_data_real_docs_has_every_direction_scenario_step_and_condition() -> None:
    # Arrange
    docs = REAL_DOCS

    # Act
    found = data(docs, link)

    # Assert
    assert [p["direction"] for p in found["practices"]] == list("ABCDEFG")
    assert [r["scenario"] for r in found["grid"]["rows"]] == [
        "No Decision",
        "Stay Open",
        "Access on Conditions",
        "Machine Channel",
        "Federation Login",
    ]
    assert [s["directions"] for s in found["order"]] == [
        ["A"],
        ["B", "E"],
        ["C"],
        ["D"],
        ["F"],
        ["G"],
    ]
    assert len(found["ranking"]) == 6
    assert [a["id"] for a in found["assumptions"]] == [f"P{n}" for n in range(1, 11)]
