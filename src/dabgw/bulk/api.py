"""HTTP interface of the bulk channel.

Paths, relative to the channel's base URL (``http://bulk:8000``):

``GET /{provider}/{collection}/manifest.json``
    The collection's manifest. Open.
``GET /{provider}/{collection}/changes.json?since=<seq>``
    The change feed after ``seq``. Needs a token.
``GET /{provider}/files/{collection}/{name}``
    A file, at the origin's path under the provider. The ``ETag`` is the
    file's SHA-256 and ``Link: <origin URL>; rel="canonical"`` names the same
    file at the origin, followed by ``<licence URL>; rel="license"``, the
    item's own licence (a PoC addition, RSL 1.0 does not define it). With a
    token the file is counted for the bot; without one it is counted for the AI
    bot the ``User-Agent`` names (none, for a browser). That name is a claim,
    so it is reported apart from checked-in bots. The rate limit for requests
    without a token lives in the proxy in front of the channel
    (``edge/channel/channel.conf``), not here. A removed file is 410, a file never held 404.

A token goes in ``Authorization: License <token>`` with a ``DPoP`` proof, as at
the edge. A 401 carries ``WWW-Authenticate: License error=...``.

The channel counts the files it serves and reports them to the gateway every
``REPORT_INTERVAL_SECONDS`` and once at shutdown (``dabgw.bulk.application.usage``).

Settings: the trust variables of :mod:`dabgw.spec.trust`, with
``DABGW_AUDIENCE=urn:dabgw:network:surf``, and:

``DABGW_BULK_STORE``
    The directory the harvest writes to.
``DABGW_REPORTS_URL``
    The gateway's ``/reports``, e.g. ``http://gateway:8000/reports``. Unset
    means the channel does not report usage.
``DABGW_CHANNEL_ID``
    This channel's ID in the directory. Default ``surf``.
``DABGW_CHANNEL_SECRET_<ID>``
    The report secret, e.g. ``DABGW_CHANNEL_SECRET_SURF``. Needed when
    ``DABGW_REPORTS_URL`` is set.
``DABGW_REPORT_INTERVAL_SECONDS``
    Seconds between reports. Default 10.

``DABGW_TAKEDOWNS_URL``
    The gateway's ``/takedowns``, e.g. ``http://gateway:8000/takedowns``. Unset
    means the channel does not apply takedowns (F5). Confirmations use the
    report secret.
``DABGW_TAKEDOWNS_INTERVAL_SECONDS``
    Seconds between polls of the takedown feed. Default 30.

and the revocation list settings of :mod:`dabgw.spec.revocations`. The
channel refuses tokens of revoked bots once it has polled the list.

Run with ``uvicorn dabgw.bulk.api:create_app --factory``.
"""

import logging
import os
import threading
from collections.abc import AsyncIterator, Callable, Iterator
from contextlib import (
    AbstractAsyncContextManager,
    ExitStack,
    asynccontextmanager,
    contextmanager,
)
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Any

import httpx
from fastapi import FastAPI, Header, Query, Request
from fastapi.responses import FileResponse, JSONResponse, Response

from dabgw.bulk.application.serving import BotRequest, ServedFile, ServeError, SnapshotServer
from dabgw.bulk.application.takedowns import TakedownApplier
from dabgw.bulk.application.usage import UsageFlusher, UsageMeter
from dabgw.bulk.connectors.reports import HttpUsageReporter
from dabgw.bulk.connectors.takedowns import HttpTakedownSource
from dabgw.bulk.persistence.files import FileSnapshotStore
from dabgw.crypto.dpop import JtiCache
from dabgw.spec.agents import declared_ai_bot
from dabgw.spec.receipts import channel_secret_variable
from dabgw.spec.revocations import Revocations
from dabgw.spec.tokens import license_challenge
from dabgw.spec.trust import load_trust

logger = logging.getLogger(__name__)

OptionalHeader = Annotated[str | None, Header()]

REPORT_INTERVAL_SECONDS = 10.0
TAKEDOWN_INTERVAL_SECONDS = 30.0


def _require(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"environment variable {name} is not set")
    return value


def _from_environment() -> tuple[SnapshotServer, "Background"]:
    store = FileSnapshotStore(Path(_require("DABGW_BULK_STORE")))
    trust = load_trust()
    revocations = Revocations.from_environment()
    reports_url = os.environ.get("DABGW_REPORTS_URL")
    meter = flusher = None
    if reports_url:
        channel_id = os.environ.get("DABGW_CHANNEL_ID", "surf")
        reporter = HttpUsageReporter(
            httpx.Client(timeout=5),
            reports_url,
            channel_id=channel_id,
            secret=_require(channel_secret_variable(channel_id)),
        )
        meter = UsageMeter(channel_id)
        flusher = UsageFlusher(meter, reporter)
    server = SnapshotServer(store, trust, JtiCache(), meter=meter, revoked=revocations)
    return server, Background.from_environment(store, revocations, flusher)


def _takedowns_from_environment(store: FileSnapshotStore) -> TakedownApplier | None:
    url = os.environ.get("DABGW_TAKEDOWNS_URL")
    if not url:
        return None
    channel_id = os.environ.get("DABGW_CHANNEL_ID", "surf")
    source = HttpTakedownSource(
        httpx.Client(timeout=5),
        url,
        channel_id=channel_id,
        secret=_require(channel_secret_variable(channel_id)),
    )
    return TakedownApplier(store, source)


