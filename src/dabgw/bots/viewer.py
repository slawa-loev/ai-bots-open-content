"""Gateway viewer: a web page that shows the gateway's work to people new to it.

1. Bots: the checked-in and the not-checked-in bot run against the same
   collection under the same edge rule (S1, S2, S3, S6, F2). The page replays
   each bot's requests one by one: where each went, what came back and why.
2. Provider: what the gateway tells the provider (statement, recent ledger
   entries, takedowns), with the statement checked against the ledger as
   ``just statement`` does.

It runs in the Docker network (http://localhost:8095), where the RSL URLs
resolve, with the crawler's key. Each checked-in run registers a new bot.

Endpoints:

``GET /``
    The page.
``GET /api/options``
    The edge ports, the collections in the terms, the User-Agents the
    not-checked-in bot can send, and the providers.
``POST /api/run``
    Run one bot to the end: ``{"bot", "origin", "collection", "limit",
    "user_agent", "giveback"}``. Answers a summary, every request it sent
    (redirects included) with its response as the crawl trace records it
    (:func:`dabgw.bots.trace.record`), and an error, if any.
``GET /api/provider/{provider}``
    The provider's statement, whether it follows from the ledger, recent
    ledger entries and the provider's takedowns.

PoC only: no login. Compose publishes it on localhost only.
"""

import argparse
import os
from collections.abc import Callable
from contextlib import AbstractContextManager
from dataclasses import asdict
from importlib import resources
from pathlib import Path
from typing import Annotated, Any, Literal

import httpx
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import AfterValidator, BaseModel, Field

from dabgw.bots import not_checked_in
from dabgw.bots.checked_in import (
    BotIdentity,
    CrawlError,
    CrawlSession,
    SessionState,
    add_identity_arguments,
    identity_from,
)
from dabgw.bots.trace import record
from dabgw.spec.ledger import LedgerPage
from dabgw.spec.statements import Statement, check_statement
from dabgw.spec.takedowns import TakedownFeed
from dabgw.terms.registry import TermsRegistry

# The origin's three front servers, one per edge rule (edge/nginx/conf.d/edge.conf).
ORIGINS = [
    {"url": "http://origin:8080", "rule": "allow"},
    {"url": "http://origin:8081", "rule": "throttle"},
    {"url": "http://origin:8082", "rule": "block"},
]
BROWSER_USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 15_0) Firefox/140.0"
# What the not-checked-in bot may call itself: a declared AI bot, or a browser (F2).
USER_AGENTS = [
    {"label": "GPTBot: declares itself an AI bot", "value": not_checked_in.DEFAULT_USER_AGENT},
    {"label": "Browser: a bot that hides its name (F2)", "value": BROWSER_USER_AGENT},
]
RECENT_ENTRIES = 15


def _known_origin(url: str) -> str:
    """Accept only the origin's three ports, so the viewer fetches nothing else."""
    if url not in {o["url"] for o in ORIGINS}:
        raise ValueError("not one of the origin's ports")
    return url


KnownOrigin = Annotated[str, AfterValidator(_known_origin)]


class RunRequest(BaseModel):
    """Body of ``POST /api/run``."""

    bot: Literal["checked_in", "not_checked_in"]
    origin: KnownOrigin
    collection: str
    limit: int = Field(default=10, ge=1, le=100)
    user_agent: str | None = None
    giveback: bool = False


def _row(response: httpx.Response) -> dict[str, Any]:
    """One request a bot sent and how it was answered, in full and in short."""
    response.read()  # a response hook runs before the body is read
    request = response.request
    return {
        **record(response),
        "method": request.method,
        "url": str(request.url),
        "status": response.status_code,
        "host": request.url.netloc.decode(),
        "token": request.headers.get("Authorization", "").startswith("License "),
        "lane": response.headers.get("X-Edge-Lane"),
        "location": response.headers.get("Location"),
    }


