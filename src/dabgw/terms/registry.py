"""Terms registry: loads provider terms from YAML files and versions them.

The terms can change while the gateway runs (scenario S5). The registry keeps
every version it has held, so the licence server can tell a bot that a licence
it offers was withdrawn, rather than never offered.
"""

import hashlib
import json
import threading
from collections.abc import Iterable
from pathlib import Path

import yaml

from dabgw.terms.models import ProviderTerms


def parse_terms(text: str) -> ProviderTerms:
    """Read one provider's terms from YAML (or JSON) text.

    Top-level keys starting with ``x-`` hold YAML anchors for reuse and are
    dropped, as in Docker Compose files. Raises ``yaml.YAMLError`` or
    ``ValueError`` (a pydantic ``ValidationError``) for bad terms.
    """
    data = yaml.safe_load(text)
    if not isinstance(data, dict):
        raise ValueError("terms must be a mapping")
    return ProviderTerms.model_validate({k: v for k, v in data.items() if not k.startswith("x-")})


def load_terms(path: Path) -> ProviderTerms:
    """Load one provider's terms from a YAML file (see :func:`parse_terms`)."""
    return parse_terms(path.read_text())


def terms_version(terms: ProviderTerms) -> str:
    """Return a hash that changes whenever the terms change.

    Tokens carry it as ``terms_version``; a bot must accept the terms again when
    it changes (scenario S5).
    """
    canonical = json.dumps(terms.model_dump(mode="json"), sort_keys=True, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(canonical.encode()).hexdigest()


def changed_collections(old: ProviderTerms, new: ProviderTerms) -> list[str]:
    """Return the IDs of collections added, removed or changed, sorted."""
    before = {c.id: c for c in old.collections}
    after = {c.id: c for c in new.collections}
    return sorted(i for i in before.keys() | after.keys() if before.get(i) != after.get(i))


class TermsRegistry:
    """All providers' terms, by provider ID, with every earlier version.

    Providers are fixed at start; their terms can be replaced.
    """

    def __init__(self, terms: Iterable[ProviderTerms]) -> None:
        self._versions: dict[str, list[ProviderTerms]] = {}
        for item in terms:
            if item.provider in self._versions:
                raise ValueError(f"duplicate provider {item.provider}")
            self._versions[item.provider] = [item]
        self._lock = threading.Lock()

    @classmethod
    def from_directory(cls, directory: Path) -> "TermsRegistry":
        """Load every ``*.yaml`` file in ``directory``."""
        return cls(load_terms(path) for path in sorted(directory.glob("*.yaml")))

    def providers(self) -> list[str]:
        """Return the provider IDs, sorted."""
        return sorted(self._versions)

    def get(self, provider: str) -> ProviderTerms:
        """Return one provider's current terms. Raises KeyError if unknown."""
        return self._versions[provider][-1]

    def history(self, provider: str) -> list[ProviderTerms]:
        """Return every version of a provider's terms, oldest first, the current last."""
        return list(self._versions[provider])

    def replace(self, terms: ProviderTerms) -> ProviderTerms:
        """Make ``terms`` the provider's current terms. Return the ones they replace.

        Raises KeyError if the provider is unknown. Equal terms add no version.
        """
        with self._lock:
            versions = self._versions[terms.provider]
            previous = versions[-1]
            if terms != previous:
                versions.append(terms)
            return previous
