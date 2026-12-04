"""Unit tests for the origin's per-item licence map."""

from datetime import UTC, datetime

from dabgw.origin.licences import render_licence_map, write_licence_map
from dabgw.spec.index import CollectionIndex, IndexItem

CC_BY = "https://creativecommons.org/licenses/by/4.0/"


def _item(path: str, licence: str | None) -> IndexItem:
    return IndexItem(
        pid="p",
        path=path,
        media_type="text/csv",
        size=1,
        sha256="0" * 64,
        licence=licence,
        modified=datetime(2026, 1, 1, tzinfo=UTC),
    )


def _index(*items: IndexItem) -> CollectionIndex:
    return CollectionIndex(provider="toy-repo", collection="c", title="C", items=list(items))


def test_render_licence_map_item_with_licence_maps_path_to_licence():
    # Arrange
    index = _index(_item("/files/c/a.csv", CC_BY))

    # Act
    text = render_licence_map([index])

    # Assert
    assert text == f'"/files/c/a.csv" "{CC_BY}";\n'


def test_render_licence_map_item_without_licence_is_left_out():
    # Arrange
    index = _index(_item("/files/c/a.csv", None))

    # Act
    text = render_licence_map([index])

    # Assert
    assert text == ""


def test_render_licence_map_licence_nginx_would_read_as_variable_is_left_out():
    # Arrange
    index = _index(_item("/files/c/a.csv", "https://example.org/$x"))

    # Act
    text = render_licence_map([index])

    # Assert
    assert text == ""


def test_write_licence_map_reads_every_index_in_the_metadata_folder(tmp_path):
    # Arrange
    metadata = tmp_path / "metadata"
    metadata.mkdir()
    for name in ("a", "b"):
        index = _index(_item(f"/files/{name}/x.csv", CC_BY))
        (metadata / f"{name}.json").write_text(index.model_dump_json())

    # Act
    write_licence_map(tmp_path)

    # Assert
    lines = (tmp_path / "licences.map").read_text().splitlines()
    assert lines == [f'"/files/a/x.csv" "{CC_BY}";', f'"/files/b/x.csv" "{CC_BY}";']
