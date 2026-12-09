import importlib.util
import json
import re
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from docs_tree import SOLUTION, tree

from dabgw.docs.site import abbreviations, build, link_first, term_links
from dabgw.docs.solutions import ORGS, load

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


def test_build_solution_with_outcomes_embeds_them(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    assert embedded(out.read_text())["solutions"][0]["outcomes"] == ["shared-defence"]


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


def test_abbreviations_docs_tree_adds_solutions_and_capitalised_names(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = abbreviations(tmp_path / "docs", tmp_path / "abbr.md")

    # Assert
    lines = out.read_text().splitlines()
    assert "*[Rate limits]: Limits requests per client." in lines
    assert "*[direction A]: Measure first. Count the bots at a few repositories." in lines
    assert "*[Direction A]: Measure first. Count the bots at a few repositories." in lines


def test_term_links_docs_tree_links_names_and_leaves_field_values_out(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    links = term_links(tmp_path / "docs")

    # Assert
    assert links["Shared Defence"] == "report/outcomes.md#shared-defence"
    assert links["Direction A"] == "report/directions.md#a-measure-first"
    assert links["Rate limits"] == SOLUTION
    assert links["incentive"] == "glossary.md#terms"
    assert "Low" not in links


ABBR = '<abbr title="t">Fortress</abbr>'
LINKS = {"Fortress": "report/outcomes.md#fortress"}


def test_link_first_second_mention_links_only_the_first_outside_headings() -> None:
    # Arrange
    html = f"<h2>{ABBR}</h2><p>{ABBR} and {ABBR}</p>"

    # Act
    out = link_first(html, "research/problems.md", LINKS)

    # Assert
    linked = f'<a href="../report/outcomes.html#fortress">{ABBR}</a>'
    assert out == f"<h2>{ABBR}</h2><p>{linked} and {ABBR}</p>"


def test_link_first_mention_inside_a_link_counts_as_linked() -> None:
    # Arrange
    html = f'<p><a href="x.html">{ABBR}</a> and {ABBR}</p>'

    # Act
    out = link_first(html, "report/report.md", LINKS)

    # Assert
    assert out == html


def test_link_first_on_the_defining_page_adds_no_link() -> None:
    # Arrange
    html = f"<p>{ABBR}</p>"

    # Act
    out = link_first(html, "report/outcomes.md", LINKS)

    # Assert
    assert out == html


def test_build_docs_tree_embeds_glossary_from_docs(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    gloss = embedded(out.read_text())["glossary"]
    assert gloss["Problems"]["load"] == [
        "Load",
        "The service slows down. It falls over, see cost.",
        f"{BASE}docs/research/problems.md#load",
    ]


def test_build_no_base_url_glossary_links_to_page_and_anchor(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), None)

    # Assert
    gloss = embedded(out.read_text())["glossary"]
    assert gloss["Outcomes"]["shared-defence"][2] == "report/outcomes.html#shared-defence"
    assert gloss[ORGS]["ukb"][2] == "glossary.html#organisations-services-and-abbreviations"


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
    assert (
        '<a href="#follow-up-projects">Follow-up projects<small>what to do next</small></a>' in html
    )


def test_build_problem_evidence_tag_embeds_key_label_reason_date_and_stale(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")
    problems = tmp_path / "docs" / "research" / "problems.md"
    problems.write_text(
        problems.read_text().replace(
            "**Who has it.** Hosts.",
            "**Who has it.** Hosts.\n\n- **Where it is documented.** Not documented. No case shown. Last checked 2026-01-02.",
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


def test_build_outcomes_page_link_follows_base_url(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    assert embedded(out.read_text())["outcomes"] == f"{BASE}docs/report/outcomes.md"


def test_build_no_base_url_links_outcomes_to_html_page(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), None)

    # Assert
    assert embedded(out.read_text())["outcomes"] == "report/outcomes.html"


def test_build_page_matrix_has_annotated_how_to_read_sample(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert "How to read this" in html
    assert 'h("ol", {class: "key-notes"}' in html


def test_build_page_has_no_ring_around_adoption_badges(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert ".top .step{" not in html
    assert "Strongest evidence of effect for this problem" not in html


def test_build_page_tags_effect_of_solutions_aimed_at_the_problem(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert "const aimed = (s, p) => s.problems[0] === p;" in html
    assert 'const TAGGED = ["shown", "stated", "no-effect"];' in html
    assert "TAGGED.find(e => m.hits.some(s => aimed(s, p) && s.effect === e))" in html
    assert "aimed(s, p) && TAGGED.includes(s.effect) ? effectTag(s.effect) : null" in html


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
    assert 'term("Problem", "Fields", "problems"), " · by who has it"' in html
    assert "No potential solution in the research addresses this yet. " in html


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
    assert "potential solutions in view, by adoption step" in html
    assert "<script src" not in html


def test_build_page_overview_counts_each_problem_once_at_its_strongest_effect(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert '"a potential solution ", term("shown to help", "Effect", "shown")' in html
    assert '"one ", term("stated to help", "Effect", "stated")' in html
    assert '"only potential solutions"' in html
    assert "goTo(p.id)" in html
    assert '" have a solution, "' not in html


def test_build_page_overview_states_followed_by_bots_out_of_all(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert '" are followed by bots; for "' in html
    assert '" that adoption step does not apply."' in html


def test_build_page_key_and_phone_lead_say_adoption_step(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert "The bars: adoption, how far the family's furthest potential solution has got." in html
    assert "Each adoption step adds a bar:" in html
    assert "An orange pip: that adoption step does not apply" in html
    assert "with the adoption of each family's furthest potential solution." in html


def test_build_page_calls_entries_potential_solutions(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert "Potential solutions, lowest effort first" in html
    assert "Problems by potential solutions" in html
    assert '"no potential solution"' in html
    assert '"Solutions, lowest effort first"' not in html


def test_build_page_labels_steps_with_adoption_glossary_group(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'term(label(step), "Adoption", step)' in html
    assert '"Step", ' not in html


def test_build_page_overview_stacks_steps_with_counts_and_a_legend(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert (
        'stepBar(stepCounts(by[k]), "potential solutions", label(c) + " potential solutions", null, true)'
        in html
    )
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
    assert "Potential solutions by control, by adoption step" in html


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


def test_build_page_solutions_table_shows_what_it_modifies_with_arrows_and_tooltips(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'th("Modifies", "modifies")' in html
    assert 'const ARROW = {restricts: "↓", adds: "↑", shifts: "⇄"}' in html
    assert 'term(ARROW[d], "Direction", d), " ", term(label(o), "Openness", o)' in html


def test_build_page_modifies_filter_has_a_chip_per_kind_and_a_none_chip(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'chips("Modifies", [...OPENNESS, "none"], "openness"' in html
    assert '!filter.openness || (filter.openness === "none" ? !kinds(s.openness).length' in html


def test_build_page_outcome_filter_and_column_link_each_outcome_heading(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'chips("Outcome", OUTCOMES, "outcome"' in html
    assert 'th("Outcome", "outcomes")' in html
    assert 'h("a", {href: D.outcomes + "#" + n}, G.Outcomes[n][0])' in html
    assert '"Openness", "Direction", "Outcomes", "Documented"]' in html


def test_build_page_overview_stacks_effect_in_one_bar_with_share_in_text(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'const EFFECTS = ["shown", "stated", "no-effect", "untested"]' in html
    assert "const effectBar = " in html
    assert '" of " + total + " (" + Math.round(100 * n / total) + "%)"' in html
    assert (
        'shown: "shown to help", stated: "stated to help", "no-effect": "found no effect"' in html
    )


def test_build_page_overview_gives_each_acts_on_group_its_own_bar_out_of_all(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'const ACTS_ON = ["polite", "naive", "disguised", "people"]' in html
    assert "A potential solution can act on several groups" in html
    assert "Solutions by effect and by who they act on" not in html


def test_build_page_overview_splits_each_openness_kind_bar_by_direction(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'const OPENNESS = ["rights", "availability", "service"]' in html
    assert "Potential solutions by what they modify" in html
    assert "what they limit" not in html
    assert "const modifyBars = " in html
    assert "none, they only measure or describe" in html


def test_build_page_solutions_table_shows_empty_acts_on_as_muted_none(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'h("span", {class: "tag"}, "none")' in html
    assert '"no visitors")' not in html


TITLE = "AI, Bots and Open Access: Problems and Potential (Technical) Solutions"


def test_build_page_title_and_heading_name_problems_and_potential_solutions(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert f"<title>{TITLE}</title>" in html
    assert f"<h1>{TITLE}</h1>" in html
    assert "Bot Access Atlas" not in html


def test_build_page_numbers_heading_is_in_numbers(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'h("h2", {}, "In numbers")' in html
    assert 'h("h2", {}, "Overview")' not in html


def test_nav_hook_links_overview_after_report_section() -> None:
    # Arrange
    spec = importlib.util.spec_from_file_location(
        "site_hook", Path(__file__).parents[2] / "hooks" / "site.py"
    )
    assert spec and spec.loader
    hook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hook)
    nav = SimpleNamespace(
        items=[
            SimpleNamespace(is_section=True, title="Research", children=[]),
            SimpleNamespace(is_section=True, title="Report", children=[]),
        ]
    )

    # Act
    hook.on_nav(nav, None, None)

    # Assert
    assert (nav.items[1].title, nav.items[1].url) == (
        "Problems and Solutions overview",
        "overview.html",
    )


def test_nav_hook_report_section_gets_label_and_short_page_titles_in_reading_order() -> None:
    # Arrange
    spec = importlib.util.spec_from_file_location(
        "site_hook", Path(__file__).parents[2] / "hooks" / "site.py"
    )
    assert spec and spec.loader
    hook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hook)
    pages = [
        SimpleNamespace(is_section=False, file=SimpleNamespace(src_uri=f"report/{name}.md"))
        for name in ("directions", "outcomes", "practices", "report")
    ]
    research = SimpleNamespace(is_section=True, title="Research", children=[])
    report = SimpleNamespace(is_section=True, title="Report", children=pages)
    nav = SimpleNamespace(items=[research, report])

    # Act
    hook.on_nav(nav, None, None)

    # Assert
    assert [item.title for item in nav.items] == [
        "Report: AI, Bots and Open Access",
        "Problems and Solutions overview",
        "Research",
    ]
    assert [page.title for page in report.children] == [
        "Main report",
        "Directions",
        "Practices",
        "Outcomes",
    ]


def test_build_page_phone_block_family_name_is_a_button_that_toggles_the_family(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert '"data-pfam": f.name' in html
    assert 'section[data-problem="${CSS.escape(p.id)}"] [data-pfam="${CSS.escape(f.name)}"]' in html
    assert "Press a family to list its potential solutions" in html


def test_build_page_effect_tags_use_each_modes_own_tokens(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert "--ef-" not in html
    assert 'shown: ["st3", "sti"], stated: ["st1", "ink"]' in html


def test_build_page_effect_tag_has_no_native_title_and_no_underline(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'aimed at this problem"}, term(e, "Effect", e))' not in html
    assert 'h("span", {class: "eff", style: effectStyle(e)}, term(e.replace' in html
    assert ".eff .term{border-bottom-color:currentColor}" not in html
    assert ".eff .term{border-bottom:0}" in html


def test_build_page_effect_key_note_lists_three_tags_and_says_no_tag_is_untested(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert (
        "The tags: effect, when a potential solution in this family is aimed at this problem."
        " Effect is judged against the first problem a potential solution lists; the strongest evidence shows:"
        in html
    )
    assert 'effectTag("shown"), " to help"' in html
    assert 'effectTag("stated"), " to help"' in html
    assert 'h("span", {}, effectTag("no-effect"))' in html
    assert 'effectTag("untested")' not in html
    assert '" No tag: effect untested."' in html


def test_build_page_effect_tag_label_says_no_effect_with_a_space(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'term(e.replace("-", " "), "Effect", e)' in html


def test_build_no_base_url_embeds_follow_up_projects_linked_to_html_pages(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), None)

    # Assert
    follow_up = embedded(out.read_text())["follow_up"]
    assert [a["id"] for a in follow_up["assumptions"]] == ["P1", "P10"]
    assert follow_up["grid"]["rows"][0]["scenario"] == "No Decision"
    assert follow_up["links"]["order"] == "report/directions.html#a-possible-order"


def test_build_base_url_links_follow_up_sources_to_the_docs(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    out = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE)

    # Assert
    links = embedded(out.read_text())["follow_up"]["links"]
    assert links["gateway"] == f"{BASE}docs/gateway/direction.md#items"


def test_build_page_follow_up_hash_shows_the_follow_up_view(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert '"#follow-up-projects": followUpLens' in html


def test_build_page_follow_up_view_goes_from_find_out_to_act(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert (
        'h("h2", {}, "Find out: which bots carry a large share of the load and whether an ", '
        'term("incentive", "Terms", "incentive"), " works")' in html
    )
    assert 'h("h2", {}, "Find out: what the scenarios rely on")' in html
    assert 'h("h2", {}, "Find out: what would change the order")' in html
    assert 'h("h2", {}, "Act: a possible order")' in html
    assert 'ask("Which bots carry a large share of the load?", "load", LOADS, "Acts on")' in html
    assert 'ask("Does an incentive make bots follow terms?", "incentive", INCENTIVES)' in html
    assert "suppose.has(i)" in html
    assert "F.gateway" not in html


def test_build_page_follow_up_view_draws_effect_bar_per_end_state_with_numbers_in_text(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert "effectBar(sols)" in html
    assert 'cell("Untested"' in html


def test_build_page_view_switch_wraps_instead_of_scrolling(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert ".seg{display:inline-flex;flex-wrap:wrap;gap:1px;" in html


def test_build_page_effort_follows_the_verb_phrase_keys(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'const EFFORT = ["add-header", "change-config", "run-service", "sign-contract"]' in html
    assert 'term(label(s.effort), "Effort", s.effort)' in html


def test_build_page_tables_scroll_both_ways_under_a_sticky_head_and_first_column(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert ".scroll{overflow:auto;max-height:" in html
    assert ".scroll thead{position:sticky;top:0;" in html
    assert ".sol td:first-child,.sol thead th:first-child{position:sticky;left:0;" in html


def test_build_real_docs_glossary_defines_every_solutions_table_column(tmp_path: Path) -> None:
    # Arrange
    docs = REAL_DOCS

    # Act
    fields = embedded(build(docs, tmp_path / "out", date(2026, 11, 1), BASE).read_text())[
        "glossary"
    ]["Fields"]

    # Assert
    assert {"potential-solution", "family", "problems", "last-checked"} <= fields.keys()


def test_build_page_column_headers_and_filter_headings_have_tooltips(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert (
        'th("Potential solution", "potential-solution"), th("Family", "family"), th("Problems", "problems")'
        in html
    )
    assert 'th("Last checked", "last-checked")' in html
    assert (
        'chips("Control", CONTROLS, "control", c => ({text: label(c), group: "Control", key: c}), "control")'
        in html
    )


def test_build_page_solution_names_are_toggletips_with_their_summary(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'const named = s => s.summary ? tt(s.title, {"data-sol": s.path}) : link(s);' in html
    assert 'h("p", {}, h("b", {}, name + ". "), text), h("a", {href}, "Read more")' in html
    assert 'h("td", {}, named(s), h("span", {class: "badge"}' in html
    assert "what it is" not in html


def test_build_page_follow_up_names_are_toggletips(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path / "docs")

    # Act
    html = build(tmp_path / "docs", tmp_path / "out", date(2026, 11, 1), BASE).read_text()

    # Assert
    assert 'h("td", {}, defined(r.scenario, "Scenarios", keyOf("Scenarios", r.scenario)))' in html
    assert 'defined(l + ". " + dirs[l].name, "Directions", l.toLowerCase())' in html
    assert (
        'const outcome = o => defined(G.Outcomes[o] ? G.Outcomes[o][0] : o, "Outcomes", o);' in html
    )
    assert 'sols.filter(s => s.effect === "untested").map(named)' in html