def _run_bot(client: httpx.Client, bot: BotIdentity, body: RunRequest) -> dict[str, Any]:
    """Run one bot to the end and record every answer it got, each redirect included."""
    rows: list[dict[str, Any]] = []
    hooks, follow = client.event_hooks, client.follow_redirects
    client.event_hooks = {**hooks, "response": [*hooks["response"], lambda r: rows.append(_row(r))]}
    # A bot that does not check in follows redirects, as HTTP clients do by default.
    client.follow_redirects = follow or body.bot == "not_checked_in"
    summary: dict[str, Any] | None = None
    error = None
    try:
        if body.bot == "not_checked_in":
            start = f"{body.origin}/files/{body.collection}/"
            agent = body.user_agent or not_checked_in.DEFAULT_USER_AGENT
            summary = asdict(
                not_checked_in.crawl(client, start, user_agent=agent, limit=body.limit)
            )
        else:
            state = SessionState(origin=body.origin, collection=body.collection, limit=body.limit)
            report = CrawlSession(client, bot, state).run(giveback=body.giveback)
            summary = asdict(report)
            del summary["token"]
    except (CrawlError, httpx.HTTPError) as exc:
        error = str(exc)
    finally:
        client.event_hooks, client.follow_redirects = hooks, follow
    return {"bot": body.bot, "summary": summary, "requests": rows, "error": error}


def _provider_view(
    open_client: Callable[[], AbstractContextManager[httpx.Client]], gateway: str, provider: str
) -> dict[str, Any] | JSONResponse:
    """What the gateway tells ``provider``; the gateway's own status if it refuses."""
    try:
        with open_client() as client:
            return _provider_answer(client, gateway, provider)
    except httpx.HTTPStatusError as exc:
        return JSONResponse({"error": exc.response.text}, status_code=exc.response.status_code)


def _provider_answer(client: httpx.Client, gateway: str, provider: str) -> dict[str, Any]:
    """What the gateway tells ``provider``, and whether its statement follows from the ledger."""
    statement = Statement.model_validate_json(_got(client, f"{gateway}/statements/{provider}"))
    page = LedgerPage.model_validate_json(_got(client, f"{gateway}/ledger"))
    feed = TakedownFeed.model_validate_json(_got(client, f"{gateway}/takedowns"))
    own = [e for e in page.entries if e.provider in (provider, None)]
    return {
        "statement": statement.model_dump(mode="json"),
        "check": check_statement(statement, page, provider),
        "ledger": {
            "entries": len(page.entries),
            "head_seq": page.head_seq,
            "recent": [
                e.model_dump(mode="json", exclude={"prev_hash", "hash"})
                for e in own[-RECENT_ENTRIES:]
            ],
        },
        "takedowns": [t.model_dump(mode="json") for t in feed.takedowns if t.provider == provider],
    }


def _got(client: httpx.Client, url: str) -> bytes:
    response = client.get(url)
    response.raise_for_status()
    return response.content


def _default_identity() -> BotIdentity:
    parser = argparse.ArgumentParser()
    add_identity_arguments(parser)
    key_file = os.environ.get("DABGW_BOT_KEY_FILE", "/keys/crawler.key.pem")
    return identity_from(parser.parse_args(["--key-file", key_file]))


def _collections(registry: TermsRegistry) -> list[str]:
    return [c.id for p in registry.providers() for c in registry.get(p).collections]


def _registry(terms_dir: Path | None) -> TermsRegistry:
    directory = terms_dir or Path(os.environ.get("DABGW_TERMS_DIR", "fixtures/terms"))
    return TermsRegistry.from_directory(directory)


def create_app(
    identity: BotIdentity | None = None,
    http: Callable[[], AbstractContextManager[httpx.Client]] | None = None,
    terms_dir: Path | None = None,
) -> FastAPI:
    """Build the viewer app. Defaults come from the environment, as in the stack."""
    gateway = os.environ.get("DABGW_GATEWAY_URL", "http://gateway:8000")
    bot = identity or _default_identity()
    open_client = http or (lambda: httpx.Client(timeout=10))
    registry = _registry(terms_dir)
    options = {
        "origins": ORIGINS,
        "collections": _collections(registry),
        "user_agents": USER_AGENTS,
        "providers": registry.providers(),
    }
    page = resources.files("dabgw.bots").joinpath("viewer.html").read_text()
    app = FastAPI(title="Gateway viewer")

    @app.get("/", response_class=HTMLResponse)
    def index() -> str:
        return page

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/api/options")
    def get_options() -> dict[str, Any]:
        return options

    @app.post("/api/run")
    def run(body: RunRequest) -> dict[str, Any]:
        with open_client() as client:
            return _run_bot(client, bot, body)

    @app.get("/api/provider/{provider}", response_model=None)
    def provider_view(provider: str) -> dict[str, Any] | JSONResponse:
        return _provider_view(open_client, gateway, provider)

    return app
