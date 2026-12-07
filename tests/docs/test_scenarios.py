from pathlib import Path

import pytest
from docs_tree import BODY, FRONT, SCENARIOS, SOLUTION, tree, write

from dabgw.docs.scenarios import SCENARIOS_FILE, check, listing

REAL_DOCS = Path(__file__).parents[2] / "docs"


def test_check_docs_tree_returns_no_errors(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_openness_kind_the_scenario_leaves_alone_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("[shared-defence]", "[shared-defence, law]"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}: scenarios: 'law' leaves 'service' alone in {SCENARIOS_FILE}"]


def test_check_empty_openness_in_scenario_that_changes_none_returns_no_errors(
    tmp_path: Path,
) -> None:
    # Arrange
    front = FRONT.replace("[service]", "[]").replace("[shared-defence]", "[absorb]")
    tree(tmp_path, front=front)

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_scenario_heading_without_id_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)
    write(tmp_path, SCENARIOS_FILE, SCENARIOS.replace(" {#law}", ""))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SCENARIOS_FILE}: no heading with id {{#law}}"]


def test_check_scenario_without_table_row_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)
    write(
        tmp_path, SCENARIOS_FILE, SCENARIOS.replace("| [2b. Law-driven](#law) | Rights | |\n", "")
    )

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        f"{SCENARIOS_FILE}: no row linking to #law under 'What each scenario changes'"
    ]


def test_check_scenarios_doc_without_table_reports_every_scenario(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)
    text = SCENARIOS.replace("## What each scenario changes", "## Changes")
    write(tmp_path, SCENARIOS_FILE, text)

    # Act
    errors = check(tmp_path)

    # Assert
    assert len(errors) == 7
    assert errors[0] == (
        f"{SCENARIOS_FILE}: no row linking to #fortress under 'What each scenario changes'"
    )


def test_check_without_scenarios_doc_raises(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)
    (tmp_path / SCENARIOS_FILE).unlink()

    # Act, Assert
    with pytest.raises(FileNotFoundError):
        check(tmp_path)


def test_listing_docs_tree_lists_solutions_per_scenario_then_those_without(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path)
    no_scenario = FRONT.replace("[shared-defence]", "[]")
    write(tmp_path, "research/solutions/b.md", no_scenario + BODY.replace("Rate limits", "B"))

    # Act
    lines = listing(tmp_path)

    # Assert
    assert lines[0] == "fortress: 0"
    assert lines[4:6] == ["shared-defence: 1", "  Rate limits"]
    assert lines[-2:] == ["no scenario: 1", "  B"]


def test_listing_scenario_with_more_than_eight_solutions_warns(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)
    for n in range(8):
        write(tmp_path, f"research/solutions/s{n}.md", FRONT + BODY)

    # Act
    lines = listing(tmp_path)

    # Assert
    assert "shared-defence: 9 (more than 8: is each one needed?)" in lines


def test_check_real_docs_returns_no_errors() -> None:
    # Arrange
    root = REAL_DOCS

    # Act
    errors = check(root)

    # Assert
    assert errors == []
