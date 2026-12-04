"""Unit tests for the crawler signals rendered from the terms (robots.txt, tdmrep.json)."""

import json
from pathlib import Path

import pytest

from dabgw.terms.models import CollectionTerms, Licence, Payment, ProviderTerms, Scope
from dabgw.terms.registry import load_terms
from dabgw.terms.signals import (
    collection_signals,
    effective_usages,
    main,
    render_robots,
    render_tdmrep,
    site_signals,
)

ROOT = Path(__file__).parents[3]
RSL_URL = "http://gateway:8000/rsl/p.xml"
CC0 = "https://creativecommons.org/publicdomain/zero/1.0/"


def _collection(cid: str, *licences: Licence) -> CollectionTerms:
    return CollectionTerms(id=cid, url=f"/files/{cid}/", licence=None, mirrorable=False,
                           licences=list(licences))  # fmt: skip


def _terms(*collections: CollectionTerms) -> ProviderTerms:
    return ProviderTerms(provider="p", name="P", server="http://gateway:8000/olp/p",
                         collections=list(collections))  # fmt: skip


OPEN = Licence(permits=Scope(usage=["all"]), payment=Payment(type="free"))
NO_TRAINING = Licence(
    permits=Scope(usage=["search", "ai-index", "ai-input"]),
    prohibits=Scope(usage=["ai-train"]),
    payment=Payment(type="free"),
)


@pytest.mark.parametrize(
    ("licence", "expected"),
    [
        (Licence(permits=Scope(usage=["all"])), {"search", "ai-train", "ai-input", "ai-index"}),
        (Licence(permits=Scope(usage=["ai-all"])), {"ai-train", "ai-input", "ai-index"}),
        (Licence(), {"search", "ai-train", "ai-input", "ai-index"}),
        (Licence(prohibits=Scope(usage=["ai-all"])), {"search"}),
        (NO_TRAINING, {"search", "ai-index", "ai-input"}),
    ],
)
def test_effective_usages_expands_groups_and_prohibits_win(licence, expected):
    # Act / Assert
    assert effective_usages(licence) == expected


def test_collection_signals_prohibited_training_is_no():
    # Act
    signals = collection_signals(_collection("c", NO_TRAINING))

    # Assert
    assert signals == {"search": True, "ai-input": True, "ai-train": False}


@pytest.mark.parametrize(
    "conditional",
    [
        Licence(permits=Scope(usage=["all"]), payment=Payment(type="subscription")),
        Licence(permits=Scope(usage=["all"], user=["non-commercial"])),
        Licence(permits=Scope(usage=["all"], geo=["NL"])),
        Licence(permits=Scope(usage=["all"]), prohibits=Scope(user=["commercial"])),
    ],
)
def test_collection_signals_paid_or_restricted_licence_gives_no(conditional):
    # Act
    signals = collection_signals(_collection("c", conditional))

    # Assert: a signal says what any bot may do without a deal
    assert signals == {"search": False, "ai-input": False, "ai-train": False}


def test_collection_signals_any_no_cost_licence_that_permits_gives_yes():
    # Arrange
    paid = Licence(permits=Scope(usage=["all"]), payment=Payment(type="purchase"))
    attribution = Licence(permits=Scope(usage=["search"]), payment=Payment(type="attribution"))

    # Act
    signals = collection_signals(_collection("c", paid, attribution))

    # Assert
    assert signals == {"search": True, "ai-input": False, "ai-train": False}


def test_site_signals_keep_only_values_all_collections_share():
    # Act
    signals = site_signals(_terms(_collection("a", OPEN), _collection("b", NO_TRAINING)))

    # Assert
    assert signals == {"search": True, "ai-input": True}


def test_render_robots_puts_signals_in_the_catch_all_group():
    # Arrange
    terms = _terms(_collection("a", OPEN), _collection("b", NO_TRAINING))

    # Act
    lines = render_robots(terms, rsl_url=RSL_URL).splitlines()

    # Assert
    group = lines[lines.index("User-agent: *") :]
    assert f"License: {RSL_URL}" in lines[: lines.index("User-agent: *")]
    assert group == [
        "User-agent: *",
        "Content-Signal: search=yes, ai-input=yes",
        "Content-Usage: /files/a/ train-ai=y, ai-use=y, search=y",
        "Content-Usage: /files/b/ train-ai=n, ai-use=y, search=y",
        "Allow: /",
    ]


def test_render_robots_without_shared_signals_has_no_content_signal_line():
    # Arrange
    closed = Licence(prohibits=Scope(usage=["all"]))

    # Act
    text = render_robots(_terms(_collection("a", OPEN), _collection("b", closed)), rsl_url=RSL_URL)

    # Assert
    assert not [line for line in text.splitlines() if line.startswith("Content-Signal:")]


def test_render_tdmrep_reserves_unless_a_no_cost_licence_permits_everything():
    # Act
    rules = json.loads(render_tdmrep(_terms(_collection("a", OPEN), _collection("b", NO_TRAINING))))

    # Assert
    assert rules == [
        {"location": "/files/a/", "tdm-reservation": 0},
        {"location": "/files/b/", "tdm-reservation": 1},
    ]


def test_render_tdmrep_lists_the_most_specific_location_first():
    # Arrange: TDMRep uses the first matching rule
    outer = _collection("a", OPEN)
    inner = CollectionTerms(id="b", url="/files/a/b/", licence=CC0, mirrorable=True,
                            licences=[NO_TRAINING])  # fmt: skip

    # Act
    rules = json.loads(render_tdmrep(_terms(outer, inner)))

    # Assert
    assert [rule["location"] for rule in rules] == ["/files/a/b/", "/files/a/"]


def test_main_writes_both_files(tmp_path):
    # Act
    main([str(ROOT / "fixtures" / "terms" / "toy-repo.yaml"), str(tmp_path), "--rsl-url", RSL_URL])

    # Assert
    assert (tmp_path / "robots.txt").read_text().startswith("#")
    assert json.loads((tmp_path / "tdmrep.json").read_text())


@pytest.mark.parametrize(
    ("name", "render"),
    [
        ("robots.txt", lambda t: render_robots(t, rsl_url="http://gateway:8000/rsl/toy-repo.xml")),
        ("tdmrep.json", render_tdmrep),
    ],
)
def test_checked_in_signal_files_match_the_fixture_terms(name, render):
    # Arrange: the origin serves these files; `just signals` writes them
    terms = load_terms(ROOT / "fixtures" / "terms" / "toy-repo.yaml")

    # Act / Assert
    assert (ROOT / "edge" / "origin" / name).read_text() == render(terms), "run `just signals`"
