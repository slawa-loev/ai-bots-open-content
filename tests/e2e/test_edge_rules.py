"""End-to-end: scenarios S3 and S6 and demo F2 under the three edge rules (doc 10, M1).

Each front port has one edge rule: 8080 allow, 8081 throttle, 8082 block. The
strict rate limit refills at 2 requests per second, so rerunning these tests
within a few seconds can turn a first 200 into a 429.

open-data is on the bulk channel, so a declared bot without a token is sent to
the channel's copy under every rule (S6). The S3 tests use green-oa, which
stays at the origin.
"""

import httpx
import pytest

from dabgw.bots.not_checked_in import crawl
from dabgw.crypto.dpop import create_proof
from dabgw.crypto.keys import generate_key

pytestmark = pytest.mark.e2e

ALLOW, THROTTLE, BLOCK = "http://localhost:8080", "http://localhost:8081", "http://localhost:8082"
BOT_UA = "ExampleAIBot/1.0"
BROWSER_UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 15_0) Firefox/140.0"
FILE = "/files/open-data/open-data-0001.csv"
COPY = "http://bulk:8000/toy-repo" + FILE
NC_FILE = "/files/open-data/open-data-0038.csv"  # its own licence is CC BY-NC
NC_LICENCE = '<https://creativecommons.org/licenses/by-nc/4.0/>; rel="license"'
GREEN_FILE = "/files/green-oa/green-oa-0001.txt"
LICENCE = '<http://gateway:8000/rsl/toy-repo.xml>; rel="license"; type="application/rsl+xml"'
DIRECTORY = '<http://gateway:8000/directory>; rel="alternate"; type="application/json"'


def _links(response: httpx.Response) -> list[str]:
    return response.headers.get_list("Link")


def _crawl(base_url: str):
    """The not-checked-in bot from green-oa's folder page, from the host."""
    with httpx.Client(timeout=5, follow_redirects=True) as client:
        return crawl(client, f"{base_url}/files/green-oa/", user_agent=BOT_UA, limit=20)


def test_s3_allow_rule_serves_declared_bot():
    # Act
    report = _crawl(ALLOW)

    # Assert
    assert report.statuses == {200: 10}


def test_s3_throttle_rule_rate_limits_with_pointer_to_dab():
    # Act
    report = _crawl(THROTTLE)

    # Assert
    assert report.statuses.get(429, 0) >= 3
    with httpx.Client(base_url=THROTTLE) as client:
        response = client.get(GREEN_FILE, headers={"User-Agent": BOT_UA})
    assert response.status_code == 429
    assert response.headers["Retry-After"] == "1"
    assert DIRECTORY in _links(response)


def test_s3_block_rule_refuses_declared_bot_with_pointer_to_dab():
    # Act
    with httpx.Client(base_url=BLOCK) as client:
        response = client.get(GREEN_FILE, headers={"User-Agent": BOT_UA})

    # Assert
    assert response.status_code == 403
    assert LICENCE in _links(response)
    assert DIRECTORY in _links(response)
    assert "http://gateway:8000/directory" in response.text


def test_s3_block_rule_refuses_the_folder_page_so_a_crawling_bot_finds_no_files():
    # Act
    report = _crawl(BLOCK)

    # Assert
    assert (report.pages, report.statuses) == (1, {})


@pytest.mark.parametrize("base_url", [ALLOW, BLOCK])
def test_s6_declared_bot_without_token_is_redirected_to_the_channel_copy(base_url):
    # Act
    with httpx.Client(base_url=base_url) as client:
        response = client.get(FILE, headers={"User-Agent": BOT_UA})

    # Assert
    assert response.status_code == 302
    assert response.headers["Location"] == COPY
    assert LICENCE in _links(response)


def test_s6_file_not_on_the_channel_is_still_refused_under_block():
    # Act
    with httpx.Client(base_url=BLOCK) as client:
        response = client.get(GREEN_FILE, headers={"User-Agent": BOT_UA})

    # Assert
    assert response.status_code == 403


def test_s6_browser_is_not_redirected():
    # Act
    with httpx.Client(base_url=BLOCK) as client:
        response = client.get(FILE, headers={"User-Agent": BROWSER_UA})

    # Assert
    assert response.status_code == 200


