"""Unit tests for bot check-in rules."""

import pytest

from dabgw.gateway.domain.bots import jwks_url_allowed, operator_owns_url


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


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("http://crawler.example.org/jwks.json", True),
        ("https://keys.crawler.example.org/jwks.json", True),
        ("http://CRAWLER.example.org:8010/jwks.json", True),
        ("http://evil.net/jwks.json", False),
        ("http://crawler.example.org.evil.net/jwks.json", False),
        ("http://localhost/jwks.json", False),
        ("http://127.0.0.1/jwks.json", False),
        ("http://[::1]/jwks.json", False),
        ("http://169.254.169.254/latest/meta-data/", False),
        ("ftp://crawler.example.org/jwks.json", False),
        ("file:///etc/passwd", False),
        ("http://user:pw@crawler.example.org/jwks.json", False),
        ("http://:pw@crawler.example.org/jwks.json", False),
    ],
)
def test_jwks_url_allowed_checks_scheme_credentials_and_host(url, expected):
    # Act / Assert
    assert jwks_url_allowed(url, frozenset({"crawler.example.org"})) is expected


@pytest.mark.parametrize("host", ["127.0.0.1", "169.254.169.254", "::1", "10.0.0.5"])
def test_jwks_url_allowed_ip_literal_on_allowlist_is_refused(host):
    # Arrange: an operator mistake in the allowlist must not open internal addresses
    url = f"http://[{host}]/x" if ":" in host else f"http://{host}/x"

    # Act / Assert
    assert jwks_url_allowed(url, frozenset({host})) is False
