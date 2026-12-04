"""Unit tests for terms changes (scenario S5)."""

from pathlib import Path

import pytest

from dabgw.gateway.application.terms import TermsChangeError, TermsService
from dabgw.terms.registry import TermsRegistry, load_terms, terms_version

FIXTURES = Path(__file__).parents[3] / "fixtures"


@pytest.fixture
def registry():
    return TermsRegistry.from_directory(FIXTURES / "terms")


@pytest.fixture
def service(registry, ledger):
    return TermsService(registry, ledger)


@pytest.fixture
def variant():
    return load_terms(FIXTURES / "terms-variants" / "toy-repo-s5.yaml")


def test_change_replaces_the_terms_and_records_it(service, registry, ledger, variant):
    # Arrange
    before = terms_version(registry.get("toy-repo"))

    # Act
    change = service.change("toy-repo", variant)

    # Assert
    assert change.changed
    assert (change.previous_version, change.version) == (before, terms_version(variant))
    assert change.collections == ["open-data"]
    assert registry.get("toy-repo") == variant
    [entry] = ledger.find("terms.changed", provider="toy-repo")
    assert entry.data == {"from": before, "to": change.version, "collections": ["open-data"]}


def test_change_to_the_same_terms_records_nothing(service, registry, ledger):
    # Act
    change = service.change("toy-repo", registry.get("toy-repo"))

    # Assert
    assert not change.changed
    assert change.collections == []
    assert ledger.find("terms.changed") == []


def test_change_back_restores_the_first_version(service, registry, variant):
    # Arrange
    original = registry.get("toy-repo")
    service.change("toy-repo", variant)

    # Act
    change = service.change("toy-repo", original)

    # Assert
    assert change.version == terms_version(original)
    assert len(registry.history("toy-repo")) == 3


@pytest.mark.parametrize(
    ("provider", "status"),
    [("other", 400), ("nobody", 404)],
)
def test_change_wrong_or_unknown_provider_is_refused(service, variant, provider, status):
    # Arrange: "other" names a provider the body is not for; "nobody" is unknown
    terms = variant if provider == "other" else variant.model_copy(update={"provider": provider})

    # Act
    with pytest.raises(TermsChangeError) as info:
        service.change(provider, terms)

    # Assert
    assert info.value.status == status
