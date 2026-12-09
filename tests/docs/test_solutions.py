from datetime import date
from pathlib import Path

from docs_tree import BODY, FRONT, README, SOLUTION, tree

from dabgw.docs.solutions import ORGS, TERMS, check, glossary, load, problem_groups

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
    assert (s.control, s.effort, s.step, s.side_effects) == (
        "host",
        "change-config",
        "built",
        "low",
    )
    assert (s.effect, s.acts_on, s.openness) == ("stated", ["naive"], {"service": "restricts"})
    assert s.outcomes == ["shared-defence"]


def test_load_summary_returns_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    [s] = load(tmp_path)

    # Assert
    assert s.summary == "Limits requests per client."


def test_check_solution_without_summary_reports_it_missing(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("summary: Limits requests per client.\n", ""))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:1: summary: missing"]


def test_check_summary_of_two_sentences_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(
        tmp_path, front=FRONT.replace("Limits requests per client.", "Limits requests. Per client.")
    )

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:10: summary: must be one sentence that ends in a full stop"]


def test_check_summary_without_full_stop_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("Limits requests per client.", "Limits requests"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:10: summary: must be one sentence that ends in a full stop"]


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


def test_check_old_effort_key_reports_field(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("effort: change-config", "effort: config"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        f"{SOLUTION}:3: effort: 'config' is not one of "
        "add-header, change-config, run-service, sign-contract"
    ]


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
    body = BODY.replace("| Followed by bots | Not applicable |", "| Followed by bots | No |")
    tree(tmp_path, front=FRONT.replace("step: built", "step: used-by-hosts"), body=body)

    # Act
    errors = check(tmp_path)

    # Assert
    assert len(errors) == 1
    assert errors[0].startswith(f"{SOLUTION}:4: step: used-by-hosts")


def test_check_step_works_reports_it_is_not_a_step(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("step: built", "step: works"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        f"{SOLUTION}:4: step: 'works' is not one of "
        "specified, built, used-by-hosts, followed-by-bots, none"
    ]


def test_check_step_honoured_by_bots_reports_it_is_not_a_step(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("step: built", "step: honoured-by-bots"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        f"{SOLUTION}:4: step: 'honoured-by-bots' is not one of "
        "specified, built, used-by-hosts, followed-by-bots, none"
    ]


def test_check_missing_effect_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("effect: stated\n", ""))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:1: effect: missing"]


def test_check_unknown_effect_reports_field(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("effect: stated", "effect: great"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        f"{SOLUTION}:6: effect: 'great' is not one of untested, stated, shown, no-effect"
    ]


def test_check_missing_acts_on_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("acts_on: [naive]\n", ""))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:1: acts_on: missing"]


def test_check_empty_acts_on_returns_no_errors(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("[naive]", "[]"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_acts_on_several_groups_returns_no_errors(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("[naive]", "[polite, disguised, people]"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_needs_bots_without_polite_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("control: host", "control: needs-bots"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:7: acts_on: control is needs-bots, so it must include polite"]


def test_check_needs_bots_with_polite_returns_no_errors(tmp_path: Path) -> None:
    # Arrange
    front = FRONT.replace("control: host", "control: needs-bots").replace("[naive]", "[polite]")
    tree(tmp_path, front=front)

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_acts_on_unknown_group_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("[naive]", "[naive, robots]"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        f"{SOLUTION}:7: acts_on: 'robots' is not one of polite, naive, disguised, people"
    ]


def test_check_acts_on_plain_string_reports_it_is_not_a_list(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("[naive]", "naive"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:7: acts_on: 'naive' is not a list"]


def test_check_missing_openness_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("openness: {service: restricts}\n", ""))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:1: openness: missing"]


def test_check_empty_openness_returns_no_errors(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("{service: restricts}", "{}"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_openness_unknown_kind_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("{service: restricts}", "{service: restricts, layer: adds}"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        f"{SOLUTION}:8: openness: 'layer' is not one of rights, availability, service"
    ]


def test_check_openness_unknown_direction_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("{service: restricts}", "{service: limits}"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        f"{SOLUTION}:8: openness: service: 'limits' is not one of restricts, adds, shifts"
    ]


def test_check_openness_list_reports_it_is_not_a_mapping(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("{service: restricts}", "[service]"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:8: openness: ['service'] is not a mapping of kind to direction"]


def test_check_openness_direction_without_glossary_entry_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, readme=README.replace("- **Restricts.** Narrows it.\n", ""))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:8: openness: service: 'restricts' has no glossary entry"]


def test_check_openness_kind_without_glossary_entry_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(
        tmp_path, readme=README.replace("- **Service.** How the repository answers requests.\n", "")
    )

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:8: openness: 'service' has no glossary entry"]


def test_check_missing_outcomes_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("outcomes: [shared-defence]\n", ""))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:1: outcomes: missing"]


def test_check_empty_outcomes_returns_no_errors(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("[shared-defence]", "[]"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_outcomes_unknown_name_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("[shared-defence]", "[shared-defence, outcome-4]"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        f"{SOLUTION}:9: outcomes: 'outcome-4' is not one of fortress, vendor-rules, legal-rules, "
        "sector-front-door, shared-defence, selective-supply, open-at-own-cost"
    ]


def test_check_outcome_without_glossary_entry_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("[shared-defence]", "[legal-rules]"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:9: outcomes: 'legal-rules' has no glossary entry"]


def test_check_old_effect_value_reports_field(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("effect: stated", "effect: measured"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        f"{SOLUTION}:6: effect: 'measured' is not one of untested, stated, shown, no-effect"
    ]


def test_check_effect_without_glossary_entry_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, readme=README.replace("- **Stated.** A written source says it helped.\n", ""))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:6: effect: 'stated' has no glossary entry"]


def test_check_acts_on_group_without_glossary_entry_reports_it(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, readme=README.replace("- **Naive.** Bots that break the rules openly.\n", ""))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:7: acts_on: 'naive' has no glossary entry"]


def test_check_unknown_problem_anchor_reports_line(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, body=BODY.replace("#load", "#nothing"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [f"{SOLUTION}:18: problem 'nothing' is not in problems.md"]


def test_check_tool_with_control_and_effort_returns_no_errors(tmp_path: Path) -> None:
    # Arrange
    front = "---\nkind: tool\ncontrol: host\neffort: run-service\n---\n"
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
        "Adoption",
        "Fields",
        "Control",
        "Effort",
        "Side effects",
        "Effect",
        "Acts on",
        "Openness",
        "Direction",
        "Outcomes",
        "Scenarios",
        "Directions",
        ORGS,
        TERMS,
    ]
    assert g["Problems"]["load"] == (
        "Load",
        "The service slows down. It falls over, see cost.",
        "research/problems.md#load",
    )
    assert g["Adoption"]["used-by-hosts"] == (
        "Used by hosts",
        "Sites run it.",
        "research/README.md#the-adoption-ladder",
    )
    assert g["Adoption"]["none"] == ("None", "No row reached.", "research/README.md#adoption")
    assert g["Control"]["needs-bots"] == ("Needs bots", "Bots too.", "research/README.md#control")
    assert g["Effect"]["untested"] == (
        "Untested",
        "Nothing in writing.",
        "research/README.md#effect",
    )
    assert g["Acts on"]["naive"] == (
        "Naive",
        "Bots that break the rules openly.",
        "research/README.md#acts-on",
    )


def test_glossary_outcome_links_to_its_heading_in_outcomes_doc(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    g = glossary(tmp_path)

    # Assert
    assert g["Outcomes"]["shared-defence"][2] == "report/outcomes.md#shared-defence"


def test_glossary_report_scenarios_returns_first_two_sentences_and_link(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    g = glossary(tmp_path)

    # Assert
    assert g["Scenarios"] == {
        "no-decision": (
            "No Decision",
            "Repositories continue as now. Some run defences.",
            "report/report.md#the-scenarios",
        ),
        "stay-open": (
            "Stay Open",
            "The group's scenario A. Repositories stay open.",
            "report/report.md#the-scenarios",
        ),
    }


def test_glossary_directions_returns_letter_name_first_sentence_and_link(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    g = glossary(tmp_path)

    # Assert
    assert g["Directions"] == {
        "a": (
            "direction A",
            "Measure first. Count the bots at a few repositories.",
            "report/directions.md#a-measure-first",
        ),
        "b": (
            "direction B",
            "A way in for research crawlers.",
            "report/directions.md#b-a-way-in-for-research-crawlers",
        ),
    }


def test_glossary_organisations_link_to_glossary_page(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    g = glossary(tmp_path)

    # Assert
    assert g[ORGS]["ukb"] == (
        "UKB",
        "The Dutch university libraries and the KB.",
        "glossary.md#organisations-services-and-abbreviations",
    )


def test_glossary_terms_section_returns_terms_group_linked_to_glossary_page(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    g = glossary(tmp_path)

    # Assert
    assert g[TERMS]["incentive"] == (
        "incentive",
        "A reason for bots to follow terms.",
        "glossary.md#terms",
    )


def test_glossary_real_docs_holds_five_scenarios_and_seven_directions() -> None:
    # Arrange
    root = REAL_DOCS

    # Act
    g = glossary(root)

    # Assert
    assert len(g["Scenarios"]) == 5
    assert list(g["Directions"]) == list("abcdefg")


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
    assert s.not_applicable == ["followed-by-bots"]


def test_check_step_skips_not_applicable_row_between_reached_rows(tmp_path: Path) -> None:
    # Arrange
    body = (
        BODY.replace("| Built | Yes: nginx |", "| Built | Yes |")
        .replace("| Used by hosts | Not found |", "| Used by hosts | Not applicable |")
        .replace("| Followed by bots | Not applicable |", "| Followed by bots | Yes |")
    )
    tree(tmp_path, front=FRONT.replace("step: built", "step: followed-by-bots"), body=body)

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == []


def test_check_step_on_not_applicable_row_reports_inconsistency(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, front=FRONT.replace("step: built", "step: followed-by-bots"))

    # Act
    errors = check(tmp_path)

    # Assert
    assert errors == [
        f"{SOLUTION}:4: step: followed-by-bots is not applicable in the Adoption table"
    ]


def test_glossary_group_heading_with_text_returns_it_as_group_term(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    g = glossary(tmp_path)

    # Assert
    assert g["Problem groups"] == {
        "shared-problems": (
            "Shared problems",
            "More than one party has them.",
            "research/problems.md#shared-problems",
        )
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
