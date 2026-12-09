from pathlib import Path

import pytest

from dabgw.docs.style import check, main


def run(tmp_path: Path, text: str, name: str = "a.md") -> list[str]:
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return check(tmp_path)


def test_check_clean_prose_returns_nothing(tmp_path: Path) -> None:
    assert run(tmp_path, "# Doc\n\nBots ignore robots.txt.\n") == []


def test_check_em_dash_reports_error_with_line(tmp_path: Path) -> None:
    # Arrange
    text = "# Doc\n\nA bot — a crawler.\n"

    # Act
    [hit] = run(tmp_path, text)

    # Assert
    assert hit == "a.md:3: error: em-dash: —"


def test_check_em_dash_as_empty_table_cell_returns_nothing(tmp_path: Path) -> None:
    assert run(tmp_path, "| a | — |\n| — | b |\n") == []


def test_check_bold_label_at_paragraph_start_reports_error(tmp_path: Path) -> None:
    [hit] = run(tmp_path, "**Why it matters:** because.\n")

    assert hit == "a.md:1: error: bold-label: **Why it matters:**"


def test_check_bold_label_in_list_item_returns_nothing(tmp_path: Path) -> None:
    assert run(tmp_path, "- **Label.** text\n1. **Step.** text\n") == []


@pytest.mark.parametrize("label", ["Untested", "Stated", "Shown", "No effect"])
def test_check_claim_label_returns_nothing(tmp_path: Path, label: str) -> None:
    assert run(tmp_path, f"**{label}.** Not found.\n") == []


def test_check_bold_term_inside_sentence_returns_nothing(tmp_path: Path) -> None:
    assert run(tmp_path, "A **repository** is a site.\n") == []


@pytest.mark.parametrize(
    "word", ["honour", "Honoured", "leverage", "tooling", "ecosystem", "upstream", "sits", "lanes"]
)
def test_check_banned_word_reports_error(tmp_path: Path, word: str) -> None:
    [hit] = run(tmp_path, f"The {word} here.\n")

    assert hit == f"a.md:1: error: banned-word: {word}"


def test_check_banned_word_part_of_longer_word_returns_nothing(tmp_path: Path) -> None:
    assert run(tmp_path, "The planes and the sitsa.\n") == []


@pytest.mark.parametrize("word", ["names", "signal", "signals", "holds", "split", "surface"])
def test_check_sense_dependent_word_reports_warning(tmp_path: Path, word: str) -> None:
    [hit] = run(tmp_path, f"It {word} it.\n")

    assert hit == f"a.md:1: warning: word: {word}"


def test_check_not_but_reports_warning(tmp_path: Path) -> None:
    [hit] = run(tmp_path, "It is not a gate but a door.\n")

    assert hit.startswith("a.md:1: warning: not-but:")


def test_check_not_only_but_also_returns_nothing(tmp_path: Path) -> None:
    assert run(tmp_path, "It is not only a gate but also a door.\n") == []


def test_check_checked_not_rechecked_idiom_returns_nothing(tmp_path: Path) -> None:
    assert run(tmp_path, "[^a]: Primary. Checked 2026-10-06, not rechecked.\n") == []


def test_check_comma_not_reports_warning(tmp_path: Path) -> None:
    [hit] = run(tmp_path, "A gate, not a wall.\n")

    assert hit.startswith("a.md:1: warning: not-but:")


def test_check_skipped_regions_return_nothing(tmp_path: Path) -> None:
    # Arrange
    text = (
        "---\ntitle: a — b upstream\n---\n\n"
        "```\nupstream — x\n```\n\n"
        "`upstream` [link](https://example.org/upstream—x) https://example.org/lane\n"
        "<!-- upstream — x\nlane -->\n"
        'Said "upstream — x" and “lane” here.\n'
        "Fields `followed-by-bots`, usage-signals and upstream-first.\n"
    )

    # Act
    hits = run(tmp_path, text)

    # Assert
    assert hits == []


def test_check_footnote_definition_checks_text_and_skips_quoted_title(tmp_path: Path) -> None:
    # Arrange
    text = '[^a]: Primary. "The ecosystem" upstream. [T](https://e.org)\n'

    # Act
    [hit] = run(tmp_path, text)

    # Assert
    assert hit == "a.md:1: error: banned-word: upstream"


@pytest.mark.parametrize(
    ("text", "rule", "match"),
    [
        ("Bots don't stop.", "contraction", "don't"),
        ("It's late.", "contraction", "It's"),
        ("They're here.", "contraction", "They're"),
        ("The end state is near.", "avoided-term", "end state"),
        ("One lever works.", "avoided-term", "lever"),
        ("Back to the two unknowns.", "avoided-term", "the two unknowns"),
        ("RSL says nothing about it.", "vague-negative", "says nothing about"),
        ("Asking again changes nothing.", "vague-negative", "changes nothing"),
        ("It does nothing to the load.", "vague-negative", "does nothing to"),
    ],
)
def test_check_error_pattern_reports_error(
    tmp_path: Path, text: str, rule: str, match: str
) -> None:
    [hit] = run(tmp_path, f"{text}\n")

    assert hit == f"a.md:1: error: {rule}: {match}"


