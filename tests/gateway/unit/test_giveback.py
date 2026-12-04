"""Unit tests for give-back commitments."""

from pathlib import Path

import pytest

from dabgw.crypto.keys import generate_key, public_jwk
from dabgw.gateway.application.giveback import GiveBackError, GiveBackService
from dabgw.gateway.application.licensing import ClientCredentials
from dabgw.gateway.application.registration import RegistrationRequest, RegistrationService
from dabgw.terms.registry import TermsRegistry
from support import FakeJwksFetcher

TERMS_DIR = Path(__file__).parents[3] / "fixtures" / "terms"


@pytest.fixture
def registration(ledger):
    return RegistrationService(
        FakeJwksFetcher([public_jwk(generate_key(), kid="k1")]),
        ledger=ledger,
        allowed_jwks_hosts=frozenset({"lab.example.org"}),
    )


@pytest.fixture
def credentials(registration):
    result = registration.register(
        RegistrationRequest(
            name="AI lab pipeline",
            operator_domain="lab.example.org",
            contact="mailto:bots@lab.example.org",
            jwks_url="http://lab.example.org/jwks.json",
        )
    )
    return ClientCredentials(result.client_id, result.client_secret)


@pytest.fixture
def service(registration, ledger):
    return GiveBackService(TermsRegistry.from_directory(TERMS_DIR), registration, ledger)


def _refusal(call) -> GiveBackError:
    with pytest.raises(GiveBackError) as info:
        call()
    return info.value


def test_commit_known_offer_records_it(service, credentials, ledger):
    # Act
    commitment, created = service.commit("toy-repo", credentials, "open-data", "curation-fund")

    # Assert
    assert created
    assert commitment.id.startswith("gb-")
    assert (commitment.collection, commitment.offer, commitment.kind) == (
        "open-data",
        "curation-fund",
        "contribution",
    )
    assert not commitment.fulfilled
    [entry] = ledger.find("giveback.committed", provider="toy-repo")
    assert entry.client_id == credentials.client_id
    assert entry.data["commitment"] == commitment.id


def test_commit_same_offer_again_returns_the_first_commitment(service, credentials, ledger):
    # Arrange
    first, _ = service.commit("toy-repo", credentials, "open-data", "curation-fund")

    # Act
    again, created = service.commit("toy-repo", credentials, "open-data", "curation-fund")

    # Assert
    assert (again, created) == (first, False)
    assert len(ledger.find("giveback.committed")) == 1


@pytest.mark.parametrize(
    ("provider", "collection", "offer", "status", "error"),
    [
        ("nobody", "open-data", "curation-fund", 404, "invalid_request"),
        ("toy-repo", "nothing", "curation-fund", 400, "invalid_request"),
        ("toy-repo", "open-data", "share-back", 400, "invalid_request"),
    ],
)
def test_commit_unknown_provider_collection_or_offer_is_refused(
    service, credentials, provider, collection, offer, status, error
):
    # Act
    refusal = _refusal(lambda: service.commit(provider, credentials, collection, offer))

    # Assert
    assert (refusal.status, refusal.error) == (status, error)


@pytest.mark.parametrize("credentials", [None, ClientCredentials("bot-x", "wrong")])
def test_commit_without_valid_credentials_is_refused(service, credentials):
    # Act
    refusal = _refusal(
        lambda: service.commit("toy-repo", credentials, "open-data", "curation-fund")
    )

    # Assert
    assert (refusal.status, refusal.error) == (401, "invalid_client")


def test_fulfil_records_it_once(service, credentials, ledger):
    # Arrange
    commitment, _ = service.commit("toy-repo", credentials, "open-data", "curation-fund")

    # Act
    fulfilled = service.fulfil(commitment.id, note="invoice 42 paid")
    again = service.fulfil(commitment.id)

    # Assert
    assert fulfilled.fulfilled and again.fulfilled
    [entry] = ledger.find("giveback.fulfilled", commitment=commitment.id)
    assert entry.data["note"] == "invoice 42 paid"
    assert service.commitments("toy-repo")[0].fulfilled


def test_fulfil_unknown_commitment_is_refused(service):
    # Act
    refusal = _refusal(lambda: service.fulfil("gb-nothing"))

    # Assert
    assert (refusal.status, refusal.error) == (404, "invalid_request")


def test_commitments_lists_a_providers_commitments_in_order(service, credentials):
    # Arrange
    service.commit("toy-repo", credentials, "open-data", "curation-fund")
    service.commit("toy-repo", credentials, "dvnl-cc-by", "share-back")

    # Act
    commitments = service.commitments("toy-repo")

    # Assert
    assert [c.offer for c in commitments] == ["curation-fund", "share-back"]
    assert service.commitments("nobody") == []
