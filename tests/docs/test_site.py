import json
import re
from datetime import date
from pathlib import Path
from typing import Any

from docs_tree import SOLUTION, tree

from dabgw.docs.site import abbreviations, build
from dabgw.docs.solutions import load

BASE = "https://example.org/blob/main/"
REAL_DOCS = Path(__file__).parents[2] / "docs"


def embedded(html: str) -> dict[str, Any]:
    raw = re.search(r'id="data">(.*?)</script>', html, re.S)
    assert raw
    data: dict[str, Any] = json.loads(raw.group(1))
    return data


def test_build_old_check_date_embeds_solution_flagged_stale(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2027, 6, 1), BASE)

    # Assert
    data = embedded(out.read_text())
    assert out == tmp_path / "out" / "index.html"
    assert data["built"] == "2027-06-01"
    assert data["solutions"][0]["title"] == "Rate limits"
    assert data["solutions"][0]["stale"] is True


def test_build_base_url_makes_links_absolute(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    data = embedded(out.read_text())
    assert data["solutions"][0]["href"] == f"{BASE}docs/{SOLUTION}"


def test_build_base_url_links_home_to_docs_readme(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    assert embedded(out.read_text())["home"] == f"{BASE}docs/README.md"


def test_build_no_base_url_links_home_to_site_index(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), None)

    # Assert
    assert embedded(out.read_text())["home"] == "index.html"


def test_build_no_base_url_links_to_gateway_replay_page(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), None)

    # Assert
    assert embedded(out.read_text())["replay"] == "gateway/replay.html"


def test_build_base_url_has_no_replay_link(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    assert embedded(out.read_text())["replay"] is None


def test_build_no_base_url_makes_links_relative_html_pages(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), None)

    # Assert
    assert (
        embedded(out.read_text())["solutions"][0]["href"] == SOLUTION.removesuffix(".md") + ".html"
    )


def test_build_no_base_url_readme_links_to_folder_index_page(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")
    solution = tmp_path / "docs" / SOLUTION
    readme = solution.with_name("README.md")
    readme.write_text(solution.read_text())
    solution.unlink()

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), None)

    # Assert
    href = embedded(out.read_text())["solutions"][0]["href"]
    assert href == str(Path(SOLUTION).with_name("index.html"))


