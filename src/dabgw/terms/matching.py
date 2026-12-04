"""Match content URL patterns to request paths, with robots.txt rules.

RSL 1.0 takes the ``url`` of ``<content>`` as a path pattern with RFC 9309
rules: a pattern matches paths that start with it, ``*`` stands for any run of
characters, and a final ``$`` anchors the end. When several patterns match, the
longest (most specific) one wins.
"""

import re
from functools import lru_cache
from urllib.parse import urlsplit

from dabgw.terms.models import CollectionTerms, ProviderTerms


@lru_cache(maxsize=256)
def _compile(pattern: str) -> re.Pattern[str]:
    anchored = pattern.endswith("$")
    body = pattern[:-1] if anchored else pattern
    regex = ".*".join(re.escape(part) for part in body.split("*"))
    return re.compile(regex + ("$" if anchored else ""))


def path_matches(pattern: str, path: str) -> bool:
    """Return whether ``path`` matches the robots-style ``pattern``.

    Examples
    --------
    >>> path_matches("/files/*.csv$", "/files/open-data/a.csv")
    True
    >>> path_matches("/files/open-data/", "/files/green-oa/a.txt")
    False
    """
    return _compile(pattern).match(path) is not None


def match_collection(terms: ProviderTerms, url: str) -> CollectionTerms | None:
    """Return the collection whose ``url`` pattern matches best, or None.

    ``url`` may be a path or a full URL; only its path counts.
    """
    path = urlsplit(url).path or "/"
    matches = [c for c in terms.collections if path_matches(c.url, path)]
    return max(matches, key=lambda c: len(c.url), default=None)
