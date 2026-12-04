"""Record what a bot sends and gets back, one step at a time (the crawl trace).

Each step becomes one JSON object, and with a sink one line of a JSON Lines
file. A step holds:

- ``step`` and ``name``: its number and the step command (``just step <name>``);
- ``request``: method, URL, headers and body;
- ``response``: status, headers and body;
- ``decoded``: the licence token and DPoP proof, header and claims, if the
  request or response carries them. They are decoded for reading only; the
  signature is not checked here;
- ``edge``: the lane and rule the edge reports (``X-Edge-Lane``,
  ``X-Edge-Rule``);
- ``reproduce``: the command that runs the step again;
- ``note``: anything else, such as the number of retries.

Secrets are redacted: the HTTP Basic credentials and ``client_secret``. The
licence token stays: it is bound to the bot's key, so it is of no use without
that key, and it lives five minutes.

Bodies are kept as JSON or form fields when they are, as text up to
``TEXT_LIMIT`` characters when they are text, and as size and SHA-256 otherwise.
"""

import hashlib
import json
from typing import Any, TextIO
from urllib.parse import parse_qsl

import httpx
import jwt

REDACTED = "<redacted>"
TEXT_LIMIT = 2000
SECRET_FIELDS = frozenset({"client_secret"})
TEXT_TYPES = ("application/xml", "application/rsl+xml")


def decode_jwt(token: str) -> dict[str, Any]:
    """Return a JWT's header and claims, without checking the signature.

    Examples
    --------
    >>> decode_jwt("nope")
    {'error': 'not a JWT'}
    """
    try:
        header = jwt.get_unverified_header(token)
        claims = jwt.decode(token, options={"verify_signature": False})
    except jwt.PyJWTError:
        return {"error": "not a JWT"}
    return {"header": header, "claims": claims}


def _redact(data: Any) -> Any:
    if isinstance(data, dict):
        return {key: REDACTED if key in SECRET_FIELDS else value for key, value in data.items()}
    return data


def _headers(headers: httpx.Headers) -> dict[str, str]:
    shown = dict(headers.items())
    if shown.get("authorization", "").lower().startswith("basic "):
        shown["authorization"] = f"Basic {REDACTED}"
    return shown


def _body(content: bytes, content_type: str | None) -> Any:
    if not content:
        return None
    media = (content_type or "").split(";")[0].strip().lower()
    is_json = media == "application/json" or media.endswith("+json")
    if is_json:
        try:
            return _redact(json.loads(content))
        except ValueError:
            pass  # shown as text below
    if media == "application/x-www-form-urlencoded":
        return _redact(dict(parse_qsl(content.decode())))
    if is_json or media.startswith("text/") or media in TEXT_TYPES:
        text = content.decode(errors="replace")
        if len(text) <= TEXT_LIMIT:
            return text
        return f"{text[:TEXT_LIMIT]}\n… ({len(content)} bytes in all)"
    return {"bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}


def _decoded(request: httpx.Request, response_body: Any) -> dict[str, Any]:
    decoded: dict[str, Any] = {}
    authorization = request.headers.get("Authorization", "")
    if authorization.startswith("License "):
        decoded["licence_token"] = decode_jwt(authorization.removeprefix("License "))
    if isinstance(response_body, dict) and isinstance(response_body.get("access_token"), str):
        decoded["licence_token"] = decode_jwt(response_body["access_token"])
    if proof := request.headers.get("DPoP"):
        decoded["dpop_proof"] = decode_jwt(proof)
    return decoded


def record(response: httpx.Response) -> dict[str, Any]:
    """A read response as a step without its number and name: request, response, decoded, edge."""
    request = response.request
    request.read()  # a request httpx built to follow a redirect has not been read yet
    body = _body(response.content, response.headers.get("Content-Type"))
    recorded: dict[str, Any] = {
        "request": {
            "method": request.method,
            "url": str(request.url),
            "headers": _headers(request.headers),
            "body": _body(request.content, request.headers.get("Content-Type")),
        },
        "response": {
            "status": response.status_code,
            "headers": _headers(response.headers),
            "body": body,
        },
        "decoded": _decoded(request, body),
    }
    lane, rule = response.headers.get("X-Edge-Lane"), response.headers.get("X-Edge-Rule")
    if lane or rule:
        recorded["edge"] = {"lane": lane, "rule": rule}
    return recorded


class Trace:
    """The steps of one bot run, in order; with a sink, also written as JSON lines.

    ``start`` is the number of steps already recorded elsewhere, so a step run
    again with ``just step`` continues the numbering of the saved trace.
    """

    def __init__(self, sink: TextIO | None = None, *, start: int = 0) -> None:
        self.steps: list[dict[str, Any]] = []
        self._sink = sink
        self._start = start

    def _emit(self, step: dict[str, Any]) -> dict[str, Any]:
        self.steps.append(step)
        if self._sink is not None:
            self._sink.write(json.dumps(step) + "\n")
            self._sink.flush()
        return step

    def _number(self) -> int:
        return self._start + len(self.steps) + 1

    def add(
        self, name: str, response: httpx.Response, *, reproduce: str, note: str | None = None
    ) -> dict[str, Any]:
        """Record one request and its response. Returns the step."""
        step: dict[str, Any] = {"step": self._number(), "name": name, **record(response)}
        step["reproduce"] = reproduce
        if note:
            step["note"] = note
        return self._emit(step)

    def note(self, name: str, text: str, *, reproduce: str) -> dict[str, Any]:
        """Record a step that sent no request, e.g. one that was skipped."""
        return self._emit(
            {"step": self._number(), "name": name, "note": text, "reproduce": reproduce}
        )
