from datetime import date
from pathlib import Path

from docs_tree import BODY, FRONT, README, SOLUTION, tree

from dabgw.docs.solutions import check, glossary, load, problem_groups

REAL_DOCS = Path(__file__).parents[2] / "docs"


def test_load_front_matter_and_body_returns_solution_with_parsed_facts(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    [s] = load(tmp_path)

    # Assert
    assert (s.title, s.family, s.last_checked) == (
        "Rate limits",
        "Blocking and throttling",
        date(2026, 10, 22),
    )
    assert s.problems == ["load"]
    assert (s.control, s.effort, s.step, s.side_effects) == ("host", "config", "built", "low")


def test_load_file_without_front_matter_returns_nothing(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front="")

    # Act
    solutions = load(tmp_path)

    # Assert
    assert solutions == []


def test_check_valid_file_returns_no_errors(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_unknown_value_reports_field(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("control: host", "control: nobody"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:2: control: 'nobody' is not one of host, vendor, needs-bots"]


def test_check_missing_field_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("side_effects: low\n", ""))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:1: side_effects: missing"]


def test_check_unknown_key_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("---\n", "---\nmood: sunny\n", 1))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:2: mood: unknown field"]


def test_check_step_below_furthest_yes_row_reports_inconsistency(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("step: built", "step: specified"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert len(errors) == 1
    assert errors[0].startswith(f"{SOLUTION}:4: step: specified")


def test_check_step_beyond_last_row_not_marked_no_reports_inconsistency(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("step: built", "step: works"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert len(errors) == 1
    assert errors[0].startswith(f"{SOLUTION}:4: step: works")


def test_check_unknown_problem_anchor_reports_line(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, body=BODY.replace("#load", "#nothing"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:13: problem 'nothing' is not in problems.md"]


def test_check_tool_with_control_and_effort_returns_no_errors(tmp_path: Path) -> None:
    # Arrange
    front = "---\nkind: tool\ncontrol: host\neffort: service\n---\n"
    tree(tmp_path, front=front, body="# Peil\n\nDate updated: 2026-12-02\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_glossary_docs_tree_returns_problems_then_field_groups(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    g = glossary(tmp_path)

    # Assert
    assert list(g) == [
        "Problems",
        "Problem groups",
        "Step",
        "Fields",
        "Control",
        "Effort",
        "Side effects",
    ]
    assert g["Problems"]["load"] == ("Load", "The service slows down. It falls over, see cost.")
    assert g["Step"]["used-by-hosts"] == ("Used by hosts", "Sites run it.")
    assert g["Step"]["none"] == ("None", "No row reached.")
    assert g["Control"]["needs-bots"] == ("Needs bots", "Bots too.")


def test_check_value_without_glossary_entry_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, readme=README.replace("- **Host.** The host alone.\n", ""))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:2: control: 'host' has no glossary entry"]


def test_check_real_docs_returns_no_errors() -> None:
    # Arrange
    root = REAL_DOCS

    # Act
    errors = check(root)

    # Assert
    assert errors == []


def test_load_adoption_row_not_applicable_lists_its_step(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    [s] = load(tmp_path)

    # Assert
    assert s.not_applicable == ["honoured-by-bots"]


def test_check_step_skips_not_applicable_row_between_reached_rows(tmp_path: Path) -> None:
    # Arrange
    body = BODY.replace("| Used by hosts | Not found |", "| Used by hosts | Yes |").replace(
        "| Works | Not found |", "| Works | Yes |"
    )
    tree(tmp_path, front=FRONT.replace("step: built", "step: works"), body=body)

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_step_on_not_applicable_row_reports_inconsistency(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("step: built", "step: honoured-by-bots"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        f"{SOLUTION}:4: step: honoured-by-bots is not applicable in the Adoption table"
    ]


def test_glossary_group_heading_with_text_returns_it_as_group_term(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    g = glossary(tmp_path)

    # Assert
    assert g["Problem groups"] == {
        "shared-problems": ("Shared problems", "More than one party has them.")
    }
    assert list(g["Problems"]) == ["load", "cost"]


def test_problem_groups_docs_tree_returns_label_key_and_problems_in_file_order(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    groups = problem_groups(tmp_path)

    # Assert
    assert groups == [
        {"name": "Hosts", "key": "problems-of-hosts", "problems": ["load"]},
        {"name": "Shared", "key": "shared-problems", "problems": ["cost"]},
    ]
