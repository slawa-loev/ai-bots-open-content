"""HTTP interface of the gateway.

- ``GET /rsl/{provider}.xml``: the provider's terms as RSL 1.0.
- ``POST /register``: bot check-in (PoC endpoint; OLP leaves registration open).
- ``GET /.well-known/jwks.json``: the keys edges and channels check tokens with.
- ``PUT /admin/bots/{client_id}/revocation``: revoke a bot (needs ``X-Admin-Token``).
  ``GET /revocations``: every revoked bot, for edges and channels to poll (F4).
- ``GET /directory``: where each collection can be fetched (origin, bulk channels).
- ``POST /olp/{provider}/token``, ``/introspect`` and ``/key``: the provider's OLP
  licence server. Its URL is the ``server`` in the provider's RSL document.
- ``POST /reports``: usage receipts from a bulk channel (HTTP Basic with the
  channel's ID and secret). ``GET /reports``: the totals, per bot and collection, and
  ``without_token``: files served without a token, per declared AI bot
  (unverified, not tied to a bot).
- ``POST /giveback/{provider}/commitments``: a bot commits to a give-back offer
  (HTTP Basic with its client ID and secret). ``GET`` lists the provider's
  commitments. ``PUT /admin/giveback/{commitment_id}/fulfilment`` records that a
  commitment was met (needs ``X-Admin-Token``).
- ``GET /ledger?since=N``: the ledger entries after entry N, and the head. Open
  to anyone in the PoC; a pilot would show each party only its own entries.
- ``PUT /admin/providers/{provider}/terms``: replace a provider's terms with the
  YAML (or JSON) in the body (needs ``X-Admin-Token``). Scenario S5.
- ``GET /statements/{provider}``: per bot and collection, the tokens, usage,
  terms versions and give-back, computed from the ledger. Open, like the ledger.
- ``POST /admin/providers/{provider}/takedowns``: take one item down (needs
  ``X-Admin-Token``). ``GET /takedowns?since=N``: the takedown feed, which
  channels poll. ``POST /takedowns/{takedown_id}/confirmations``: a channel
  confirms it removed the item (HTTP Basic with the channel's ID and secret). F5.

Run with ``uvicorn dabgw.gateway.api:create_app --factory``.
"""

import base64
import binascii
import hmac
import os
from collections.abc import Mapping
from http import HTTPStatus
from typing import Annotated
from urllib.parse import unquote_plus

import yaml
from fastapi import APIRouter, Depends, FastAPI, Form, Header, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

from dabgw.crypto.keys import load_private_key
from dabgw.gateway.application.channels import ChannelAuthenticator
from dabgw.gateway.application.errors import GatewayError
from dabgw.gateway.application.giveback import Commitment, GiveBackService
from dabgw.gateway.application.ledger import Ledger
from dabgw.gateway.application.licensing import (
    ClientCredentials,
    Introspection,
    LicensingService,
    Signer,
    TokenRequest,
)
from dabgw.gateway.application.ports import JwksFetcher
from dabgw.gateway.application.registration import (
    RegistrationError,
    RegistrationRequest,
    RegistrationService,
)
from dabgw.gateway.application.reporting import ReportingService
from dabgw.gateway.application.takedowns import TakedownRequest, TakedownService
from dabgw.gateway.application.terms import TermsService
from dabgw.gateway.config import load_config
from dabgw.gateway.connectors.jwks import HttpJwksFetcher
from dabgw.gateway.domain.directory import build_directory, channel_serves, load_channels
from dabgw.spec.directory import Channel, Directory
from dabgw.spec.ledger import GENESIS, LedgerPage
from dabgw.spec.receipts import UsageReport, channel_secret_variable
from dabgw.spec.revocations import RevocationList, RevokedBot
from dabgw.spec.rsl import RSL_MEDIA_TYPE, render_rsl
from dabgw.spec.statements import Statement, build_statement
from dabgw.spec.takedowns import Takedown, TakedownConfirmation, TakedownFeed
from dabgw.terms.registry import TermsRegistry, parse_terms


class RevocationBody(BaseModel):
    """Admin request to revoke a bot: why."""

    reason: str = ""


class CommitBody(BaseModel):
    """A bot's give-back commitment: which collection, which offer."""

    collection: str
    offer: str


class FulfilmentBody(BaseModel):
    """Admin note on how a commitment was met."""

    note: str = ""


def require_admin(request: Request, x_admin_token: Annotated[str | None, Header()] = None) -> None:
    """Dependency of every admin endpoint: 404 when admin is off, 403 on a wrong token."""
    configured = request.app.state.config.admin_token
    if configured is None:
        raise GatewayError(404, "not_found", "admin endpoints are off")
    if x_admin_token is None or not hmac.compare_digest(x_admin_token, configured):
        raise GatewayError(403, "forbidden", "admin token required")


