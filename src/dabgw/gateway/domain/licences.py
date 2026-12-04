"""What a licence token says, derived from the terms a bot accepted."""

from dataclasses import dataclass

from dabgw.terms.models import Licence


def token_usages(licence: Licence) -> list[str]:
    """Usages a token grants: permitted usages minus prohibited ones.

    Examples
    --------
    >>> from dabgw.terms.models import Scope
    >>> token_usages(Licence(permits=Scope(usage=["search", "ai-train"]),
    ...                      prohibits=Scope(usage=["ai-train"])))
    ['search']
    """
    prohibited = set(licence.prohibits.usage)
    return [usage for usage in licence.permits.usage if usage not in prohibited]


@dataclass(frozen=True)
class IssuedToken:
    """What the licence server remembers about a token it issued, for introspection."""

    jti: str
    provider: str
    client_id: str
    collection_id: str
    license_xml: str
