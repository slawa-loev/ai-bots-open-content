from pathlib import Path

import pytest

from dabgw.docs.citations import check, main

DEF = "[^a]: Primary. [Title](https://example.org/a)"


def write(root: Path, name: str, text: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def test_check_cited_defined_footnote_returns_no_errors(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, "a.md", f"Claim.[^a]\n\n{DEF}\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_references_heading_reports_section_left(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, "a.md", "# Doc\n\n## References\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == ["a.md:3: References section left"]


def test_check_duplicate_definition_reports_defined_twice(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, "a.md", f"Claim.[^a]\n\n{DEF}\n{DEF}\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == ["a.md:4: [^a] defined twice"]


def test_check_definition_without_kind_reports_no_kind(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, "a.md", "Claim.[^a]\n\n[^a]: [Title](https://example.org/a)\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == ["a.md:3: [^a] names no kind"]


def test_check_uncited_definition_reports_not_cited(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, "a.md", f"{DEF}\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == ["a.md:1: [^a] is not cited"]


def test_check_citation_without_definition_reports_no_definition(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, "a.md", "Claim.[^a]\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == ["a.md: [^a] has no definition"]


def test_check_definition_in_other_file_does_not_satisfy_citation(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, "a.md", "Claim.[^a]\n")
    write(tmp_path, "b.md", f"Claim.[^a]\n\n{DEF}\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == ["a.md: [^a] has no definition"]


def test_check_bare_external_link_in_prose_reports_link(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, "a.md", "See [x](https://example.org/x).\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == ["a.md:1: external link outside a footnote: https://example.org/x"]


def test_check_link_to_own_repository_in_prose_is_allowed(tmp_path: Path) -> None:
    # Arrange
    url = "https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/README.md"
    write(tmp_path, "a.md", f"See [edge]({url}).\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_link_whose_text_is_its_host_is_allowed(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, "a.md", "Tested [research.vu.nl](https://research.vu.nl/).\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_external_link_in_further_reading_is_allowed(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, "a.md", "## Further reading\n\n- [x](https://example.org/x)\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_external_link_in_code_span_or_fence_is_ignored(tmp_path: Path) -> None:
    # Arrange
    text = "Use `[x](https://example.org/x)`.\n\n```\n[y](https://example.org/y)\n```\n"
    write(tmp_path, "a.md", text)

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_archive_and_guides_are_skipped(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, "archive/old.md", "## References\n")
    write(tmp_path, "guides/g.md", "See [x](https://example.org/x).\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_slug_with_two_urls_reports_several_urls(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, "a.md", f"Claim.[^a]\n\n{DEF}\n")
    write(tmp_path, "b.md", "Claim.[^a]\n\n[^a]: Primary. [T](https://example.org/b)\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        "slug a names several URLs: ['https://example.org/a', 'https://example.org/b']"
    ]


def test_check_url_with_two_slugs_reports_several_slugs(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, "a.md", f"Claim.[^a]\n\n{DEF}\n")
    write(tmp_path, "b.md", "Claim.[^b]\n\n[^b]: Primary. [T](https://example.org/a)\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == ["URL https://example.org/a has several slugs: ['a', 'b']"]


def test_check_real_docs_returns_no_errors() -> None:
    # Arrange
    docs = Path(__file__).parents[2] / "docs"

    # Act
    errors = check(docs)

    # Assert
    assert errors == []


def test_main_with_errors_prints_them_and_exits_1(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    write(tmp_path, "a.md", "Claim.[^a]\n")
    monkeypatch.setattr("sys.argv", ["citations", str(tmp_path)])

    # Act
    with pytest.raises(SystemExit) as exit_info:
        main()

    # Assert
    assert exit_info.value.code == 1
    assert capsys.readouterr().out == "a.md: [^a] has no definition\n"


def test_main_without_errors_prints_ok_and_exits_0(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    write(tmp_path, "a.md", "Plain.\n")
    monkeypatch.setattr("sys.argv", ["citations", str(tmp_path)])

    # Act
    with pytest.raises(SystemExit) as exit_info:
        main()

    # Assert
    assert exit_info.value.code == 0
    assert capsys.readouterr().out == "ok\n"


def test_check_not_found_footnote_reports_no_kind(tmp_path: Path) -> None:
    # Arrange
    write(tmp_path, "a.md", "Gap.[^a]\n\n[^a]: Not found. Searched 2026-10-22.\n")

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == ["a.md:3: [^a] names no kind"]
