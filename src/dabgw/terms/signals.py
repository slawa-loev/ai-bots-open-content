"""Render the crawler signals in robots.txt and tdmrep.json from the terms.

RSL is the full statement of the terms. No major crawler is known to read it,
so the origin also states the gist in three simpler forms that many sites
already publish (whether crawlers act on them is not known either):

``Content-Signal`` (Cloudflare Content Signals, robots.txt)
    ``search``, ``ai-input`` and ``ai-train``, each ``yes`` or ``no``. Only the
    site-wide form is documented, so the line lists only the signals all
    collections agree on, and leaves the others out (no preference).
``Content-Usage`` (IETF aipref drafts, robots.txt)
    One line per collection path, with ``train-ai``, ``ai-use`` and ``search``,
    each ``y`` or ``n``.
``/.well-known/tdmrep.json`` (W3C TDMRep)
    One rule per collection. ``tdm-reservation: 1`` reserves the rights for text
    and data mining (the EU DSM Article 4 opt-out); ``0`` does not.

The RSL usages map to signals as follows; ``ai-index`` has no counterpart.

======== ============== ========
RSL      Content-Signal aipref
======== ============== ========
search   search         search
ai-input ai-input       ai-use
ai-train ai-train       train-ai
======== ============== ========

A signal says what any bot may do without a deal. So a usage counts as "yes"
only if a licence permits it at no cost (no payment, ``free`` or
``attribution``) and without user or geo conditions. Everything else is "no";
the RSL file has the deals.

Assumptions: an empty ``<permits>`` usage list permits every usage (RSL only
restricts when the element lists values); ``ai-use`` is the aipref term closest
to ``ai-input``. Run it with ``just signals``.
"""

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

from dabgw.terms.models import CollectionTerms, Licence, ProviderTerms
from dabgw.terms.registry import load_terms

# Concrete usages, and what the RSL group tokens stand for.
USAGES = frozenset({"search", "ai-train", "ai-input", "ai-index"})
GROUPS = {"all": USAGES, "ai-all": frozenset({"ai-train", "ai-input", "ai-index"})}
NO_COST = frozenset({"free", "attribution"})

# Signal name -> (RSL usage, aipref term), in Content-Signal order.
SIGNALS = {"search": ("search", "search"), "ai-input": ("ai-input", "ai-use"),
           "ai-train": ("ai-train", "train-ai")}  # fmt: skip

PREAMBLE = """\
# Generated from the licence terms by `just signals`. Do not edit.
#
# {name}: the terms for automated use are in the RSL file below.
# Registration is free and immediate. Bots with a DAB token get a higher rate
# here, and openly licensed collections are available in bulk (see the
# gateway's /directory). Content-Signal, Content-Usage and
# /.well-known/tdmrep.json give the gist.
"""


def _expand(tokens: Sequence[str]) -> set[str]:
    return set().union(*(GROUPS.get(token, {token}) for token in tokens))


def effective_usages(licence: Licence) -> set[str]:
    """Return the concrete usages a licence permits, after its prohibits.

    Examples
    --------
    >>> from dabgw.terms.models import Scope
    >>> sorted(effective_usages(Licence(permits=Scope(usage=["ai-all"]),
    ...                                 prohibits=Scope(usage=["ai-train"]))))
    ['ai-index', 'ai-input']
    """
    permitted = _expand(licence.permits.usage) if licence.permits.usage else set(USAGES)
    return permitted - _expand(licence.prohibits.usage)


def _unconditional(licence: Licence) -> bool:
    scopes = (licence.permits, licence.prohibits)
    free = licence.payment is None or licence.payment.type in NO_COST
    return free and not any(scope.user or scope.geo for scope in scopes)


def _open_usages(collection: CollectionTerms) -> set[str]:
    """Usages any bot may make of the collection without a deal."""
    licences = [licence for licence in collection.licences if _unconditional(licence)]
    return set().union(*(effective_usages(licence) for licence in licences))


def collection_signals(collection: CollectionTerms) -> dict[str, bool]:
    """Return each Content Signal for one collection: True for yes, False for no."""
    usages = _open_usages(collection)
    return {signal: usage in usages for signal, (usage, _) in SIGNALS.items()}


def site_signals(terms: ProviderTerms) -> dict[str, bool]:
    """Return the Content Signals all collections agree on."""
    per_collection = [collection_signals(c) for c in terms.collections]
    return {
        signal: values.pop()
        for signal in SIGNALS
        if len(values := {signals[signal] for signals in per_collection}) == 1
    }


def _content_usage(collection: CollectionTerms) -> str:
    signals = collection_signals(collection)
    prefs = ", ".join(f"{SIGNALS[s][1]}={'y' if signals[s] else 'n'}" for s in reversed(SIGNALS))
    return f"Content-Usage: {collection.url} {prefs}"


def render_robots(terms: ProviderTerms, *, rsl_url: str) -> str:
    """Return robots.txt for the provider's origin."""
    lines = [PREAMBLE.format(name=terms.name).rstrip("\n"), f"License: {rsl_url}", "",
             "User-agent: *"]  # fmt: skip
    if signals := site_signals(terms):
        values = ", ".join(f"{s}={'yes' if v else 'no'}" for s, v in signals.items())
        lines.append(f"Content-Signal: {values}")
    lines += [_content_usage(collection) for collection in terms.collections]
    lines.append("Allow: /")
    return "\n".join(lines) + "\n"


def render_tdmrep(terms: ProviderTerms) -> str:
    """Return /.well-known/tdmrep.json, most specific location first."""
    collections = sorted(terms.collections, key=lambda c: len(c.url), reverse=True)
    rules = [
        {"location": c.url, "tdm-reservation": 0 if _open_usages(c) == USAGES else 1}
        for c in collections
    ]
    return json.dumps(rules, indent=2) + "\n"


def main(argv: list[str] | None = None) -> None:
    """Write robots.txt and tdmrep.json for one terms file into a directory."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("terms", type=Path, help="terms YAML, e.g. fixtures/terms/toy-repo.yaml")
    parser.add_argument("out", type=Path, help="directory to write the files into")
    parser.add_argument("--rsl-url", required=True, help="where the gateway serves the RSL file")
    args = parser.parse_args(argv)
    terms = load_terms(args.terms)
    (args.out / "robots.txt").write_text(render_robots(terms, rsl_url=args.rsl_url))
    (args.out / "tdmrep.json").write_text(render_tdmrep(terms))


if __name__ == "__main__":  # pragma: no cover
    main()