def test_s6_token_lane_is_not_redirected(mint_token):
    # Arrange
    bot_key = generate_key()
    token = mint_token(bot_key)
    proof = create_proof(bot_key, "GET", BLOCK + FILE, access_token=token)
    headers = {"User-Agent": BOT_UA, "Authorization": f"License {token}", "DPoP": proof}

    # Act
    response = httpx.get(BLOCK + FILE, headers=headers)

    # Assert
    assert response.status_code == 200
    assert response.headers["X-Edge-Lane"] == "token"


def test_f2_block_rule_lets_disguised_bot_through():
    # Act
    with httpx.Client(base_url=BLOCK) as client:
        response = client.get(FILE, headers={"User-Agent": BROWSER_UA})

    # Assert
    assert response.status_code == 200
    assert response.headers["X-Edge-Lane"] == "default"


@pytest.mark.parametrize("base_url", [ALLOW, THROTTLE, BLOCK])
def test_token_lane_serves_declared_bot_under_every_rule(base_url, mint_token):
    # Arrange: principle P1, a registered lane always exists
    bot_key = generate_key()
    token = mint_token(bot_key)
    statuses = []

    # Act
    with httpx.Client(base_url=base_url, timeout=5) as client:
        for _ in range(10):
            proof = create_proof(bot_key, "GET", base_url + FILE, access_token=token)
            headers = {"User-Agent": BOT_UA, "Authorization": f"License {token}", "DPoP": proof}
            response = client.get(FILE, headers=headers)
            statuses.append(response.status_code)

    # Assert
    assert statuses == [200] * 10
    assert response.headers["X-Edge-Lane"] == "token"


def test_token_lane_refuses_token_without_proof_with_license_challenge(mint_token):
    # Arrange: demo F1 at the edge, a copied token without the key
    token = mint_token(generate_key())

    # Act
    with httpx.Client(base_url=BLOCK) as client:
        response = client.get(FILE, headers={"Authorization": f"License {token}"})

    # Assert
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"].startswith('License error="invalid_token"')
    assert LICENCE in _links(response)


def test_token_lane_uncovered_collection_returns_403_insufficient_scope(mint_token):
    # Arrange: the hand-made token covers open-data only
    bot_key = generate_key()
    token = mint_token(bot_key)
    url = BLOCK + "/files/green-oa/green-oa-0001.txt"
    proof = create_proof(bot_key, "GET", url, access_token=token)

    # Act
    response = httpx.get(url, headers={"Authorization": f"License {token}", "DPoP": proof})

    # Assert
    assert response.status_code == 403
    assert 'error="insufficient_scope"' in response.headers["WWW-Authenticate"]


def test_client_cannot_spoof_bot_headers_into_token_lane():
    # Act
    response = httpx.get(BLOCK + GREEN_FILE, headers={"User-Agent": BOT_UA, "X-Bot-Id": "x"})

    # Assert
    assert response.status_code == 403


def test_token_lane_bot_is_rate_limited_per_bot(mint_token):
    # Arrange: the token lane allows a burst of 50, then 25 per second
    bot_key = generate_key()
    token = mint_token(bot_key)
    statuses = []

    # Act
    with httpx.Client(base_url=ALLOW, timeout=5) as client:
        for _ in range(120):
            proof = create_proof(bot_key, "GET", ALLOW + FILE, access_token=token)
            headers = {"Authorization": f"License {token}", "DPoP": proof}
            statuses.append(client.get(FILE, headers=headers).status_code)

    # Assert
    assert statuses[:50] == [200] * 50
    assert 429 in statuses


@pytest.mark.parametrize("base_url", [ALLOW, BLOCK])
def test_item_with_own_non_open_licence_is_not_redirected_and_names_its_licence(base_url):
    # Act
    with httpx.Client(base_url=base_url) as client:
        response = client.get(NC_FILE, headers={"User-Agent": BROWSER_UA})
        bot_response = client.get(NC_FILE, headers={"User-Agent": BOT_UA})

    # Assert: served where it is, or refused by the rule, never sent to the channel
    assert response.status_code == 200
    assert NC_LICENCE in _links(response)
    assert bot_response.status_code != 302


def test_open_item_names_its_own_licence_on_the_origin():
    # Act
    with httpx.Client(base_url=ALLOW) as client:
        response = client.get(FILE, headers={"User-Agent": BROWSER_UA})

    # Assert
    assert '<https://creativecommons.org/licenses/by/4.0/>; rel="license"' in _links(response)
