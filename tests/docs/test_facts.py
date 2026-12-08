import subprocess
from pathlib import Path

import pytest

from dabgw.docs.facts import compare, main

OLD = (
    "**Stated.** Bots made 41% of 1,200 requests.[^a] See [Peil](../peil/README.md).\n\n"
    "[^a]: Primary. Checked 2026-10-06. [T](https://e.org/x)\n"
)


def test_compare_reworded_prose_returns_nothing() -> None:
    # Arrange
    new = OLD.replace("Bots made", "Of 1,200 requests, bots made").replace(" of 1,200 requests", "")

    # Act
    changes = compare(OLD, new)

    # Assert
    assert changes == []


@pytest.mark.parametrize(
    ("old", "new", "change"),
    [
        ("41%", "40%", "lost number: 41%"),
        ("[^a] See", " See", "lost footnote-ref: a"),
        ("[^a]: Primary", "[^b]: Primary", "lost footnote: a"),
        ("(../peil/README.md)", "(../peil/design.md)", "lost link: ../peil/README.md"),
        ("**Stated.**", "**Shown.**", "lost claim-label: Stated"),
    ],
)
def test_compare_changed_fact_reports_lost(old: str, new: str, change: str) -> None:
    assert change in compare(OLD, OLD.replace(old, new))


def test_compare_added_number_reports_added() -> None:
    assert compare("A b.\n", "A b in 2026.\n") == ["added number: 2026"]


def git(repo: Path, *args: str) -> None:
    command = ["git", "-C", str(repo), *args]
    subprocess.run(command, check=True, capture_output=True)  # noqa: S603 - fixed command, test input only


def test_main_changed_and_new_docs_print_changes_and_exit_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Arrange
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/a.md").write_text("Bots made 41%.\n")
    (tmp_path / "docs/same.md").write_text("Seen 3 times.\n")
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", ".")
    git(tmp_path, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base")
    (tmp_path / "docs/a.md").write_text("Bots made 40%.\n")
    (tmp_path / "docs/b.md").write_text("New in 2026.\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.argv", ["facts", "HEAD"])

    # Act
    with pytest.raises(SystemExit) as exit_:
        main()

    # Assert
    assert exit_.value.code == 1
    assert capsys.readouterr().out.splitlines() == [
        "docs/a.md: lost number: 41%",
        "docs/a.md: added number: 40%",
        "docs/b.md: added number: 2026",
    ]


def test_main_style_only_change_prints_ok_and_exits_zero(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Arrange
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/a.md").write_text("Bots don't stop at 41%.\n")
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", ".")
    git(tmp_path, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base")
    (tmp_path / "docs/a.md").write_text("Bots do not stop at 41%.\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.argv", ["facts", "HEAD"])

    # Act
    with pytest.raises(SystemExit) as exit_:
        main()

    # Assert
    assert exit_.value.code == 0
    assert capsys.readouterr().out.strip() == "ok"