def test_check_possessive_returns_nothing(tmp_path: Path) -> None:
    assert run(tmp_path, "The bot's agent and the repositories' terms.\n") == []


def test_check_signpost_after_opening_reports_error(tmp_path: Path) -> None:
    [hit] = run(
        tmp_path, "# Doc\n\nBots ignore robots.txt.\n\n## Part\n\nThis section lists bots.\n"
    )

    assert hit == "a.md:7: error: signpost: This section"


def test_check_signpost_in_opening_paragraph_returns_nothing(tmp_path: Path) -> None:
    assert run(tmp_path, "# Doc\n\nThis document compares the directions.\n") == []


def test_check_signpost_in_opening_after_metadata_returns_nothing(tmp_path: Path) -> None:
    text = "# Doc\n\nDate updated: 2026-10-08\nInput for [11](a.md)\n\nThis doc sets out two problems.\n"

    assert run(tmp_path, text) == []


@pytest.mark.parametrize(
    ("name", "text", "rule", "match"),
    [
        ("a.md", "Teams deal with bots.", "phrasal-verb", "deal with"),
        ("a.md", "Hosts set up a rule.", "phrasal-verb", "set up"),
        ("a.md", "Nobody found out why.", "phrasal-verb", "found out"),
        ("a.md", "We tested it.", "we", "We"),
        ("a.md", "It is our view.", "we", "our"),
        ("research/a.md", "You can run it.", "you", "You"),
        ("report/a.md", "The edge checks it.", "term", "edge"),
        ("report/a.md", "Bots check in first.", "term", "check in"),
        ("report/a.md", "It uses the bulk channel.", "term", "bulk channel"),
        ("a.md", "It ends in the sector front door.", "name", "sector front door"),
        ("a.md", "Direction A (measure bots) helps.", "name", "measure bots"),
        ("a.md", "Keys are reusable (B).", "name", "B"),
        ("a.md", "It is a gate, which helps.", "which", ", which"),
        ("a.md", "Bots stay, and that matters.", "which", ", and that"),
    ],
)
def test_check_warning_pattern_reports_warning(
    tmp_path: Path, name: str, text: str, rule: str, match: str
) -> None:
    [hit] = run(tmp_path, f"{text}\n", name)

    assert hit == f"{name}:1: warning: {rule}: {match}"


@pytest.mark.parametrize(
    ("name", "text"),
    [
        ("peil/a.md", "You run it on your logs."),
        ("guides/a.md", "You write a test."),
        ("gateway/a.md", "The edge checks the bulk channel token."),
        ("peil/a.md", "Bots check in at the edge."),
        ("report/a.md", "It may miss edge cases."),
        ("a.md", "Bots from the US and the EU."),
        ("a.md", "The Machine Channel scenario ends in the Sector Front Door outcome."),
        ("a.md", "Direction B and directions C and D reuse it."),
        ("a.md", "The group's scenario A and bot group B."),
        ("a.md", "| Direction | A, B, C |"),
    ],
)
def test_check_allowed_use_returns_nothing(tmp_path: Path, name: str, text: str) -> None:
    assert run(tmp_path, f"{text}\n", name) == []


def test_check_sentence_over_40_words_reports_warning(tmp_path: Path) -> None:
    # Arrange
    long = " ".join(["bots"] * 41) + ". Short one."

    # Act
    [hit] = run(tmp_path, f"{long}\n")

    # Assert
    assert hit == "a.md:1: warning: long-sentence: 41 words"


def test_check_table_row_over_40_words_returns_nothing(tmp_path: Path) -> None:
    assert run(tmp_path, "| " + " ".join(["bots"] * 41) + " |\n") == []


def test_check_archive_folder_is_skipped(tmp_path: Path) -> None:
    assert run(tmp_path, "A — b\n", "archive/old.md") == []


def test_main_warnings_only_prints_summary_and_exits_zero(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Arrange
    (tmp_path / "a.md").write_text("It splits.\nIt is split.\n")
    monkeypatch.setattr("sys.argv", ["style", str(tmp_path)])

    # Act
    with pytest.raises(SystemExit) as exit_:
        main()

    # Assert
    assert exit_.value.code == 0
    assert "0 errors, 1 warnings" in capsys.readouterr().out


def test_main_error_exits_one_and_clean_prints_ok(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Arrange
    (tmp_path / "a.md").write_text("A — b\n")
    monkeypatch.setattr("sys.argv", ["style", str(tmp_path)])

    # Act
    with pytest.raises(SystemExit) as bad:
        main()
    (tmp_path / "a.md").write_text("A b\n")
    with pytest.raises(SystemExit) as good:
        main()

    # Assert
    assert bad.value.code == 1
    assert good.value.code == 0
    assert capsys.readouterr().out.strip().endswith("ok")


def test_check_underscore_italics_reports_error(tmp_path: Path) -> None:
    [hit] = run(tmp_path, "The group _Trainen van AI_ meets.\n")

    assert hit == "a.md:1: error: italics-marker: _Trainen van AI_"


@pytest.mark.parametrize(
    "text", ["The *Peil* tool.", "A snake_case_name here.", "The __init__ file."]
)
def test_check_star_italics_or_snake_case_returns_nothing(tmp_path: Path, text: str) -> None:
    assert run(tmp_path, f"{text}\n") == []
