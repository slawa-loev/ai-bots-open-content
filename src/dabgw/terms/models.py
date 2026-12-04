"""Data model for a provider's licence terms, close to RSL 1.0's elements.

One ``ProviderTerms`` becomes one RSL document; each ``CollectionTerms`` becomes
one ``<content>`` element; each ``Licence`` one ``<license>``. Token lists are
kept sorted and unique, so two equal licences compare equal and the terms
version (a hash) is stable.

Give-back offers (``GiveBackOffer``) are not part of RSL 1.0: RSL's
``<payment>`` names a type and a framework, not what a bot gets in return. The
PoC keeps them next to the collection, publishes them in the directory, and
leaves them out of the RSL document.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from dabgw.spec.index import MIRRORABLE_LICENCES

UsageToken = Literal["all", "ai-all", "ai-train", "ai-input", "ai-index", "search"]
UserToken = Literal["commercial", "non-commercial", "education", "government", "personal"]
PaymentType = Literal[
    "purchase", "subscription", "training", "crawl", "use", "contribution", "attribution", "free"
]
ReportingType = Literal["telemetry", "provenance", "audit"]
GiveBackKind = Literal["contribution", "in-kind", "fee"]


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Scope(_Frozen):
    """The tokens of ``<permits>`` or ``<prohibits>``, per ``type``."""

    usage: list[UsageToken] = []
    user: list[UserToken] = []
    geo: list[str] = []

    @field_validator("usage", "user", "geo")
    @classmethod
    def _sorted_unique(cls, tokens: list[str]) -> list[str]:
        return sorted(set(tokens))


class Payment(_Frozen):
    """``<payment>`` with an optional ``<standard>`` licence framework URL."""

    type: PaymentType
    standard: str | None = None


class Reporting(_Frozen):
    """``<reporting>``: where to send usage reports, under which profile."""

    type: ReportingType
    profile: str
    endpoint: str | None = None


class Licence(_Frozen):
    """One ``<license>``: one set of terms a bot can accept."""

    permits: Scope = Scope()
    prohibits: Scope = Scope()
    payment: Payment | None = None
    reporting: list[Reporting] = []


class GiveBackOffer(_Frozen):
    """Something a bot can give back for a collection, recorded in the ledger.

    ``kind`` is ``contribution`` (money to a shared fund), ``in-kind`` (data,
    code or curation given back) or ``fee`` (a payment). The PoC records the
    commitment; it moves no money.
    """

    id: str
    kind: GiveBackKind
    description: str


class Copyright(_Frozen):
    """``<copyright>``: who holds the rights and how to reach them."""

    holder: str
    type: Literal["person", "organization"] | None = None
    contact_url: str | None = None


class Alternate(_Frozen):
    """``<alternate>``: another place to get the content, under the same licence."""

    url: str
    type: str | None = None


class CollectionTerms(_Frozen):
    """Terms for one collection, i.e. one ``<content>`` element."""

    id: str
    url: str
    """Path on the origin, matched like a robots.txt rule, e.g. ``/files/open-data/``."""
    licence: str | None
    """Licence URI of the items, or ``None`` if they carry no reuse licence."""
    mirrorable: bool
    licences: list[Licence] = Field(min_length=1)
    alternates: list[Alternate] = []
    giveback: list[GiveBackOffer] = []

    @model_validator(mode="after")
    def _mirror_needs_open_licence(self) -> "CollectionTerms":
        if self.mirrorable and self.licence not in MIRRORABLE_LICENCES:
            raise ValueError(f"{self.id}: mirrorable needs CC0, CC BY or CC BY-SA")
        if self.alternates and not self.mirrorable:
            raise ValueError(f"{self.id}: an alternate needs a mirrorable collection")
        if len({offer.id for offer in self.giveback}) < len(self.giveback):
            raise ValueError(f"{self.id}: give-back offer IDs must be unique")
        return self

    def offer(self, offer_id: str) -> GiveBackOffer:
        """Return the give-back offer with this ID. Raises KeyError if there is none."""
        for offer in self.giveback:
            if offer.id == offer_id:
                return offer
        raise KeyError(offer_id)


class ProviderTerms(_Frozen):
    """All terms of one provider: one RSL document."""

    provider: str
    name: str
    server: str
    """Base URL of the OLP licence server for these terms."""
    origin: str | None = None
    """Base URL of the provider's repository, e.g. ``http://origin:8080``."""
    copyright: Copyright | None = None
    terms_url: str | None = None
    collections: list[CollectionTerms]

    def collection(self, collection_id: str) -> CollectionTerms:
        """Return the collection with this ID. Raises KeyError if there is none."""
        for collection in self.collections:
            if collection.id == collection_id:
                return collection
        raise KeyError(collection_id)
