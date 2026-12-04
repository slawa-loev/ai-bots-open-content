"""Shared setup for end-to-end tests against the Docker stack.

These tests need the stack running (``just up``) and ``DABGW_E2E=1`` in the
environment; ``just e2e`` sets it. Without it they skip.
"""

import json
import os
import subprocess
import time
import uuid
from collections.abc import Callable
from pathlib import Path

import httpx
import pytest
from cryptography.hazmat.primitives.asymmetric import ec

from dabgw.crypto.keys import load_private_key
from dabgw.spec.tokens import issue_license_token
from support import bot_confirmation, license_claims

ORIGIN_URL = os.environ.get("DABGW_E2E_ORIGIN", "http://localhost:8080")
BULK_URL = os.environ.get("DABGW_E2E_BULK", "http://localhost:8090")
GATEWAY_URL = os.environ.get("DABGW_E2E_GATEWAY", "http://localhost:8100")
ISSUER_KEY = Path(__file__).parents[2] / "var" / "keys" / "issuer.key.pem"
ADMIN_ENV = Path(__file__).parents[2] / "var" / "keys" / "admin.env"


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    if os.environ.get("DABGW_E2E") == "1":
        return
    skip = pytest.mark.skip(reason="set DABGW_E2E=1 and run `just up` first")
    for item in items:
        if "e2e" in item.keywords:
            item.add_marker(skip)


@pytest.fixture
def origin():
    with httpx.Client(base_url=ORIGIN_URL, timeout=5) as client:
        yield client


@pytest.fixture
def bulk():
    with httpx.Client(base_url=BULK_URL, timeout=5) as client:
        yield client


@pytest.fixture
def mint_token() -> Callable[..., str]:
    """Mint a licence token with the hand-made issuer key, as M2's gateway will.

    Each token gets its own bot ID, so tests do not share a rate-limit bucket.
    """
    issuer_key = load_private_key(ISSUER_KEY)

    def _mint(
        bot_key: ec.EllipticCurvePrivateKey,
        *,
        aud: tuple[str, ...] = ("urn:dabgw:network:surf",),
        collections: tuple[str, ...] = ("toy-repo/open-data",),
    ) -> str:
        now = int(time.time())
        bot_id = f"e2e-bot-{uuid.uuid4().hex[:8]}"
        claims = license_claims(
            iss="http://gateway:8000",
            sub=bot_id,
            client_id=bot_id,
            aud=list(aud),
            collections=list(collections),
            iat=now,
            exp=now + 300,
            jti=f"{bot_id}-{now}",
            terms_version="sha256:e2e",
            cnf=bot_confirmation(bot_key),
        )
        return issue_license_token(claims, issuer_key, kid="issuer-1")

    return _mint


@pytest.fixture
def admin():
    """A client for the gateway's admin endpoints, with the token from ``just keys``."""
    token = ADMIN_ENV.read_text().strip().partition("=")[2]
    headers = {"X-Admin-Token": token}
    with httpx.Client(base_url=GATEWAY_URL, headers=headers, timeout=10) as client:
        yield client


@pytest.fixture
def taken_down() -> Callable[[str], int]:
    """Count the gateway's takedowns in a collection (F5 removes items from the snapshot)."""

    def _count(collection: str) -> int:
        feed = httpx.get(f"{GATEWAY_URL}/takedowns", timeout=5).raise_for_status().json()
        return sum(1 for t in feed["takedowns"] if t["collection"] == collection)

    return _count


def _compose(*args: str) -> subprocess.CompletedProcess[str]:
    command = ["docker", "compose", *args]
    return subprocess.run(  # noqa: S603 - fixed command, test input only
        command, capture_output=True, text=True, timeout=120, check=False
    )


@pytest.fixture
def harvest() -> Callable[..., tuple[int, list[dict]]]:
    """Run the bulk harvest like ``just harvest``: then reload the edge's redirect maps.

    Returns the exit code and the harvest's JSON lines.
    """

    def _harvest(*args: str) -> tuple[int, list[dict]]:
        result = _compose("run", "--rm", "--no-deps", "--quiet-pull", "harvest", *args)
        _compose("exec", "-T", "origin", "nginx", "-s", "reload")
        return result.returncode, [json.loads(line) for line in result.stdout.splitlines()]

    return _harvest
