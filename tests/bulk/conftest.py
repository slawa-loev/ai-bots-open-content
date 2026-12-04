"""Fixtures for serving tests: a harvested snapshot and tokens for the channel."""

import hashlib
from datetime import UTC, datetime

import pytest

from dabgw.bulk.domain import Change, Manifest
from dabgw.bulk.persistence.files import FileSnapshotStore
from dabgw.crypto.dpop import create_proof
from dabgw.crypto.keys import generate_key, public_jwk
from dabgw.spec.index import IndexItem
from dabgw.spec.tokens import NETWORK_AUDIENCE, TokenTrust, issue_license_token
from support import ISSUER, bot_confirmation, license_claims

CONTENT = b"a,b\n1,2\n"
HARVESTED = datetime(2026, 1, 2, tzinfo=UTC)


@pytest.fixture
def issuer_key():
    return generate_key()


@pytest.fixture
def trust(issuer_key):
    jwks = {"keys": [public_jwk(issuer_key, kid="issuer-1")]}
    return TokenTrust(issuer=ISSUER, audience=NETWORK_AUDIENCE, jwks=jwks)


@pytest.fixture
def store(tmp_path):
    """A store after one harvest of toy-repo/open-data with one file, a.csv."""
    sha = hashlib.sha256(CONTENT).hexdigest()
    store = FileSnapshotStore(tmp_path / "bulk")
    store.put_object(sha, CONTENT)
    item = IndexItem(
        pid="pid:a",
        path="/files/open-data/a.csv",
        media_type="text/csv",
        size=len(CONTENT),
        sha256=sha,
        licence="https://creativecommons.org/licenses/by/4.0/",
        modified=HARVESTED,
    )
    store.append_changes(
        "toy-repo",
        "open-data",
        [Change(seq=1, op="create", path=item.path, sha256=sha, at=HARVESTED)],
    )
    store.save_manifest(
        Manifest(
            provider="toy-repo",
            collection="open-data",
            channel="surf",
            origin="http://origin:8080",
            licence=item.licence,
            harvested_at=HARVESTED,
            last_seq=1,
            items=[item],
        )
    )
    return store


@pytest.fixture
def bot_key():
    return generate_key()


@pytest.fixture
def make_token(issuer_key, bot_key):
    """Sign a token bound to ``bot_key``; keyword arguments override claims."""

    def _make(**overrides) -> str:
        fields = {
            "sub": "bot-1",
            "client_id": "bot-1",
            "cnf": bot_confirmation(bot_key),
            **overrides,
        }
        return issue_license_token(license_claims(**fields), issuer_key, kid="issuer-1")

    return _make


@pytest.fixture
def auth(bot_key):
    """Headers a bot sends for a GET of ``url`` with ``token``."""

    def _auth(url: str, token: str) -> dict[str, str]:
        proof = create_proof(bot_key, "GET", url, access_token=token)
        return {"Authorization": f"License {token}", "DPoP": proof}

    return _auth
