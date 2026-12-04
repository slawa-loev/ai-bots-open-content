"""Unit tests for provider terms and the terms registry."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from dabgw.terms.models import CollectionTerms, Licence, ProviderTerms, Scope
from dabgw.terms.registry import (
    TermsRegistry,
    changed_collections,
    load_terms,
    parse_terms,
    terms_version,
)

FIXTURE_TERMS = Path(__file__).parents[3] / "fixtures" / "terms"


def _terms(**overrides) -> ProviderTerms:
    fields = {
        "provider": "p",
        "name": "P",
        "server": "http://gateway:8000",
        "collections": [
            CollectionTerms(
                id="c",
                url="/files/c/",
                licence="https://creativecommons.org/publicdomain/zero/1.0/",
                mirrorable=True,
                licences=[Licence(permits=Scope(usage=["all"]))],
            )
        ],
    }
    fields.update(overrides)
    return ProviderTerms(**fields)


def test_load_terms_fixture_has_generated_and_real_data_collections():
    # Act
    terms = load_terms(FIXTURE_TERMS / "toy-repo.yaml")

    # Assert
    assert [c.id for c in terms.collections] == ["open-data", "green-oa", "dvnl-cc0", "dvnl-cc-by"]
    assert terms.collection("green-oa").licences[0].prohibits.usage == ["ai-train"]


def test_scope_tokens_are_sorted_and_unique():
    # Act
    scope = Scope(usage=["search", "ai-index", "search"])

    # Assert
    assert scope.usage == ["ai-index", "search"]


def test_scope_unknown_usage_token_raises():
    # Act / Assert
    with pytest.raises(ValidationError):
        Scope(usage=["ai-everything"])


def test_collection_mirrorable_without_open_licence_raises():
    # Act / Assert
    with pytest.raises(ValidationError, match="mirrorable"):
        CollectionTerms(
            id="c", url="/files/c/", licence=None, mirrorable=True, licences=[Licence()]
        )


def test_collection_without_licences_raises():
    # Act / Assert
    with pytest.raises(ValidationError):
        CollectionTerms(id="c", url="/files/c/", licence=None, mirrorable=False, licences=[])


def test_collection_lookup_unknown_id_raises_key_error():
    # Act / Assert
    with pytest.raises(KeyError):
        _terms().collection("nope")


def test_terms_version_changes_when_terms_change():
    # Arrange
    before = _terms()
    after = _terms(name="P renamed")

    # Act / Assert
    assert terms_version(before) == terms_version(_terms())
    assert terms_version(before) != terms_version(after)
    assert terms_version(before).startswith("sha256:")


def test_registry_loads_every_yaml_file_by_provider_id():
    # Act
    registry = TermsRegistry.from_directory(FIXTURE_TERMS)

    # Assert
    assert registry.providers() == ["toy-repo"]
    assert registry.get("toy-repo").name == "Toy Repository"


def test_registry_unknown_provider_raises_key_error():
    # Arrange
    registry = TermsRegistry([_terms()])

    # Act / Assert
    with pytest.raises(KeyError):
        registry.get("nope")


def test_registry_duplicate_provider_raises():
    # Act / Assert
    with pytest.raises(ValueError, match="duplicate"):
        TermsRegistry([_terms(), _terms()])


def test_collection_alternate_without_mirrorable_raises():
    # Act / Assert: a collection the channel may not copy cannot have a mirror
    with pytest.raises(ValidationError, match="alternate"):
        CollectionTerms(
            id="c",
            url="/files/c/",
            licence=None,
            mirrorable=False,
            licences=[Licence(permits=Scope(usage=["search"]))],
            alternates=[{"url": "http://bulk:8000/p/c/manifest.json"}],
        )


def test_load_terms_fixture_mirrors_open_data_only():
    # Act
    terms = load_terms(FIXTURE_TERMS / "toy-repo.yaml")

    # Assert
    assert terms.origin == "http://origin:8080"
    assert [a.url for a in terms.collection("open-data").alternates] == [
        "http://bulk:8000/toy-repo/open-data/manifest.json"
    ]
    assert terms.collection("green-oa").alternates == []


def test_load_terms_fixture_has_different_giveback_per_collection():
    # Act
    terms = load_terms(FIXTURE_TERMS / "toy-repo.yaml")

    # Assert
    open_data = terms.collection("open-data").offer("curation-fund")
    assert open_data.kind == "contribution"
    assert terms.collection("dvnl-cc-by").offer("share-back").kind == "in-kind"
    assert terms.collection("green-oa").giveback == []


def test_collection_offer_unknown_id_raises_key_error():
    # Act / Assert
    with pytest.raises(KeyError):
        _terms().collections[0].offer("nothing")


def test_collection_duplicate_giveback_ids_raise():
    # Act / Assert
    offer = {"id": "o", "kind": "fee", "description": "d"}
    with pytest.raises(ValidationError, match="unique"):
        CollectionTerms(
            id="c",
            url="/files/c/",
            licence=None,
            mirrorable=False,
            licences=[Licence(permits=Scope(usage=["search"]))],
            giveback=[offer, offer],
        )


def test_registry_replace_keeps_every_version_and_returns_the_previous():
    # Arrange
    first = _terms()
    registry = TermsRegistry([first])
    second = _terms(name="Renamed")

    # Act
    previous = registry.replace(second)

    # Assert
    assert previous == first
    assert registry.get("p") == second
    assert registry.history("p") == [first, second]


def test_registry_replace_with_equal_terms_adds_no_version():
    # Arrange
    registry = TermsRegistry([_terms()])

    # Act
    registry.replace(_terms())

    # Assert
    assert len(registry.history("p")) == 1


def test_registry_replace_unknown_provider_raises_key_error():
    # Arrange
    registry = TermsRegistry([_terms()])

    # Act / Assert
    with pytest.raises(KeyError):
        registry.replace(_terms(provider="other"))


def test_changed_collections_lists_added_removed_and_changed_ids():
    # Arrange
    [c] = _terms().collections
    old = _terms(collections=[c, c.model_copy(update={"id": "gone", "url": "/files/gone/"})])
    new = _terms(
        collections=[
            c.model_copy(update={"mirrorable": False, "licence": None}),
            c.model_copy(update={"id": "new", "url": "/files/new/"}),
        ]
    )

    # Act / Assert
    assert changed_collections(old, new) == ["c", "gone", "new"]
    assert changed_collections(old, old) == []


def test_parse_terms_reads_json_as_well_as_yaml():
    # Arrange
    text = _terms().model_dump_json()

    # Act / Assert
    assert parse_terms(text) == _terms()


def test_parse_terms_not_a_mapping_raises():
    # Act / Assert
    with pytest.raises(ValueError, match="mapping"):
        parse_terms("- a list")


def test_s5_variant_changes_only_open_data():
    # Act
    variant = load_terms(FIXTURE_TERMS.parent / "terms-variants" / "toy-repo-s5.yaml")

    # Assert
    original = load_terms(FIXTURE_TERMS / "toy-repo.yaml")
    assert changed_collections(original, variant) == ["open-data"]
    assert variant.collection("open-data").licences[0].prohibits.usage == ["ai-train"]
