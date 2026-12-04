"""Unit tests for the crawl trace: what each step sent and got back."""

import io
import json

import httpx
import pytest

from dabgw.bots.trace import REDACTED, TEXT_LIMIT, Trace, decode_jwt, record
from dabgw.crypto.dpop import create_proof
from dabgw.crypto.keys import generate_key
from dabgw.spec.tokens import Confirmation, issue_license_token
from support import license_claims

URL = "http://origin:8082/files/open-data/a.csv"


def _exchange(request: httpx.Request, response: httpx.Response) -> httpx.Response:
    """Attach the request to the response, as an httpx client does."""
    response.request = request
    return response


def _token() -> str:
    claims = license_claims(
        sub="bot-1", client_id="bot-1", aud=["a"], iat=1, exp=2, jti="j1", usages=["all"],
        terms_version="v", cnf=Confirmation(jkt="thumb"),
    )  # fmt: skip
    return issue_license_token(claims, generate_key(), kid="issuer-1")


def test_add_records_request_response_and_reproduce_command():
    # Arrange
    trace = Trace()
    response = _exchange(
        httpx.Request("GET", "http://origin:8082/robots.txt"),
        httpx.Response(200, text="License: /rsl.xml\n", headers={"Content-Type": "text/plain"}),
    )

    # Act
    step = trace.add("robots", response, reproduce="just step robots")

    # Assert
    assert step["step"] == 1
    assert step["name"] == "robots"
    assert step["request"]["method"] == "GET"
    assert step["request"]["url"] == "http://origin:8082/robots.txt"
    assert step["response"]["status"] == 200
    assert step["response"]["body"] == "License: /rsl.xml\n"
    assert step["reproduce"] == "just step robots"
    assert trace.steps == [step]


def test_add_redacts_basic_credentials_and_client_secret():
    # Arrange
    request = httpx.Request("POST", "http://gateway:8000/register",
                            headers={"Authorization": "Basic Ym90OnNlY3JldA=="})  # fmt: skip
    response = _exchange(request, httpx.Response(201, json={"client_id": "bot-1",
                                                            "client_secret": "s3cret"}))  # fmt: skip

    # Act
    step = Trace().add("register", response, reproduce="just step register")

    # Assert
    assert step["request"]["headers"]["authorization"] == f"Basic {REDACTED}"
    assert step["response"]["body"] == {"client_id": "bot-1", "client_secret": REDACTED}
    assert "s3cret" not in json.dumps(step)
    assert "Ym90OnNlY3JldA" not in json.dumps(step)


def test_add_decodes_token_and_key_proof_sent_with_a_file_request():
    # Arrange
    token = _token()
    proof = create_proof(generate_key(), "GET", URL, access_token=token)
    request = httpx.Request("GET", URL, headers={"Authorization": f"License {token}",
                                                 "DPoP": proof})  # fmt: skip

    # Act
    step = Trace().add("fetch", _exchange(request, httpx.Response(200)), reproduce="r")

    # Assert
    decoded = step["decoded"]
    assert decoded["licence_token"]["header"]["typ"] == "at+jwt"
    assert decoded["licence_token"]["claims"]["cnf"] == {"jkt": "thumb"}
    assert decoded["dpop_proof"]["header"]["typ"] == "dpop+jwt"
    assert decoded["dpop_proof"]["claims"]["htu"] == URL


def test_add_decodes_token_in_a_token_response():
    # Arrange
    request = httpx.Request("POST", "http://gateway:8000/olp/toy-repo/token",
                            content=b"grant_type=client_credentials&resource=%2Ffiles%2F",
                            headers={"Content-Type": "application/x-www-form-urlencoded"})  # fmt: skip
    response = httpx.Response(200, json={"access_token": _token(), "expires_in": 300})

    # Act
    step = Trace().add("token", _exchange(request, response), reproduce="r")

    # Assert
    assert step["request"]["body"] == {"grant_type": "client_credentials", "resource": "/files/"}
    assert step["decoded"]["licence_token"]["claims"]["collections"] == ["toy-repo/open-data"]


