"""Unit tests for the bulk channel's snapshot model and change detection."""

from datetime import UTC, datetime

import pytest

from dabgw.bulk.domain import Manifest, diff_items, is_mirrorable_item, render_redirect_map
from dabgw.spec.index import IndexItem

CC_BY = "https://creativecommons.org/licenses/by/4.0/"


def _item(name: str, sha: str, licence: str | None = CC_BY) -> IndexItem:
    return IndexItem(
        pid=f"pid:{name}",
        path=f"/files/c/{name}",
        media_type="text/csv",
        size=1,
        sha256=sha,
        licence=licence,
        modified=datetime(2026, 1, 1, tzinfo=UTC),
    )


def test_diff_items_first_harvest_creates_every_item_in_path_order():
    # Act
    changes = diff_items([], [_item("b", "2"), _item("a", "1")])

    # Assert
    assert changes == [("create", "/files/c/a", "1"), ("create", "/files/c/b", "2")]


def test_diff_items_reports_updates_and_deletes_and_skips_unchanged():
    # Arrange
    old = [_item("a", "1"), _item("b", "2"), _item("c", "3")]
    new = [_item("a", "1"), _item("b", "22"), _item("d", "4")]

    # Act
    changes = diff_items(old, new)

    # Assert
    assert changes == [
        ("update", "/files/c/b", "22"),
        ("delete", "/files/c/c", None),
        ("create", "/files/c/d", "4"),
    ]


@pytest.mark.parametrize(
    ("licence", "expected"),
    [
        (CC_BY, True),
        ("https://creativecommons.org/publicdomain/zero/1.0/", True),
        ("https://creativecommons.org/licenses/by-nc/4.0/", False),
        (None, False),
    ],
)
def test_is_mirrorable_item_needs_an_open_licence_on_the_item(licence, expected):
    assert is_mirrorable_item(_item("a", "1", licence)) is expected


def _manifest(*paths: str, provider: str = "toy-repo") -> Manifest:
    items = [_item("x", "1").model_copy(update={"path": path}) for path in paths]
    return Manifest(
        provider=provider,
        collection="c",
        channel="surf",
        origin="http://origin:8080",
        licence=CC_BY,
        harvested_at=datetime(2026, 1, 1, tzinfo=UTC),
        last_seq=1,
        items=items,
    )


def test_render_redirect_map_maps_origin_path_to_channel_copy():
    # Arrange
    manifests = [_manifest("/files/c/a.csv"), _manifest("/files/d/b.csv", provider="other")]

    # Act
    text = render_redirect_map(manifests, "http://bulk:8000")

    # Assert
    assert text == (
        '"/files/c/a.csv" "http://bulk:8000/toy-repo/files/c/a.csv";\n'
        '"/files/d/b.csv" "http://bulk:8000/other/files/d/b.csv";\n'
    )


def test_render_redirect_map_quote_and_backslash_are_escaped():
    # Act
    text = render_redirect_map([_manifest('/files/a"b\\c;{d} e.csv')], "http://bulk:8000")

    # Assert
    assert text == (
        '"/files/a\\"b\\\\c;{d} e.csv" "http://bulk:8000/toy-repo/files/a\\"b\\\\c;{d} e.csv";\n'
    )


@pytest.mark.parametrize(
    "path", ["/files/$uri.csv", "/files/a\nb.csv", "/files/a\x7f.csv", "files/a.csv"]
)
def test_render_redirect_map_path_nginx_cannot_carry_is_left_out(path):
    # Act
    text = render_redirect_map([_manifest(path, "/files/ok.csv")], "http://bulk:8000")

    # Assert
    assert text == '"/files/ok.csv" "http://bulk:8000/toy-repo/files/ok.csv";\n'


def test_render_redirect_map_no_manifests_is_empty():
    # Act / Assert
    assert render_redirect_map([], "http://bulk:8000") == ""