def _run_every(interval: float, action: Callable[[], object], stop: threading.Event) -> None:
    while not stop.wait(interval):
        try:
            action()
        except Exception:  # keep going after a bug in one run
            logger.exception("%s failed", getattr(action, "__qualname__", action))


@contextmanager
def _every(
    interval: float, action: Callable[[], object], *, at_end: bool = False
) -> Iterator[None]:
    """Run ``action`` every ``interval`` seconds while the block runs, and once at the end if asked."""
    stop = threading.Event()
    thread = threading.Thread(target=_run_every, args=(interval, action, stop), daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join()
        if at_end:
            action()


@dataclass(frozen=True)
class Background:
    """What the channel does while it runs, beside answering requests. None means off."""

    revocations: Revocations | None = None
    flusher: UsageFlusher | None = None
    report_interval: float = REPORT_INTERVAL_SECONDS
    takedowns: TakedownApplier | None = None
    takedown_interval: float = TAKEDOWN_INTERVAL_SECONDS

    @classmethod
    def from_environment(
        cls, store: FileSnapshotStore, revocations: Revocations, flusher: UsageFlusher | None
    ) -> "Background":
        """Build from the settings in the module docstring."""
        return cls(
            revocations=revocations,
            flusher=flusher,
            report_interval=float(
                os.environ.get("DABGW_REPORT_INTERVAL_SECONDS", REPORT_INTERVAL_SECONDS)
            ),
            takedowns=_takedowns_from_environment(store),
            takedown_interval=float(
                os.environ.get("DABGW_TAKEDOWNS_INTERVAL_SECONDS", TAKEDOWN_INTERVAL_SECONDS)
            ),
        )

    def running(self, stack: ExitStack) -> None:
        """Start each task in ``stack``; closing the stack stops them."""
        if self.revocations is not None:
            stack.enter_context(self.revocations.polling())
        if self.flusher is not None:
            stack.enter_context(_every(self.report_interval, self.flusher.flush, at_end=True))
        if self.takedowns is not None:
            stack.enter_context(_every(self.takedown_interval, self.takedowns.poll))


def _lifespan(background: Background) -> Callable[[FastAPI], AbstractAsyncContextManager[None]]:
    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        with ExitStack() as stack:
            background.running(stack)
            yield

    return lifespan


def _refusal(error: ServeError) -> JSONResponse:
    headers = {}
    if error.status == 401:  # noqa: PLR2004 - HTTP status
        headers["WWW-Authenticate"] = license_challenge(error.error, error.description)
    return JSONResponse(
        {"error": error.error, "error_description": error.description},
        status_code=error.status,
        headers=headers,
    )


def _links(served: ServedFile) -> str:
    """The ``Link`` header: the origin URL, and the item's own licence if it has one.

    ``rel="license"`` per item is a PoC addition, not defined by RSL 1.0. The
    origin's edge sends the same link.
    """
    links = [f'<{served.canonical}>; rel="canonical"']
    if served.item.licence is not None:
        links.append(f'<{served.item.licence}>; rel="license"')
    return ", ".join(links)


def _answer(call: Callable[[], Response | dict[str, Any]]) -> Response | dict[str, Any]:
    try:
        return call()
    except ServeError as error:
        logger.info("refused: %s", error.description)
        return _refusal(error)


def create_app(
    server: SnapshotServer | None = None, *, background: Background | None = None
) -> FastAPI:
    """Build the channel app; without ``server``, from environment settings.

    ``background`` is what runs beside the requests (usage reports, polls);
    tests pass their own.
    """
    if server is None:
        server, background = _from_environment()
    snapshots = server

    app = FastAPI(
        title="DAB gateway PoC bulk channel",
        lifespan=_lifespan(background or Background()),
    )

    def bot_request(request: Request, authorization: str | None, dpop: str | None) -> BotRequest:
        return BotRequest(
            method=request.method,
            url=str(request.url),
            authorization=authorization,
            dpop=dpop,
            declared_agent=declared_ai_bot(request.headers.get("user-agent", "")),
        )

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/{provider}/{collection}/manifest.json", response_model=None)
    def manifest(provider: str, collection: str) -> Response | dict[str, Any]:
        return _answer(lambda: snapshots.manifest(provider, collection).model_dump(mode="json"))

    @app.get("/{provider}/{collection}/changes.json", response_model=None)
    def changes(
        provider: str,
        collection: str,
        request: Request,
        since: Annotated[int, Query(ge=0)] = 0,
        authorization: OptionalHeader = None,
        dpop: OptionalHeader = None,
    ) -> Response | dict[str, Any]:
        bot = bot_request(request, authorization, dpop)
        return _answer(
            lambda: snapshots.changes(provider, collection, bot, since=since).model_dump(
                mode="json"
            )
        )

    @app.get("/{provider}/files/{name:path}", response_model=None)
    def file(
        provider: str,
        name: str,
        request: Request,
        authorization: OptionalHeader = None,
        dpop: OptionalHeader = None,
    ) -> Response | dict[str, Any]:
        bot = bot_request(request, authorization, dpop)

        def serve() -> Response:
            served = snapshots.file(provider, f"/files/{name}", bot)
            return FileResponse(
                served.path,
                media_type=served.item.media_type,
                headers={
                    "ETag": f'"{served.item.sha256}"',
                    "Link": _links(served),
                },
            )

        return _answer(serve)

    return app
