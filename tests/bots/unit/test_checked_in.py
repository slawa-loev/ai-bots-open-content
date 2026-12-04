"""Unit tests for the crawler's parsing helpers."""

import pytest

from dabgw.bots.checked_in import (
    CrawlError,
    channel_file_url,
    channel_manifest_url,
    directory_entry,
    licence_url,
    pick_content,
)
from dabgw.spec.directory import Directory, DirectoryEntry
from dabgw.spec.rsl import RslContent, RslDocument
from dabgw.terms.models import Alternate, Licence


def test_licence_url_reads_first_license_line_case_insensitive():
    # Arrange
    robots = "# hi\nuser-agent: *\nlicense: /rsl/a.xml\nLicense: /rsl/b.xml\n"

    # Act / Assert
    assert licence_url(robots, base="http://origin:8080/robots.txt") == (
        "http://origin:8080/rsl/a.xml"
    )


def test_licence_url_without_license_line_raises():
    # Act / Assert
    with pytest.raises(CrawlError, match="License"):
        licence_url("User-agent: *\nAllow: /\n", base="http://origin/robots.txt")


@pytest.fixture
def document():
    return RslDocument(
        contents=[
            RslContent(url="/files/", server="http://s/olp/p", licences=[Licence()]),
            RslContent(url="/files/open-data/", server="http://s/olp/p", licences=[Licence()]),
            RslContent(url="/files/no-server/", server=None, licences=[Licence()]),
        ]
    )


def test_pick_content_most_specific_match_wins(document):
    # Act
    content, server = pick_content(document, "/files/open-data/a.csv")

    # Assert
    assert content.url == "/files/open-data/"
    assert server == "http://s/olp/p"


def test_pick_content_no_match_raises(document):
    # Act / Assert
    with pytest.raises(CrawlError, match="no RSL content"):
        pick_content(document, "/metadata/x.json")


def test_pick_content_without_licence_server_raises(document):
    # Act / Assert
    with pytest.raises(CrawlError, match="licence server"):
        pick_content(document, "/files/no-server/a.txt")


def test_channel_manifest_url_picks_first_json_alternate():
    # Arrange
    content = RslContent(
        url="/files/open-data/",
        server="http://s/olp/p",
        licences=[Licence()],
        alternates=[
            Alternate(url="http://mirror/open-data.torrent", type="application/x-bittorrent"),
            Alternate(
                url="http://bulk:8000/toy-repo/open-data/manifest.json", type="application/json"
            ),
            Alternate(url="http://other/manifest.json", type="application/json"),
        ],
    )

    # Act / Assert
    assert channel_manifest_url(content) == "http://bulk:8000/toy-repo/open-data/manifest.json"


def test_channel_manifest_url_without_json_alternate_is_none():
    # Act / Assert
    assert (
        channel_manifest_url(RslContent(url="/files/green-oa/", server=None, licences=[])) is None
    )


def test_channel_file_url_puts_provider_before_item_path():
    # Act
    url = channel_file_url(
        "http://bulk:8000/toy-repo/open-data/manifest.json", "toy-repo", "/files/open-data/a.csv"
    )

    # Assert
    assert url == "http://bulk:8000/toy-repo/files/open-data/a.csv"


def _entry(provider: str, collection: str) -> DirectoryEntry:
    return DirectoryEntry(
        provider=provider,
        collection=collection,
        licence=None,
        mirrorable=False,
        rsl_url=f"http://gateway/rsl/{provider}.xml",
        licence_server="http://gateway/olp",
        metadata_url=None,
        access=[],
    )


def test_directory_entry_matches_rsl_document_and_collection():
    # Arrange: two providers with a collection of the same name
    directory = Directory(channels=[], collections=[_entry("a", "data"), _entry("b", "data")])

    # Act
    entry = directory_entry(directory, "http://gateway/rsl/b.xml", "data")

    # Assert
    assert entry.provider == "b"


def test_directory_entry_unknown_collection_raises():
    # Arrange
    directory = Directory(channels=[], collections=[_entry("a", "data")])

    # Act / Assert
    with pytest.raises(CrawlError, match="does not list other"):
        directory_entry(directory, "http://gateway/rsl/a.xml", "other")
