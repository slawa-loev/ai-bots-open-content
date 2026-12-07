from datetime import date
from pathlib import Path

from dabgw.docs.evidence import check, load

TAG = "- **Where it is documented.** {} A reason. Last checked 2026-10-22."
PROBLEMS = """# Problems

## Incentives: a lens, not a problem

- No tag needed here.

## Problems of hosts

## Load

The service slows down.

**Who has it.** Hosts.

{load}

## Cost

What it costs.

{cost}

## Further reading
"""


def write(root: Path, load: str = "", cost: str = "") -> None:
    path = root / "research" / "problems.md"
    path.parent.mkdir(parents=True)
    path.write_text(PROBLEMS.format(load=load, cost=cost))


def tag(value: str) -> str:
    return TAG.format(value)


def test_check_one_known_tag_per_problem_returns_no_errors(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, tag("Not documented."), tag("In the Netherlands."))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_missing_tag_reports_the_problem(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, tag("Not documented."), "")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == ["research/problems.md: Cost has no documentation tag"]


def test_check_unknown_value_reports_the_problem(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, tag("Everywhere."), tag("Not documented."))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        "research/problems.md: Load has an unknown documentation tag: "
        "Everywhere. A reason. Last checked 2026-10-22."
    ]


def test_check_two_tags_reports_the_problem(tmp_path: Path) -> None:
    # Arrange
    write(
        tmp_path, tag("Not documented.") + "\n\n" + tag("Not documented."), tag("Not documented.")
    )

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == ["research/problems.md: Load has 2 documentation tags"]


def test_load_returns_tag_key_and_reason_by_anchor(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, tag("Outside the Netherlands only."), tag("In the Netherlands."))

    # Act
    found = load(tmp_path)

    # Assert
    assert found == {
        "load": ("outside-nl", "Outside the Netherlands only.", "A reason.", date(2026, 10, 22)),
        "cost": ("in-nl", "In the Netherlands.", "A reason.", date(2026, 10, 22)),
    }


def test_check_tag_without_date_reports_the_problem(tmp_path: Path) -> None:
    # Arrange
    write(
        tmp_path, "- **Where it is documented.** Not documented. A reason.", tag("Not documented.")
    )

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        "research/problems.md: Load has no 'Last checked YYYY-MM-DD.' at the end of its tag"
    ]
