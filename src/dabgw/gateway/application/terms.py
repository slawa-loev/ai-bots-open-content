"""Terms changes: a provider replaces its terms while the gateway runs (scenario S5).

The new terms take effect at once: the RSL document and the directory show
them, and the licence server issues tokens only for licences they offer, with
the new terms version. A bot that asks a token with a withdrawn licence is
told to read the RSL document again; its next token request with a licence
from the new terms is its acceptance (``terms.accepted``).

Tokens issued before the change stay valid at the edge and the channel until
they expire (five minutes); introspection reports them as not permitted.
Each change is recorded as ``terms.changed``.
"""

from dataclasses import dataclass

from dabgw.gateway.application.errors import GatewayError
from dabgw.gateway.application.ledger import Ledger
from dabgw.terms.models import ProviderTerms
from dabgw.terms.registry import TermsRegistry, changed_collections, terms_version


class TermsChangeError(GatewayError):
    """A refused terms change."""


@dataclass(frozen=True)
class TermsChange:
    """The outcome of a terms change. ``collections`` lists those that differ."""

    provider: str
    previous_version: str
    version: str
    collections: list[str]

    @property
    def changed(self) -> bool:
        """Whether the terms differ from the ones they replaced."""
        return self.previous_version != self.version


class TermsService:
    """Replaces a provider's terms and records the change in the ledger."""

    def __init__(self, registry: TermsRegistry, ledger: Ledger) -> None:
        self._registry = registry
        self._ledger = ledger

    def change(self, provider: str, terms: ProviderTerms) -> TermsChange:
        """Make ``terms`` the provider's terms. Raises TermsChangeError.

        Terms equal to the current ones change nothing and record nothing.
        """
        if terms.provider != provider:
            raise TermsChangeError(
                400, "invalid_request", f"the terms are for {terms.provider}, not {provider}"
            )
        try:
            previous = self._registry.replace(terms)
        except KeyError as exc:
            raise TermsChangeError(404, "invalid_request", f"unknown provider {provider}") from exc
        change = TermsChange(
            provider=provider,
            previous_version=terms_version(previous),
            version=terms_version(terms),
            collections=changed_collections(previous, terms),
        )
        if change.changed:
            self._ledger.record(
                "terms.changed",
                provider=provider,
                data={
                    "from": change.previous_version,
                    "to": change.version,
                    "collections": list(change.collections),
                },
            )
        return change
