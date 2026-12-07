from pathlib import Path

import pytest
from docs_tree import PRACTICES, tree

from dabgw.docs.followup import PRACTICES_FILE, data

REAL_DOCS = Path(__file__).parents[2] / "docs"


def link(path: str) -> str:
    return f"https://example.org/docs/{path}"


def test_data_practices_lists_needs_work_per_direction_and_owner(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    practices = data(tmp_path, link)["practices"]

    # Assert
    assert practices == [
        {
            "direction": "A",
            "name": "Measure first",
            "href": "https://example.org/docs/report/directions.md#a-measure-first",
            "needs_work": {"team": [], "platform": [], "vendor": [], "sector": []},
        },
        {
            "direction": "B",
            "name": "A way in for research crawlers",
            "href": "https://example.org/docs/report/directions.md#b-a-way-in-for-research-crawlers",
            "needs_work": {
                "team": ["Rate limits", "Allow-lists"],
                "platform": [],
                "vendor": [],
                "sector": ["Rate limits"],
            },
        },
    ]


@pytest.mark.parametrize("value", ["needs work", "lost", "team, SURF"])
def test_data_practices_unknown_cell_value_raises_value_error(tmp_path: Path, value: str) -> None:
    # Arrange
    tree(
        tmp_path,
        practices=PRACTICES.replace("| Allow-lists | team |", f"| Allow-lists | {value} |"),
    )

    # Act / Assert
    with pytest.raises(ValueError, match="Allow-lists"):
        data(tmp_path, link)


def test_data_practices_without_table_raises_value_error(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, practices=PRACTICES.replace("| Practice |", "Practice |"))

    # Act / Assert
    with pytest.raises(ValueError, match=PRACTICES_FILE):
        data(tmp_path, link)


def test_data_practices_column_without_direction_heading_raises_value_error(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(tmp_path, practices=PRACTICES.replace("| Practice | B |", "| Practice | Z |"))

    # Act / Assert
    with pytest.raises(ValueError, match="Z"):
        data(tmp_path, link)


def test_data_practices_direction_without_column_raises_value_error(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path, practices=PRACTICES.partition("\n| Practice | B |")[0] + "\n## Notes\n")

    # Act / Assert
    with pytest.raises(ValueError, match="no column for B"):
        data(tmp_path, link)


def test_data_practices_tables_with_different_practices_raises_value_error(
    tmp_path: Path,
) -> None:
    # Arrange
    tree(
        tmp_path,
        practices=PRACTICES.replace("| Allow-lists | team |", "| Allow lists | team |"),
    )

    # Act / Assert
    with pytest.raises(ValueError, match="different practices"):
        data(tmp_path, link)


def test_data_claims_keeps_open_and_partly_checked_rows_as_plain_text(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    claims = data(tmp_path, link)["claims"]

    # Assert
    assert claims == [
        {
            "id": "U1",
            "claim": "Cloudflare blocks GPTBot",
            "status": "Partly checked",
            "check": "See pay per crawl",
        },
        {"id": "U16", "claim": "Content of the SOO note", "status": "Open", "check": "Not public"},
    ]


def test_data_gateway_keeps_report_advice_and_on_hold_items(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    ids = [g["id"] for g in data(tmp_path, link)["gateway"]]

    # Assert
    assert ids == ["B2", "B12", "P10"]


def test_data_links_to_the_sources_through_the_link_function(tmp_path: Path) -> None:
    # Arrange
    tree(tmp_path)

    # Act
    found = data(tmp_path, link)

    # Assert
    assert found["links"] == {
        "practices": "https://example.org/docs/report/practices.md#practices-under-each-direction",
        "claims": "https://example.org/docs/research/claims.md",
        "gateway": "https://example.org/docs/gateway/direction.md#items",
        "measure": "https://example.org/docs/report/report.md#5-how-to-test-them",
        "next_step": "https://example.org/docs/gateway/direction.md#the-direction-in-one-sentence",
    }


def test_data_real_docs_has_every_direction_and_open_claims_and_items() -> None:
    # Arrange
    docs = REAL_DOCS

    # Act
    found = data(docs, link)

    # Assert
    assert [p["direction"] for p in found["practices"]] == list("ABCDEFG")
    assert found["claims"] and found["gateway"]
