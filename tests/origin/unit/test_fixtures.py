"""Unit tests for the fixture builder that fills the toy origin."""

import hashlib
from datetime import UTC, datetime
from pathlib import Path

import pytest

from dabgw.origin.fixtures import build_fixtures, item_content, load_spec
from dabgw.origin.models import CollectionSpec, FixtureSpec
from dabgw.spec.index import CollectionIndex

REPO_ROOT = Path(__file__).resolve().parents[3]
CC_BY = "https://creativecommons.org/licenses/by/4.0/"


@pytest.fixture
def build_spec():
    def _build(*collections: CollectionSpec) -> FixtureSpec:
        return FixtureSpec(
            provider="toy-repo",
            pid_prefix="doi:10.5072/FK2/",
            modified=datetime(2026, 10, 1, tzinfo=UTC),
            collections=list(collections),
        )

    return _build


@pytest.fixture
def build_collection():
    def _build(
        collection_id: str = "open-data", *, licence: str | None = CC_BY, items: int = 3
    ) -> CollectionSpec:
        return CollectionSpec(
            id=collection_id,
            title=f"Title of {collection_id}",
            licence=licence,
            items=items,
            item_size=256,
            media_type="text/csv",
            extension="csv",
        )

    return _build


def test_item_content_same_id_returns_same_bytes():
    # Arrange / Act
    first = item_content("open-data-0001", 512)
    second = item_content("open-data-0001", 512)

    # Assert
    assert first == second


def test_item_content_returns_requested_size():
    # Act
    content = item_content("open-data-0001", 1000)

    # Assert
    assert len(content) == 1000


def test_item_content_different_ids_return_different_bytes():
    # Act
    first = item_content("open-data-0001", 512)
    second = item_content("open-data-0002", 512)

    # Assert
    assert first != second


def test_build_fixtures_writes_one_file_per_item(tmp_path, build_spec, build_collection):
    # Arrange
    spec = build_spec(build_collection(items=4))

    # Act
    build_fixtures(spec, tmp_path)

    # Assert
    files = sorted(p.name for p in (tmp_path / "files" / "open-data").iterdir())
    assert files == [f"open-data-000{i}.csv" for i in range(1, 5)]


def test_build_fixtures_index_checksum_matches_file(tmp_path, build_spec, build_collection):
    # Arrange
    spec = build_spec(build_collection())

    # Act
    [index] = build_fixtures(spec, tmp_path)

    # Assert
    for item in index.items:
        data = (tmp_path / item.path.lstrip("/")).read_bytes()
        assert item.sha256 == hashlib.sha256(data).hexdigest()
        assert item.size == len(data)


def test_build_fixtures_writes_index_json_per_collection(tmp_path, build_spec, build_collection):
    # Arrange
    spec = build_spec(build_collection("open-data"), build_collection("green-oa", licence=None))

    # Act
    indexes = build_fixtures(spec, tmp_path)

    # Assert
    for index in indexes:
        path = tmp_path / "metadata" / f"{index.collection}.json"
        assert CollectionIndex.model_validate_json(path.read_text()) == index


def test_build_fixtures_items_carry_pid_and_collection_licence(
    tmp_path, build_spec, build_collection
):
    # Arrange
    spec = build_spec(build_collection("open-data"), build_collection("green-oa", licence=None))

    # Act
    open_data, green_oa = build_fixtures(spec, tmp_path)

    # Assert
    assert open_data.items[0].pid == "doi:10.5072/FK2/OPEN-DATA-0001"
    assert {item.licence for item in open_data.items} == {CC_BY}
    assert {item.licence for item in green_oa.items} == {None}


def test_build_fixtures_item_licence_overrides_the_collections(
    tmp_path, build_spec, build_collection
):
    # Arrange
    collection = build_collection(items=3).model_copy(update={"item_licences": {2: "urn:own"}})

    # Act
    [index] = build_fixtures(build_spec(collection), tmp_path)

    # Assert
    assert [item.licence for item in index.items] == [CC_BY, "urn:own", CC_BY]


def test_load_spec_reads_committed_fixture_file():
    # Act
    spec = load_spec(REPO_ROOT / "fixtures" / "collections.yaml")

    # Assert
    assert {c.id for c in spec.collections} == {"open-data", "green-oa"}
    [open_data] = [c for c in spec.collections if c.id == "open-data"]
    assert open_data.item_licences == {38: "https://creativecommons.org/licenses/by-nc/4.0/"}