AdminDep = Annotated[None, Depends(require_admin)]


NO_STORE = {"Cache-Control": "no-store", "Pragma": "no-cache"}
FormField = Annotated[str | None, Form()]
HeaderField = Annotated[str | None, Header()]


def basic_credentials(authorization: str | None) -> ClientCredentials | None:
    """Read OLP client credentials from an HTTP Basic header; None if absent or bad.

    OLP form-URL-encodes the client ID and secret before Base64.

    Examples
    --------
    >>> basic_credentials("Basic Ym90LTE6czNjcmV0")
    ClientCredentials(client_id='bot-1', client_secret='s3cret')
    """
    scheme, _, encoded = (authorization or "").partition(" ")
    if scheme.lower() != "basic":
        return None
    try:
        decoded = base64.b64decode(encoded.strip(), validate=True).decode("utf-8")
    except (binascii.Error, UnicodeDecodeError):
        return None
    client_id, colon, secret = decoded.partition(":")
    if not colon:
        return None
    return ClientCredentials(unquote_plus(client_id), unquote_plus(secret))


def _error_response(
    status: int, error: str, description: str, headers: Mapping[str, str] | None = None
) -> JSONResponse:
    body = {"error": error, "error_description": description}
    return JSONResponse(body, status_code=status, headers=headers)


def _gateway_error(_request: Request, exc: GatewayError) -> JSONResponse:
    headers = dict(NO_STORE) if exc.no_store else {}
    if exc.status == HTTPStatus.UNAUTHORIZED and exc.realm:
        headers["WWW-Authenticate"] = f'Basic realm="{exc.realm}"'
    return _error_response(exc.status, exc.error, exc.description, headers)


def _validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
    problems = "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors())
    return _error_response(422, "invalid_request", problems)


