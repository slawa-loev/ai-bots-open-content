"""The demo's measurement scenes: latency per request and the cost of adopting the edge.

These answer two rows of doc 10's "Measurements to record":

- added latency per request, offline check vs. introspection (``N1``);
- lines of edge config and verifier code for an origin (``N2``).
"""

import ast
import io
import statistics
import time
import tokenize
from pathlib import Path

import httpx
import jwt

from dabgw.crypto.dpop import JtiCache, create_proof
from dabgw.demo.scenes import BROWSER_UA, FILE, Scene, licence_headers
from dabgw.demo.stack import DemoError, Stack
from dabgw.spec.tokens import NETWORK_AUDIENCE, TokenTrust
from dabgw.verifier.application import EdgeRequest, Verifier

SAMPLES = 15
"""Requests per lane: fewer than the token lane's burst (50), so none meets the rate limit."""
CHECKS = 200
"""Offline checks timed in-process."""

EDGE_CONFIG = ("edge/nginx/conf.d/edge.conf", "edge/nginx/snippets/front.conf")
VERIFIER = "src/dabgw/verifier"
SHARED_CHECKS = ("src/dabgw/spec/tokens.py", "src/dabgw/crypto/dpop.py", "src/dabgw/crypto/keys.py")
"""Token and proof checks the verifier shares with the bulk channel."""

_NOT_CODE = {
    tokenize.COMMENT,
    tokenize.NL,
    tokenize.NEWLINE,
    tokenize.INDENT,
    tokenize.DEDENT,
    tokenize.ENDMARKER,
}


def _docstring_lines(tree: ast.Module) -> set[int]:
    lines: set[int] = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Module | ast.ClassDef | ast.FunctionDef):
            continue
        first = node.body[0] if node.body else None
        if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
            lines.update(range(first.lineno, (first.end_lineno or first.lineno) + 1))
    return lines


def code_lines(path: Path) -> int:
    """Count lines of code: no blank lines, comments or (in Python) docstrings."""
    text = path.read_text()
    if path.suffix != ".py":
        return sum(
            1 for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")
        )
    code: set[int] = set()
    for token in tokenize.generate_tokens(io.StringIO(text).readline):
        if token.type not in _NOT_CODE:
            code.update(range(token.start[0], token.end[0] + 1))
    return len(code - _docstring_lines(ast.parse(text)))


def _ms(response: httpx.Response) -> float:
    return response.elapsed.total_seconds() * 1000


def _median(values: list[float]) -> float:
    return round(statistics.median(values), 2)


def _offline_check_ms(stack: Stack, token: str, url: str) -> float:
    """Time the verifier's decision in-process, as the edge makes it for every request."""
    jwks = stack.http.get(f"{stack.gateway}/.well-known/jwks.json").raise_for_status().json()
    issuer = jwt.decode(token, options={"verify_signature": False})["iss"]
    trust = TokenTrust(issuer=issuer, audience=NETWORK_AUDIENCE, jwks=jwks)
    verifier, key = Verifier(trust, "toy-repo", JtiCache()), stack.crawler_key()
    times = []
    for _ in range(CHECKS):
        proof = create_proof(key, "GET", url, access_token=token)
        request = EdgeRequest("GET", url, f"License {token}", proof)
        started = time.perf_counter()
        decision = verifier.decide(request)
        times.append((time.perf_counter() - started) * 1000)
        if decision.lane != "token":
            raise DemoError(f"the offline check refused the bot's token ({decision.status})")
    return _median(times)


def _introspect_ms(stack: Stack, token: str) -> float:
    """Time the gateway's ``/introspect`` round trip, as an edge would make it per request."""
    body = {
        "name": "Demo resource server",
        "operator_domain": "crawler.example.org",
        "contact": "mailto:bots@crawler.example.org",
        "jwks_url": "http://crawler.example.org/jwks.json",
    }
    client = stack.http.post(f"{stack.gateway}/register", json=body).raise_for_status().json()
    auth = (client["client_id"], client["client_secret"])
    url = f"{stack.gateway}/olp/toy-repo/introspect"
    data = {"token": token, "resource": FILE}
    responses = [stack.http.post(url, data=data, auth=auth) for _ in range(SAMPLES)]
    answer = responses[0].raise_for_status().json()
    if not answer["permitted"]:
        raise DemoError(f"introspection did not permit the bot's token: {answer.get('reason')}")
    return _median([_ms(response) for response in responses])


def n1_latency(stack: Stack) -> Scene:
    """N1: what checking a token adds to a request, offline and by introspection."""
    scene = Scene("N1", "Added latency per request: offline check vs. introspection")
    token = stack.crawl("open-data", limit=1)["token"]
    url, key = stack.edge["allow"] + FILE, stack.crawler_key()
    token_lane = [
        _ms(stack.http.get(url, headers=licence_headers(token, url, key))) for _ in range(SAMPLES)
    ]
    default_lane = [
        _ms(stack.http.get(url, headers={"User-Agent": BROWSER_UA})) for _ in range(SAMPLES)
    ]
    scene.numbers.update(
        offline_check_ms=_offline_check_ms(stack, token, url),
        edge_token_lane_ms=_median(token_lane),
        edge_default_lane_ms=_median(default_lane),
        introspect_ms=_introspect_ms(stack, token),
    )
    n = scene.numbers
    scene.say(f"The offline check (signature, proof, claims) takes {n['offline_check_ms']} ms")
    scene.say(
        f"A file at the edge: {n['edge_token_lane_ms']} ms with a token, "
        f"{n['edge_default_lane_ms']} ms without (medians of {SAMPLES})"
    )
    scene.say(
        f"Asking the gateway instead (/introspect) takes {n['introspect_ms']} ms per request "
        "on this machine, before any distance between edge and gateway"
    )
    return scene


def n2_adoption_cost(stack: Stack) -> Scene:
    """N2: lines of edge config and verifier code an origin would run."""
    scene = Scene("N2", "Adoption cost for an origin: edge config and verifier code")
    edge = sum(code_lines(stack.root / path) for path in EDGE_CONFIG)
    verifier = sum(code_lines(path) for path in sorted((stack.root / VERIFIER).glob("*.py")))
    shared = sum(code_lines(stack.root / path) for path in SHARED_CHECKS)
    scene.numbers.update(edge_config_lines=edge, verifier_lines=verifier, shared_check_lines=shared)
    scene.say(f"Edge config: {edge} lines of nginx, with all three rules and both lanes")
    scene.say(
        f"Verifier: {verifier} lines of Python, plus {shared} lines of token and proof checks "
        "shared with the bulk channel (blank lines, comments and docstrings not counted)"
    )
    return scene
