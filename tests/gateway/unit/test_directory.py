"""Unit tests for the channel directory."""

from pathlib import Path

import pytest

from dabgw.gateway.domain.directory import build_directory, channel_serves, load_channels
from dabgw.spec.directory import Channel
from dabgw.terms.registry import load_terms

FIXTURES = Path(__file__).parents[3] / "fixtures"
SURF = Channel(
    id="surf",
    name="SURF bulk channel",
    operator="SURF",
    base_url="http://bulk:8000",
    audience="urn:dabgw:network:surf",
)


@pytest.fixture
def terms():
    return load_terms(FIXTURES / "terms" / "toy-repo.yaml")


def test_build_directory_lists_every_collection_with_origin_and_terms(terms):
    # Act
    directory = build_directory([terms], [SURF], gateway_url="http://gateway:8000")

    # Assert
    entry = {e.collection: e for e in directory.collections}["open-data"]
    assert entry.provider == "toy-repo"
    assert entry.licence == "https://creativecommons.org/licenses/by/4.0/"
    assert entry.rsl_url == "http://gateway:8000/rsl/toy-repo.xml"
    assert entry.licence_server == "http://gateway:8000/olp/toy-repo"
    assert entry.metadata_url == "http://origin:8080/metadata/open-data.json"


def test_build_directory_mirrorable_collection_is_offered_by_the_channel(terms):
    # Act
    directory = build_directory([terms], [SURF], gateway_url="http://gateway:8000")

    # Assert
    entry = {e.collection: e for e in directory.collections}["open-data"]
    assert [(a.kind, a.channel, a.url) for a in entry.access] == [
        ("origin", None, "http://origin:8080/files/open-data/"),
        ("channel", "surf", "http://bulk:8000/toy-repo/open-data/manifest.json"),
    ]


def test_build_directory_picks_the_channel_whose_base_url_matches(terms):
    # Arrange
    other = SURF.model_copy(update={"id": "other", "base_url": "http://other:8000"})

    # Act
    directory = build_directory([terms], [other, SURF], gateway_url="http://gateway:8000")

    # Assert
    entry = {e.collection: e for e in directory.collections}["open-data"]
    assert [a.channel for a in entry.access] == [None, "surf"]


def test_build_directory_green_oa_is_origin_only(terms):
    # Act
    directory = build_directory([terms], [SURF], gateway_url="http://gateway:8000")

    # Assert
    entry = {e.collection: e for e in directory.collections}["green-oa"]
    assert entry.mirrorable is False
    assert [a.kind for a in entry.access] == ["origin"]


def test_build_directory_alternate_on_no_known_channel_is_listed_as_alternate(terms):
    # Act: no channels configured
    directory = build_directory([terms], [], gateway_url="http://gateway:8000")

    # Assert
    entry = {e.collection: e for e in directory.collections}["open-data"]
    assert [(a.kind, a.channel) for a in entry.access] == [("origin", None), ("alternate", None)]


def test_build_directory_without_origin_gives_no_origin_access(terms):
    # Arrange
    no_origin = terms.model_copy(update={"origin": None})

    # Act
    directory = build_directory([no_origin], [SURF], gateway_url="http://gateway:8000")

    # Assert
    entry = directory.collections[0]
    assert entry.metadata_url is None
    assert "origin" not in [a.kind for a in entry.access]


def test_build_directory_carries_channels(terms):
    # Act
    directory = build_directory([terms], [SURF], gateway_url="http://gateway:8000")

    # Assert
    assert directory.channels == [SURF]


def test_load_channels_fixture_has_the_surf_channel():
    # Act / Assert
    assert load_channels(FIXTURES / "channels.yaml") == [SURF]


def test_build_directory_lists_giveback_offers_and_where_to_commit(terms):
    # Act
    directory = build_directory([terms], [SURF], gateway_url="http://gateway:8000/")

    # Assert
    entries = {e.collection: e for e in directory.collections}
    [offer] = entries["open-data"].giveback
    assert (offer.id, offer.kind) == ("curation-fund", "contribution")
    assert entries["open-data"].giveback_url == (
        "http://gateway:8000/giveback/toy-repo/commitments"
    )
    assert (entries["green-oa"].giveback, entries["green-oa"].giveback_url) == ([], None)


@pytest.mark.parametrize(
    ("channel", "collection", "expected"),
    [("surf", "open-data", True), ("surf", "green-oa", False), ("other", "open-data", False)],
)
def test_channel_serves_only_collections_it_holds_an_alternate_for(
    terms, channel, collection, expected
):
    # Arrange
    directory = build_directory([terms], [SURF], gateway_url="http://gateway:8000")

    # Act
    result = channel_serves(directory, channel, "toy-repo", collection)

    # Assert
    assert result is expected
