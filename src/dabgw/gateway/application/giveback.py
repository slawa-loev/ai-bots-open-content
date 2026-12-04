"""Give-back: a bot commits to give something back for a collection.

A provider lists give-back offers per collection in its terms (scenario S2). A
bot commits to one with ``POST /giveback/{provider}/commitments``. The gateway
records the commitment and shows it in the bot's statement; it earns nothing
technical. The provider checks later and records ``giveback.fulfilled`` (an
admin action). The PoC moves no money.

The ledger is the only store: commitments are ``giveback.committed`` entries
and fulfilments ``giveback.fulfilled`` entries.
"""

import secrets
from dataclasses import dataclass, replace

from dabgw.gateway.application.errors import GatewayError
from dabgw.gateway.application.ledger import Ledger
from dabgw.gateway.application.licensing import ClientCredentials
from dabgw.gateway.application.registration import RegistrationService
from dabgw.spec.ledger import LedgerEntry
from dabgw.terms.models import CollectionTerms
from dabgw.terms.registry import TermsRegistry


class GiveBackError(GatewayError):
    """A refused give-back request."""

    realm = "giveback"


@dataclass(frozen=True)
class Commitment:
    """One bot's commitment to one give-back offer."""

    id: str
    provider: str
    client_id: str
    collection: str
    offer: str
    kind: str
    fulfilled: bool = False


def _commitment(entry: LedgerEntry) -> Commitment:
    data = entry.data
    return Commitment(
        id=str(data["commitment"]),
        provider=str(entry.provider),
        client_id=str(entry.client_id),
        collection=str(data["collection"]),
        offer=str(data["offer"]),
        kind=str(data["kind"]),
    )


class GiveBackService:
    """Takes commitments, records fulfilment."""

    def __init__(
        self, registry: TermsRegistry, registration: RegistrationService, ledger: Ledger
    ) -> None:
        self._registry = registry
        self._registration = registration
        self._ledger = ledger

    def _collection(self, provider: str, collection_id: str) -> CollectionTerms:
        try:
            terms = self._registry.get(provider)
        except KeyError as exc:
            raise GiveBackError(404, "invalid_request", f"unknown provider {provider}") from exc
        try:
            return terms.collection(collection_id)
        except KeyError as exc:
            raise GiveBackError(
                400, "invalid_request", f"unknown collection {collection_id}"
            ) from exc

    def _find(
        self, *, provider: str | None = None, client_id: str | None = None, **data: str
    ) -> list[Commitment]:
        fulfilled = {entry.data["commitment"] for entry in self._ledger.find("giveback.fulfilled")}
        return [
            replace(c, fulfilled=c.id in fulfilled)
            for c in map(
                _commitment,
                self._ledger.find(
                    "giveback.committed", provider=provider, client_id=client_id, **data
                ),
            )
        ]

    def commit(
        self,
        provider: str,
        credentials: ClientCredentials | None,
        collection_id: str,
        offer_id: str,
    ) -> tuple[Commitment, bool]:
        """Record a commitment. Return it and whether it is new. Raises GiveBackError.

        Committing to the same offer again returns the first commitment.
        """
        bot = None
        if credentials is not None:
            bot = self._registration.authenticate(credentials.client_id, credentials.client_secret)
        if bot is None:
            raise GiveBackError(401, "invalid_client", "client authentication failed")
        collection = self._collection(provider, collection_id)
        try:
            offer = collection.offer(offer_id)
        except KeyError as exc:
            raise GiveBackError(
                400, "invalid_request", f"{collection_id} has no give-back offer {offer_id}"
            ) from exc
        existing = self._find(
            provider=provider, client_id=bot.client_id, collection=collection.id, offer=offer.id
        )
        if existing:
            return existing[0], False
        commitment = Commitment(
            id=f"gb-{secrets.token_hex(8)}",
            provider=provider,
            client_id=bot.client_id,
            collection=collection.id,
            offer=offer.id,
            kind=offer.kind,
        )
        self._ledger.record(
            "giveback.committed",
            provider=provider,
            client_id=bot.client_id,
            data={
                "commitment": commitment.id,
                "collection": commitment.collection,
                "offer": commitment.offer,
                "kind": commitment.kind,
            },
        )
        return commitment, True

    def fulfil(self, commitment_id: str, *, note: str = "") -> Commitment:
        """Record that a commitment was met (an admin action). Raises GiveBackError."""
        found = self._find(commitment=commitment_id)
        if not found:
            raise GiveBackError(404, "invalid_request", f"unknown commitment {commitment_id}")
        commitment = found[0]
        if not commitment.fulfilled:
            self._ledger.record(
                "giveback.fulfilled",
                provider=commitment.provider,
                client_id=commitment.client_id,
                data={"commitment": commitment_id, "note": note},
            )
        return replace(commitment, fulfilled=True)

    def commitments(self, provider: str) -> list[Commitment]:
        """Return a provider's commitments, oldest first."""
        return self._find(provider=provider)
