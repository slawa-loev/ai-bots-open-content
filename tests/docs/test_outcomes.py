from pathlib import Path

import pytest
from docs_tree import BODY, FRONT, OUTCOMES, SOLUTION, tree, write

from dabgw.docs.outcomes import check, listing
from dabgw.docs.solutions import OUTCOMES_FILE

REAL_DOCS = Path(__file__).parents[2] / "docs"


def test_check_docs_tree_returns_no_errors(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_openness_kind_the_outcome_leaves_alone_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("[shared-defence]", "[shared-defence, legal-rules]"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        f"{SOLUTION}: outcomes: 'legal-rules' leaves 'service' alone in {OUTCOMES_FILE}"
    ]


def test_check_kind_the_solution_adds_in_outcome_that_leaves_it_alone_returns_no_errors(
    tmp_path: Path,
) -> None:
    # Arrange
    front = FRONT.replace("{service: restricts}", "{availability: adds}").replace(
        "[shared-defence]", "[open-at-own-cost]"
    )
    tree(tmp_path, front=front)

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_kind_the_solution_shifts_in_outcome_that_leaves_it_alone_reports_it(
    tmp_path: Path,
) -> None:
    # Arrange
    front = FRONT.replace("{service: restricts}", "{service: shifts}").replace(
        "[shared-defence]", "[open-at-own-cost]"
    )
    tree(tmp_path, front=front)

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        f"{SOLUTION}: outcomes: 'open-at-own-cost' leaves 'service' alone in {OUTCOMES_FILE}"
    ]


def test_check_empty_openness_in_outcome_that_changes_none_returns_no_errors(
    tmp_path: Path,
) -> None:
    # Arrange
    front = FRONT.replace("{service: restricts}", "{}").replace(
        "[shared-defence]", "[open-at-own-cost]"
    )
    tree(tmp_path, front=front)

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_outcome_heading_without_id_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)
    write(tmp_path, OUTCOMES_FILE, OUTCOMES.replace(" {#legal-rules}", ""))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{OUTCOMES_FILE}: no heading with id {{#legal-rules}}"]


def test_check_outcome_without_table_row_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)
    write(
        tmp_path,
        OUTCOMES_FILE,
        OUTCOMES.replace("| [Legal Rules](#legal-rules) | Rights | |\n", ""),
    )

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        f"{OUTCOMES_FILE}: no row linking to #legal-rules under 'What each outcome changes'"
    ]


def test_check_outcomes_doc_without_table_reports_every_outcome(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)
    text = OUTCOMES.replace("## What each outcome changes", "## Changes")
    write(tmp_path, OUTCOMES_FILE, text)

    # Act
    errors = check(tmp_path)

    # Assert
    assert len(errors) == 7
    assert errors[0] == (
        f"{OUTCOMES_FILE}: no row linking to #fortress under 'What each outcome changes'"
    )


def test_check_without_outcomes_doc_raises(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)
    (tmp_path / OUTCOMES_FILE).unlink()

    # Act, Assert
    with pytest.raises(FileNotFoundError):
        check(tmp_path)


def test_listing_docs_tree_lists_solutions_per_outcome_then_those_without(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path)
    no_outcome = FRONT.replace("[shared-defence]", "[]")
    write(tmp_path, "research/solutions/b.md", no_outcome + BODY.replace("Rate limits", "B"))

    # Act
    lines = listing(tmp_path)

    # Assert
    assert lines[0] == "fortress: 0"
    assert lines[4:6] == ["shared-defence: 1", "  Rate limits"]
    assert lines[-2:] == ["no outcome: 1", "  B"]


def test_listing_outcome_with_more_than_eight_solutions_warns(tmp_path: Path) -> None:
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