def _http_error(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
    # Errors FastAPI raises itself, such as an unknown path: the status phrase is the code.
    code = HTTPStatus(exc.status_code).phrase.lower().replace(" ", "_")
    return _error_response(exc.status_code, code, str(exc.detail), exc.headers)


def _channel_secrets(channels: list[Channel]) -> dict[str, str]:
    """Report secrets of the channels that have one set in the environment."""
    secrets = {c.id: os.environ.get(channel_secret_variable(c.id), "") for c in channels}
    return {channel: secret for channel, secret in secrets.items() if secret}


def _introspection_body(result: Introspection) -> dict[str, object]:
    body: dict[str, object] = {
        "active": result.active,
        "token_type": "License",
        "resource": result.resource,
        "permitted": result.permitted,
    }
    if result.license is not None:
        body["license"] = result.license
    if result.reason is not None:
        body["reason"] = result.reason
    return body


def olp_router(licensing: LicensingService) -> APIRouter:
    """The OLP endpoints of every provider. Errors become OLP JSON via ``_gateway_error``."""
    router = APIRouter(prefix="/olp/{provider}")

    @router.post("/token")
    def token(
        provider: str,
        request: Request,
        grant_type: FormField = None,
        license: FormField = None,  # noqa: A002 - OLP parameter name
        resource: FormField = None,
        authorization: HeaderField = None,
        dpop: HeaderField = None,
    ) -> JSONResponse:
        """Issue a licence token bound to the bot's key."""
        token_request = TokenRequest(
            grant_type=grant_type,
            license=license,
            resource=resource,
            dpop_proof=dpop,
            htu=str(request.url),
        )
        grant = licensing.issue(provider, basic_credentials(authorization), token_request)
        body = {"access_token": grant.access_token, "token_type": "License"}
        return JSONResponse({**body, "expires_in": grant.expires_in}, headers=NO_STORE)

    @router.post("/introspect")
    def introspect(
        provider: str,
        token: FormField = None,
        resource: FormField = None,
        authorization: HeaderField = None,
    ) -> JSONResponse:
        """Say whether a token is active and covers a resource."""
        credentials = basic_credentials(authorization)
        result = licensing.introspect(provider, credentials, token, resource)
        return JSONResponse(_introspection_body(result), headers=NO_STORE)

    @router.post("/key")
    def key(provider: str, authorization: HeaderField = None) -> None:
        """Keys for encrypted content. The PoC has none and always refuses."""
        licensing.key(provider, basic_credentials(authorization))

    return router


def reports_router(reporting: ReportingService) -> APIRouter:
    """Usage reports."""
    router = APIRouter(prefix="/reports")

    @router.post("", status_code=202)
    def post_reports(body: UsageReport, authorization: HeaderField = None) -> dict[str, int]:
        """Take usage receipts from a bulk channel."""
        outcome = reporting.accept(basic_credentials(authorization), body)
        return {"accepted": outcome.accepted, "duplicates": outcome.duplicates}

    @router.get("")
    def get_reports() -> dict[str, object]:
        """Usage totals per provider, collection, channel and bot, and those without a token."""
        return {
            "totals": [total.model_dump() for total in reporting.totals()],
            "without_token": [total.model_dump() for total in reporting.totals_without_token()],
        }

    return router


def giveback_router(giveback: GiveBackService) -> APIRouter:
    """Give-back commitments."""
    router = APIRouter()

    @router.post("/giveback/{provider}/commitments", status_code=201)
    def commit(
        provider: str, body: CommitBody, response: Response, authorization: HeaderField = None
    ) -> Commitment:
        """Commit to a give-back offer. 201 when new, 200 when already committed."""
        credentials = basic_credentials(authorization)
        commitment, created = giveback.commit(provider, credentials, body.collection, body.offer)
        if not created:
            response.status_code = 200
        return commitment

    @router.get("/giveback/{provider}/commitments")
    def commitments(provider: str) -> dict[str, list[Commitment]]:
        """The provider's commitments, oldest first."""
        return {"commitments": giveback.commitments(provider)}

    @router.put("/admin/giveback/{commitment_id}/fulfilment")
    def fulfil(
        commitment_id: str,
        body: FulfilmentBody,
        _admin: AdminDep,
    ) -> Commitment:
        """Record that a commitment was met."""
        return giveback.fulfil(commitment_id, note=body.note)

    return router


def terms_router(terms: TermsService) -> APIRouter:
    """Terms changes, for the provider's administrator."""
    router = APIRouter()

    @router.put("/admin/providers/{provider}/terms")
    async def change_terms(
        provider: str,
        request: Request,
        _admin: AdminDep,
    ) -> dict[str, object]:
        """Replace the provider's terms with the YAML or JSON in the body."""
        try:
            new = parse_terms((await request.body()).decode())
        except (yaml.YAMLError, ValueError) as exc:
            raise GatewayError(400, "invalid_request", f"terms are not valid: {exc}") from exc
        change = terms.change(provider, new)
        return {
            "provider": change.provider,
            "changed": change.changed,
            "previous_version": change.previous_version,
            "version": change.version,
            "collections": change.collections,
        }

    return router


def ledger_router(ledger: Ledger) -> APIRouter:
    """The ledger, for anyone to read and check."""
    router = APIRouter()

    @router.get("/ledger")
    def get_ledger(since: Annotated[int, Query(ge=0)] = 0) -> LedgerPage:
        """Entries after entry ``since``, oldest first, and the newest entry's seq and hash."""
        head = ledger.head()
        return LedgerPage(
            entries=ledger.entries(since),
            head_seq=head.seq if head else 0,
            head_hash=head.hash if head else GENESIS,
        )

    return router


def statements_router(ledger: Ledger, registry: TermsRegistry) -> APIRouter:
    """Statements per provider, computed from the ledger."""
    router = APIRouter()

    @router.get("/statements/{provider}")
    def get_statement(provider: str) -> Statement:
        """What each bot did with the provider's content, up to the ledger's head."""
        if provider not in registry.providers():
            raise GatewayError(404, "invalid_request", f"unknown provider {provider}")
        return build_statement(ledger.entries(), provider)

    return router


def bots_router(registration: RegistrationService) -> APIRouter:
    """Admin changes to bots (revocation) and the revocation list."""
    router = APIRouter()

    @router.put("/admin/bots/{client_id}/revocation")
    def revoke(
        client_id: str,
        body: RevocationBody,
        _admin: AdminDep,
    ) -> RevokedBot:
        """Revoke a bot: no new tokens; edges and channels refuse it once they poll."""
        try:
            return registration.revoke(client_id, reason=body.reason)
        except RegistrationError as exc:
            raise GatewayError(404, "invalid_request", str(exc)) from exc

    @router.get("/revocations")
    def revocations() -> RevocationList:
        """Every revoked bot, oldest first. Open: edges and channels poll it."""
        return RevocationList(revoked=registration.revocations())

    return router


def takedowns_router(takedowns: TakedownService) -> APIRouter:
    """Takedowns: the provider's request, the feed channels poll, their confirmations."""
    router = APIRouter()

    @router.post("/admin/providers/{provider}/takedowns", status_code=201)
    def take_down(
        provider: str,
        body: TakedownRequest,
        response: Response,
        _admin: AdminDep,
    ) -> Takedown:
        """Take an item down. 201 when new, 200 when it was already taken down."""
        takedown, created = takedowns.request(provider, body)
        if not created:
            response.status_code = 200
        return takedown

    @router.get("/takedowns")
    def feed(since: Annotated[int, Query(ge=0)] = 0) -> TakedownFeed:
        """Takedowns after ``since``, oldest first. Open: channels poll it."""
        listed = takedowns.feed(since)
        last_seq = listed[-1].seq if listed else len(takedowns.feed())
        return TakedownFeed(last_seq=last_seq, takedowns=listed)

    @router.post("/takedowns/{takedown_id}/confirmations", status_code=201)
    def confirm(
        takedown_id: str, response: Response, authorization: HeaderField = None
    ) -> TakedownConfirmation:
        """A channel confirms it removed the item. 201 when new, 200 when confirmed before."""
        confirmation, created = takedowns.confirm(takedown_id, basic_credentials(authorization))
        if not created:
            response.status_code = 200
        return confirmation

    return router


def create_app(*, jwks_fetcher: JwksFetcher | None = None) -> FastAPI:
    """Build the gateway app from environment settings.

    ``jwks_fetcher`` replaces the HTTP fetcher for bots' key sets in tests.
    """
    config = load_config()
    registry = TermsRegistry.from_directory(config.terms_dir)
    signing_key = load_private_key(config.signing_key_file)
    ledger = Ledger()
    registration = RegistrationService(
        jwks_fetcher or HttpJwksFetcher(),
        ledger=ledger,
        allowed_jwks_hosts=config.jwks_allowed_hosts,
    )
    signer = Signer(key=signing_key, kid=config.signing_kid, issuer=config.issuer)
    giveback = GiveBackService(registry, registration, ledger)
    licensing = LicensingService(
        registry,
        registration,
        signer,
        ledger=ledger,
        token_lifetime_seconds=config.token_lifetime_seconds,
    )
    channels = load_channels(config.channels_file) if config.channels_file else []
    authenticator = ChannelAuthenticator(_channel_secrets(channels))

    def directory() -> Directory:
        providers = [registry.get(p) for p in registry.providers()]
        return build_directory(providers, channels, gateway_url=config.issuer)

    reporting = ReportingService(
        authenticator,
        licensing.issued_token,
        serves=lambda *key: channel_serves(directory(), *key),
        ledger=ledger,
    )
    takedowns = TakedownService(registry, authenticator, ledger)
    app = FastAPI(title="DAB gateway PoC")
    app.state.config = config
    app.add_exception_handler(GatewayError, _gateway_error)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, _validation_error)  # type: ignore[arg-type]
    app.add_exception_handler(StarletteHTTPException, _http_error)  # type: ignore[arg-type]
    app.include_router(olp_router(licensing))
    app.include_router(reports_router(reporting))
    app.include_router(giveback_router(giveback))
    app.include_router(ledger_router(ledger))
    app.include_router(terms_router(TermsService(registry, ledger)))
    app.include_router(statements_router(ledger, registry))
    app.include_router(bots_router(registration))
    app.include_router(takedowns_router(takedowns))

    @app.get("/rsl/{provider}.xml")
    def rsl(provider: str) -> Response:
        """The provider's licence terms as an RSL 1.0 document."""
        try:
            terms = registry.get(provider)
        except KeyError as exc:
            raise GatewayError(404, "invalid_request", f"unknown provider {provider}") from exc
        return Response(render_rsl(terms), media_type=RSL_MEDIA_TYPE)

    @app.get("/directory")
    def get_directory() -> dict[str, object]:
        """Every collection's access points, the known channels.

        Built per request, so it follows terms changes.
        """
        return directory().model_dump(mode="json")

    @app.post("/register", status_code=201)
    def register(body: RegistrationRequest) -> dict[str, object]:
        """Check a bot in: free and immediate."""
        try:
            result = registration.register(body)
        except RegistrationError as exc:
            # Error code from OAuth dynamic client registration (RFC 7591 section 3.2.2).
            raise GatewayError(400, "invalid_client_metadata", str(exc)) from exc
        return {
            "client_id": result.client_id,
            "client_secret": result.client_secret,
            "key_thumbprints": result.key_thumbprints,
        }

    @app.get("/.well-known/jwks.json")
    def jwks() -> dict[str, object]:
        """The gateway's public token signing keys."""
        return signer.jwks()

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/")
    def index() -> dict[str, str]:
        """Say what answers on this port, for anyone who opens it in a browser."""
        return {"service": app.title, "docs": app.docs_url or "", "openapi": app.openapi_url or ""}

    return app
