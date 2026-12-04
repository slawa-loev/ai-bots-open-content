"""Unit tests for bot check-in rules."""

import pytest

from dabgw.gateway.domain.bots import operator_owns_url


@pytest.mark.parametrize(
    ("domain", "url", "expected"),
    [
        ("crawler.example.org", "https://crawler.example.org/jwks.json", True),
        ("crawler.example.org", "http://crawler.example.org:8010/jwks.json", True),
        ("example.org", "https://keys.example.org/jwks.json", True),
        ("Example.ORG", "https://KEYS.example.org/jwks.json", True),
        ("example.org", "https://badexample.org/jwks.json", False),
        ("example.org", "https://example.org.evil.net/jwks.json", False),
        ("example.org", "ftp://example.org/jwks.json", False),
        ("example.org", "https://user@evil.net/jwks.json", False),
        ("", "https://example.org/jwks.json", False),
    ],
)
def test_operator_owns_url_matches_domain_and_subdomains(domain, url, expected):
    assert operator_owns_url(domain, url) is expected