def test_abbreviations_docs_tree_lists_each_glossary_term_on_one_line(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = abbreviations(tmp_path / "docs", tmp_path / "abbr.md")

    # Assert
    lines = out.read_text().splitlines()
    assert "*[Load]: The service slows down. It falls over, see cost." in lines
    assert "*[Judgement]: Drafted by the author." in lines


def test_build_docs_tree_embeds_glossary_from_docs(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    gloss = embedded(out.read_text())["glossary"]
    assert gloss["Problems"]["load"] == ["Load", "The service slows down. It falls over, see cost."]
    assert gloss["Fields"]["judgement"] == ["Judgement", "Drafted by the author."]


def test_build_recent_check_date_is_not_flagged_stale(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    assert embedded(out.read_text())["solutions"][0]["stale"] is False


def test_build_title_with_script_close_escapes_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")
    page = tmp_path / "docs" / SOLUTION
    page.write_text(page.read_text().replace("# Rate limits", "# </script>x"))

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    html = out.read_text()
    assert html.count("</script>") == 2
    assert embedded(html)["solutions"][0]["title"] == "</script>x"


def test_build_page_starts_with_title_and_has_no_document_tags(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert html.startswith("<title>")
    assert not re.search(r"<(!doctype|html|head|body)\b", html, re.I)


def test_build_real_docs_contains_every_trial_solution_title(tmp_path: Path) -> None:
    # Arrange
    titles = [s.title for s in load(REAL_DOCS)]

    # Act
    html = build(REAL_DOCS, tmp_path, date(2026, 12, 2), BASE).read_text()

    # Assert
    assert len(titles) > 11
    assert all(json.dumps(t, ensure_ascii=False)[1:-1] in html for t in titles)


def test_build_not_applicable_row_embeds_skipped_step(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 10, 30), BASE)

    # Assert
    assert embedded(out.read_text())["solutions"][0]["not_applicable"] == ["followed-by-bots"]


def test_build_family_readme_names_category_embeds_it_on_solution(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")
    solution = tmp_path / "docs" / SOLUTION
    technical = solution.parent / "technical"
    (technical / "rate").mkdir(parents=True)
    (technical / "rate" / "limits.md").write_text(solution.read_text())
    (technical / "rate" / "README.md").write_text("# Rate\n\nCategory: [Technical](../README.md)\n")
    solution.unlink()

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    assert embedded(out.read_text())["solutions"][0]["category"] == "Technical"


def test_build_no_family_readme_leaves_category_empty(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    assert embedded(out.read_text())["solutions"][0]["category"] == ""


def test_build_solutions_readme_table_lists_categories_in_its_order(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")
    readme = tmp_path / "docs" / "research" / "solutions" / "README.md"
    readme.write_text(
        "# Solutions\n\n| Category | Holds |\n|---|---|\n| [Technical](technical/) | x |\n"
        "| [Agreements](agreements/) | y |\n"
    )

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    assert embedded(out.read_text())["categories"] == ["Technical", "Agreements"]


def test_build_page_phone_width_swaps_matrix_for_one_block_per_problem(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'h("div", {class: "pv"}, problems.map(' in html


def test_build_page_view_switch_names_readers_with_their_question(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert (
        '<a href="#repository-teams">Repository teams<small>what you can do now</small></a>' in html
    )
    assert (
        '<a href="#working-group">Working group<small>background for deciding</small></a>' in html
    )


def test_build_problem_evidence_tag_embeds_key_label_reason_date_and_stale(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")
    problems = tmp_path / "docs" / "research" / "problems.md"
    problems.write_text(
        problems.read_text().replace(
            "**Who has it.** Hosts.",
            "**Who has it.** Hosts.\n\n**Where it is documented.** Not documented. No case shown. Last checked 2026-01-02.",
        )
    )

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    assert embedded(out.read_text())["evidence"] == {
        "load": ["none", "Not documented.", "No case shown.", "2026-01-02", True]
    }


def test_build_problems_page_link_follows_base_url(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    assert embedded(out.read_text())["problems"] == f"{BASE}docs/research/problems.md"


def test_build_page_matrix_has_annotated_how_to_read_sample(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert "How to read this" in html
    assert 'h("ol", {class: "key-notes"}' in html


def test_build_page_marks_furthest_in_cells_not_under_problem_name(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert '"furthest: "' not in html
    assert ".top .step{" in html


def test_build_page_has_no_judgement_badges(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert "judgement()" not in html


def test_build_docs_tree_embeds_problem_groups_in_file_order(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    groups = embedded(out.read_text())["problem_groups"]
    assert [(g["name"], g["problems"]) for g in groups] == [
        ("Hosts", ["load"]),
        ("Shared", ["cost"]),
    ]


def test_build_page_groups_problem_chips_and_notes_unaddressed_problem(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert '"Problem · by who has it"' in html
    assert "No solution in the research addresses this yet. " in html


def test_build_page_host_lens_has_pressable_step_bar_that_filters_the_table(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert "const stepBar = " in html
    assert "filter.step = on ? null : step" in html
    assert "s.step === filter.step" in html


def test_build_page_step_bar_states_its_numbers_in_text_and_loads_no_library(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert "solutions in view, by step" in html
    assert "<script src" not in html


def test_build_page_working_group_overview_sums_up_problems_and_links_those_without_solution(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert '" have a solution, "' in html
    assert "goTo(p.id)" in html
    assert "const furthest = " not in html


def test_build_page_overview_stacks_steps_with_counts_and_a_legend(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'stepBar(stepCounts(by[k]), "solutions", label(c) + " solutions", null, true)' in html
    assert "stepLegend(null)" in html
    assert 'class: i > 1 ? "sw hi" : "sw"' in html
    assert 'h("div", {class: "cs"' not in html


def test_build_page_overview_keeps_matrix_rows_free_of_new_content(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert (
        'h("tr", {"data-problem": p.id}, h("th", {scope: "row"}, problem(p.id), evidence(p.id), noSolution(p.id)),'
        in html
    )


def test_build_page_overview_has_bar_per_control_sized_against_the_largest(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'const CONTROLS = ["host", "vendor", "needs-bots"]' in html
    assert '"width:" + 100 * by[k].length / most + "%"' in html
    assert "Solutions by control, by step" in html


def test_build_page_steps_follow_the_adoption_ladder(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'const STEPS = ["specified", "built", "used-by-hosts", "followed-by-bots"]' in html
    assert "honoured-by-bots" not in html
    assert '"works"' not in html


def test_build_page_solutions_table_shows_effect_and_acts_on_with_tooltips(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'th("Effect", "Effect")' in html
    assert 'th("Acts on", "acts-on")' in html
    assert 'term(label(s.effect), "Effect", s.effect)' in html
    assert 'term(label(a), "Acts on", a)' in html


def test_build_page_overview_stacks_effect_in_one_bar_with_share_in_text(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'const EFFECTS = ["shown", "stated", "no-effect", "undocumented"]' in html
    assert "const effectBar = " in html
    assert '" of " + total + " (" + Math.round(100 * n / total) + "%)"' in html


def test_build_page_overview_gives_each_acts_on_group_its_own_bar_out_of_all(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'const ACTS_ON = ["polite", "naive", "disguised", "people"]' in html
    assert "A solution can act on several groups" in html
    assert "Solutions by effect and by who they act on" not in html


def test_build_page_solutions_table_shows_empty_acts_on_as_muted_none(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'h("span", {class: "tag"}, "none")' in html
    assert '"no visitors")' not in html
