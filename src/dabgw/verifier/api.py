"""HTTP interface for nginx's ``auth_request``.

nginx sends a subrequest to ``GET /verify`` with the original request's
``Authorization`` and ``DPoP`` headers, plus ``X-Original-URL`` and
``X-Original-Method``. The answer:

- 200 with ``X-Lane`` (``default`` or ``token``); for the token lane also
  ``X-Bot-Id``. nginx routes on these.
- 401 or 403 with ``WWW-Authenticate: License error=...``. nginx refuses the
  request.

The provider this edge fronts comes from ``DABGW_PROVIDER`` (e.g. ``toy-repo``);
a token must cover ``<provider>/<collection>`` for the collection in the URL.

The verifier polls the gateway's revocation list while it runs (settings in
:mod:`dabgw.spec.revocations`).

Run with ``uvicorn dabgw.verifier.api:create_app --factory``.
"""

import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, Header, Response
from fastapi.responses import JSONResponse

from dabgw.crypto.dpop import JtiCache
from dabgw.spec.revocations import Revocations
from dabgw.spec.trust import load_trust
from dabgw.verifier.application import EdgeRequest, Verifier

logger = logging.getLogger(__name__)

OptionalHeader = Annotated[str | None, Header()]


def create_app(*, revocations: Revocations | None = None) -> FastAPI:
    """Build the verifier app from environment settings.

    ``revocations`` replaces the list from the environment in tests.
    """
    trust = load_trust()
    provider = os.environ.get("DABGW_PROVIDER")
    if not provider:
        raise RuntimeError("environment variable DABGW_PROVIDER is not set")
    revoked = revocations or Revocations.from_environment()
    verifier = Verifier(trust, provider, replay_cache=JtiCache(), revoked=revoked)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        with revoked.polling():
            yield

    app = FastAPI(title="DAB gateway PoC edge verifier", lifespan=lifespan)

    @app.get("/verify")
    def verify(
        x_original_url: OptionalHeader = None,
        x_original_method: OptionalHeader = None,
        authorization: OptionalHeader = None,
        dpop: OptionalHeader = None,
    ) -> Response:
        if not x_original_url:
            return JSONResponse({"error": "X-Original-URL header missing"}, status_code=400)
        decision = verifier.decide(
            EdgeRequest(
                method=x_original_method or "GET",
                url=x_original_url,
                authorization=authorization,
                dpop=dpop,
            )
        )
        if decision.lane is None:
            logger.info("refused %s: %s", x_original_url, decision.description)
            return JSONResponse(
                {"error": decision.error, "error_description": decision.description},
                status_code=decision.status,
                headers={"WWW-Authenticate": decision.www_authenticate()},
            )
        headers: dict[str, str] = {"X-Lane": decision.lane}
        if decision.bot_id is not None:
            headers["X-Bot-Id"] = decision.bot_id
        return Response(status_code=200, headers=headers)

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    return app
