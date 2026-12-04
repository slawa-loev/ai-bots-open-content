"""Unit tests for matching content URL patterns to paths (RFC 9309 rules)."""

import pytest

from dabgw.terms.matching import match_collection, path_matches
from dabgw.terms.models import CollectionTerms, Licence, ProviderTerms


@pytest.mark.parametrize(
    ("pattern", "path", "expected"),
    [
        ("/files/open-data/", "/files/open-data/a.csv", True),
        ("/files/open-data/", "/files/open-data", False),
        ("/files/open-data/", "/files/green-oa/a.txt", False),
        ("/files/*.csv", "/files/open-data/a.csv", True),
        ("/files/*.csv$", "/files/open-data/a.csv.bak", False),
        ("/files/*.csv", "/files/open-data/a.csv.bak", True),
        ("/a$", "/a", True),
        ("/a$", "/ab", False),
        ("/a.b", "/axb", False),
    ],
)
def test_path_matches_follows_robots_rules(pattern, path, expected):
    assert path_matches(pattern, path) is expected


def _collection(collection_id: str, url: str) -> CollectionTerms:
    return CollectionTerms(
        id=collection_id, url=url, licence=None, mirrorable=False, licences=[Licence()]
    )


@pytest.fixture
def terms():
    return ProviderTerms(
        provider="p",
        name="P",
        server="http://gateway/olp/p",
        collections=[
            _collection("all-files", "/files/"),
            _collection("open-data", "/files/open-data/"),
        ],
    )


def test_match_collection_most_specific_pattern_wins(terms):
    # Act / Assert
    assert match_collection(terms, "/files/open-data/a.csv").id == "open-data"
    assert match_collection(terms, "/files/other/a.csv").id == "all-files"


def test_match_collection_full_url_uses_its_path(terms):
    # Act / Assert
    assert match_collection(terms, "http://origin:8080/files/open-data/a.csv").id == "open-data"


def test_match_collection_no_match_returns_none(terms):
    # Act / Assert
    assert match_collection(terms, "/metadata/x.json") is None