def test_add_summarises_binary_and_cuts_long_text():
    # Arrange
    binary = _exchange(httpx.Request("GET", URL), httpx.Response(
        200, content=b"\x00\x01", headers={"Content-Type": "application/octet-stream"}))  # fmt: skip
    long_text = _exchange(httpx.Request("GET", URL), httpx.Response(
        200, text="x" * (TEXT_LIMIT + 10), headers={"Content-Type": "text/csv"}))  # fmt: skip
    trace = Trace()

    # Act
    binary_step = trace.add("fetch", binary, reproduce="r")
    text_step = trace.add("fetch", long_text, reproduce="r")

    # Assert
    assert binary_step["response"]["body"]["bytes"] == 2
    assert len(binary_step["response"]["body"]["sha256"]) == 64
    assert text_step["response"]["body"].startswith("x" * TEXT_LIMIT)
    assert text_step["response"]["body"].endswith(f"({TEXT_LIMIT + 10} bytes in all)")


def test_add_reads_the_edge_decision_from_response_headers():
    # Arrange
    response = _exchange(httpx.Request("GET", URL), httpx.Response(
        200, headers={"X-Edge-Lane": "token", "X-Edge-Rule": "block"}))  # fmt: skip

    # Act
    step = Trace().add("fetch", response, reproduce="r", note="0 retries")

    # Assert
    assert step["edge"] == {"lane": "token", "rule": "block"}
    assert step["note"] == "0 retries"


def test_note_records_a_step_without_a_request():
    # Act
    step = Trace().note("channel", "skipped: --origin-only", reproduce="just step channel")

    # Assert
    assert step == {"step": 1, "name": "channel", "note": "skipped: --origin-only",
                    "reproduce": "just step channel"}  # fmt: skip


def test_trace_with_sink_writes_one_json_line_per_step():
    # Arrange
    sink = io.StringIO()
    trace = Trace(sink)

    # Act
    trace.note("a", "first", reproduce="r")
    trace.note("b", "second", reproduce="r")

    # Assert
    lines = sink.getvalue().splitlines()
    assert [json.loads(line)["name"] for line in lines] == ["a", "b"]


def test_trace_numbers_steps_after_the_given_start():
    # Act
    step = Trace(start=4).note("fetch", "again", reproduce="r")

    # Assert
    assert step["step"] == 5


def test_decode_jwt_of_garbage_says_so():
    # Act / Assert
    assert decode_jwt("not-a-jwt") == {"error": "not a JWT"}


@pytest.mark.parametrize(
    ("content", "expected"),
    [(b"[1, 2]", [1, 2]), (b"{not json", "{not json")],
)
def test_add_keeps_json_lists_and_shows_broken_json_as_text(content, expected):
    # Arrange
    response = _exchange(httpx.Request("GET", URL), httpx.Response(
        200, content=content, headers={"Content-Type": "application/json"}))  # fmt: skip

    # Act
    step = Trace().add("metadata", response, reproduce="r")

    # Assert
    assert step["response"]["body"] == expected


def test_record_of_a_redirect_followed_inside_a_response_hook_keeps_both_requests():
    # Arrange: the origin sends the file elsewhere; the client follows and records each answer
    class Origin(httpx.BaseTransport):
        """Answers without reading the request, as httpx's own transport does (MockTransport reads it)."""

        def handle_request(self, request: httpx.Request) -> httpx.Response:
            if request.url.host == "origin":
                return httpx.Response(302, headers={"Location": "http://bulk:8000/a.csv"})
            return httpx.Response(200, text="a,b")

    recorded: list[dict] = []

    def hook(response: httpx.Response) -> None:
        response.read()
        recorded.append(record(response))

    client = httpx.Client(
        transport=Origin(),
        follow_redirects=True,
        event_hooks={"response": [hook]},
    )

    # Act
    client.get(URL)

    # Assert
    assert [(r["request"]["url"], r["response"]["status"]) for r in recorded] == [
        (URL, 302),
        ("http://bulk:8000/a.csv", 200),
    ]
