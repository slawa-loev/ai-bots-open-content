"""Checked-in bot (S1): reads the origin's terms, checks in and fetches with a token.

The path (doc 10, scenario S1):

1. Read ``/robots.txt`` and follow its ``License:`` line to the RSL document.
2. Pick the ``<content>`` that covers the collection, and its first licence.
3. Check in at the gateway (``/register``) with a JWKS on the operator's domain.
4. Ask the content's licence server for a token (OLP ``/token``), with a DPoP
   proof made with the bot's key.
5. If the content names a JSON ``<alternate>``, read that bulk channel manifest
   and fetch the files from the channel. Otherwise, or if the channel has no
   manifest, fetch them from the origin. ``--origin-only`` skips the channel.
6. Send every file request with ``Authorization: License <token>`` and a fresh
   DPoP proof. The same token works at the origin and at the channel.

Run it inside the Docker network, where the RSL URLs resolve:

    docker compose run --rm crawler http://origin:8082 open-data --limit 20

Each step is a method of ``CrawlSession``, named as in ``just step <name>``:
``robots``, ``rsl``, ``metadata``, ``register``, ``token``, ``channel`` and
``fetch``. With ``--trace DIR`` the crawler writes every step's request and
response to ``DIR/steps.jsonl`` (see ``dabgw.bots.trace``) and what it knows at
the end to ``DIR/session.json``, so ``just step`` can run any step again.

The crawler is polite: on a 429 it waits for ``Retry-After`` (in seconds,
capped at 10) and tries the same file again, up to three times.

Assumptions: ``/register`` sits on the host that serves the RSL document; the
crawler takes the first licence offered; the run is shorter than the token
lifetime, so the crawler does not renew its token; a JSON alternate is a bulk
channel manifest, and the channel serves files as the manifest's docstring says.
"""

import argparse
import base64
import json
import os
import time
from collections import Counter
from collections.abc import Callable
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote_plus, urljoin

import httpx
from cryptography.hazmat.primitives.asymmetric import ec
from pydantic import BaseModel, ConfigDict

from dabgw.bots.trace import Trace
from dabgw.bulk.domain import Manifest
from dabgw.crypto.dpop import create_proof
from dabgw.crypto.keys import load_private_key
from dabgw.spec.directory import Directory, DirectoryEntry
from dabgw.spec.index import CollectionIndex, IndexItem
from dabgw.spec.retry import get_with_retry
from dabgw.spec.rsl import RslContent, RslDocument, license_xml, parse_rsl
from dabgw.terms.matching import path_matches

OPERATOR_DOMAIN = "crawler.example.org"
DEFAULT_USER_AGENT = "ExampleCrawler/1.0 (+http://crawler.example.org/)"
MANIFEST_TYPE = "application/json"


class CrawlError(Exception):
    """A step of the crawl failed; the message names the step."""


@dataclass(frozen=True)
class BotIdentity:
    """Who the bot says it is, and the key it proves that with."""

    name: str
    operator_domain: str
    contact: str
    jwks_url: str
    key: ec.EllipticCurvePrivateKey


@dataclass(frozen=True)
class CrawlReport:
    """The bot's client ID, the final status count per file, and the token it used.

    ``source`` is the list the files came from: the origin's metadata index or
    the bulk channel's manifest. ``retries`` counts the requests repeated after a 429.
    With give-back (S2), ``commitment`` is the commitment ID and ``changes`` the
    number of entries in the channel's change feed. ``requests_to_token`` and
    ``seconds_to_token`` measure the check-in: the requests sent and the time
    taken until the bot held its token.
    """

    client_id: str
    statuses: dict[int, int]
    token: str
    source: str
    retries: int = 0
    commitment: str | None = None
    changes: int | None = None
    requests_to_token: int = 0
    seconds_to_token: float = 0.0


def licence_url(robots_txt: str, *, base: str) -> str:
    """Return the first ``License:`` URL in robots.txt, resolved against ``base``.

    Examples
    --------
    >>> licence_url("License: /rsl/a.xml", base="http://origin/robots.txt")
    'http://origin/rsl/a.xml'
    """
    for line in robots_txt.splitlines():
        field, _, value = line.partition(":")
        if field.strip().lower() == "license" and value.strip():
            return urljoin(base, value.strip())
    raise CrawlError("robots.txt has no License: line")


def pick_content(document: RslDocument, path: str) -> tuple[RslContent, str]:
    """Return the most specific ``<content>`` covering ``path`` and its licence server.

    Raises CrawlError if no content covers the path or it names no server.
    """
    matches = [c for c in document.contents if path_matches(c.url, path)]
    if not matches:
        raise CrawlError(f"no RSL content covers {path}")
    content = max(matches, key=lambda c: len(c.url))
    if content.server is None:
        raise CrawlError(f"content {content.url} names no licence server")
    return content, content.server


def channel_manifest_url(content: RslContent) -> str | None:
    """Return the first bulk channel manifest among the content's alternates, if any."""
    for alternate in content.alternates:
        if alternate.type == MANIFEST_TYPE:
            return alternate.url
    return None


def channel_file_url(manifest_url: str, provider: str, path: str) -> str:
    """Return where the channel serves ``path``, given the URL of its manifest.

    The manifest sits at ``<channel>/<provider>/<collection>/manifest.json`` and
    the files at ``<channel>/<provider><path>``.

    Examples
    --------
    >>> channel_file_url("http://bulk/p/c/manifest.json", "p", "/files/c/a.csv")
    'http://bulk/p/files/c/a.csv'
    """
    channel = manifest_url.rsplit("/", 3)[0]
    return f"{channel}/{provider}{path}"


def change_feed_url(manifest_url: str) -> str:
    """Return the channel's change feed for the collection whose manifest is at ``manifest_url``.

    Examples
    --------
    >>> change_feed_url("http://bulk/p/c/manifest.json")
    'http://bulk/p/c/changes.json'
    """
    return manifest_url.rsplit("/", 1)[0] + "/changes.json"


def directory_entry(directory: Directory, rsl_url: str, collection: str) -> DirectoryEntry:
    """Return the directory's entry for ``collection`` under the RSL document at ``rsl_url``."""
    for entry in directory.collections:
        if entry.rsl_url == rsl_url and entry.collection == collection:
            return entry
    raise CrawlError(f"the directory does not list {collection}")


def _basic(client_id: str, secret: str) -> str:
    # OLP form-URL-encodes both parts before Base64 (RSL 1.0 section 5.3.1).
    pair = f"{quote_plus(client_id)}:{quote_plus(secret)}"
    return "Basic " + base64.b64encode(pair.encode()).decode("ascii")


def _ok(response: httpx.Response, step: str) -> httpx.Response:
    if response.is_success:
        return response
    try:
        body = response.json()
        detail = f"{body.get('error')}: {body.get('error_description')}"
    except ValueError:
        detail = response.text[:200]
    raise CrawlError(f"{step} answered {response.status_code} ({detail})")


def _from_origin(origin: str, items: list[IndexItem]) -> list[str]:
    return [urljoin(origin, item.path) for item in items]


class SessionState(BaseModel):
    """What the bot knows after each step. ``None`` means the step has not run.

    Saved as JSON between ``just step`` runs. It holds the client secret and
    the token, so it is written readable by the owner only, under ``var/``.
    """

    model_config = ConfigDict(extra="forbid")

    origin: str
    collection: str
    limit: int = 20
    offer: str | None = None
    """The give-back offer to commit to; ``None`` takes the collection's first."""
    rsl_url: str | None = None
    rsl_xml: str | None = None
    content_url: str | None = None
    server: str | None = None
    licence_xml: str | None = None
    manifest_url: str | None = None
    client_id: str | None = None
    client_secret: str | None = None
    token: str | None = None
    commitment: str | None = None
    source: str | None = None
    files: list[str] = []
    changes: int | None = None

    def save(self, path: Path) -> None:
        """Write the state to ``path``, readable by the owner only."""
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as handle:
            handle.write(self.model_dump_json(indent=2))
        path.chmod(0o600)

    @classmethod
    def load(cls, path: Path) -> "SessionState":
        """Read a state written by ``save``."""
        return cls.model_validate_json(path.read_text())


def _need[T](value: T | None, step: str) -> T:
    if value is None:
        raise CrawlError(f"run `just step {step}` first")
    return value


class CrawlSession:
    """The S1 path, one method per step. Each step updates ``state`` and the trace.

    ``giveback`` and ``changes`` add scenario S2: commit to a give-back offer
    for a collection (the gateway records it; it changes nothing else) and
    read the channel's change feed.
    """

    def __init__(
        self,
        client: httpx.Client,
        identity: BotIdentity,
        state: SessionState,
        *,
        trace: Trace | None = None,
        sleep: Callable[[float], None] = time.sleep,
        user_agent: str = DEFAULT_USER_AGENT,
    ) -> None:
        client.headers["User-Agent"] = user_agent
        self.client = client
        self.identity = identity
        self.state = state
        self.trace = trace or Trace()
        self._sleep = sleep

    def _checked(self, name: str, label: str, response: httpx.Response) -> httpx.Response:
        self.trace.add(name, response, reproduce=f"just step {name}")
        return _ok(response, label)

    def robots(self) -> str:
        """Read robots.txt and follow its ``License:`` line. Returns the RSL URL."""
        url = urljoin(self.state.origin, "/robots.txt")
        text = self._checked("robots", "robots.txt", self.client.get(url)).text
        self.state.rsl_url = licence_url(text, base=url)
        return self.state.rsl_url

    def rsl(self) -> RslDocument:
        """Read the RSL document."""
        url = _need(self.state.rsl_url, "robots")
        response = self._checked("rsl", "RSL document", self.client.get(url))
        document = parse_rsl(response.content)
        self.state.rsl_xml = response.text
        return document

    def metadata(self) -> list[str]:
        """List the collection's files and pick the RSL content that covers them."""
        document = parse_rsl(_need(self.state.rsl_xml, "rsl").encode())
        url = urljoin(self.state.origin, f"/metadata/{self.state.collection}.json")
        response = self._checked("metadata", "metadata", self.client.get(url))
        items = CollectionIndex.model_validate_json(response.content).items[: self.state.limit]
        if not items:
            raise CrawlError(f"collection {self.state.collection} has no items")
        content, server = pick_content(document, items[0].path)
        self.state.content_url, self.state.server = content.url, server
        self.state.licence_xml = license_xml(content.licences[0])
        self.state.manifest_url = channel_manifest_url(content)
        self.state.source, self.state.files = url, _from_origin(self.state.origin, items)
        return self.state.files

    def register(self) -> str:
        """Check in at the gateway that serves the RSL document. Returns the client ID."""
        identity = self.identity
        body = {"name": identity.name, "operator_domain": identity.operator_domain,
                "contact": identity.contact, "jwks_url": identity.jwks_url}  # fmt: skip
        url = urljoin(_need(self.state.rsl_url, "robots"), "/register")
        answer = self._checked("register", "check-in", self.client.post(url, json=body)).json()
        self.state.client_id, self.state.client_secret = (
            answer["client_id"],
            answer["client_secret"],
        )
        return self.state.client_id

    def giveback(self) -> str:
        """Commit to a give-back offer for the collection. Returns the commitment ID.

        Reads the offers in the gateway's directory, takes ``state.offer`` or the
        first one, and posts it with the bot's credentials.
        """
        client_id = _need(self.state.client_id, "register")
        secret = _need(self.state.client_secret, "register")
        rsl_url = _need(self.state.rsl_url, "robots")
        response = self._checked(
            "giveback", "directory", self.client.get(urljoin(rsl_url, "/directory"))
        )
        entry = directory_entry(
            Directory.model_validate_json(response.content), rsl_url, self.state.collection
        )
        if not entry.giveback or entry.giveback_url is None:
            raise CrawlError(f"{self.state.collection} has no give-back offers")
        offer = self.state.offer or entry.giveback[0].id
        body = {"collection": self.state.collection, "offer": offer}
        headers = {"Authorization": _basic(client_id, secret)}
        response = self.client.post(entry.giveback_url, json=body, headers=headers)
        self.state.commitment = str(self._checked("giveback", "commitment", response).json()["id"])
        return self.state.commitment

    def token(self) -> str:
        """Ask the licence server for a token bound to the bot's key."""
        client_id = _need(self.state.client_id, "register")
        secret = _need(self.state.client_secret, "register")
        url = _need(self.state.server, "metadata").rstrip("/") + "/token"
        form = {"grant_type": "client_credentials", "license": self.state.licence_xml,
                "resource": self.state.content_url}  # fmt: skip
        headers = {"Authorization": _basic(client_id, secret),
                   "DPoP": create_proof(self.identity.key, "POST", url)}  # fmt: skip
        response = self.client.post(url, data=form, headers=headers)
        self.state.token = str(
            self._checked("token", "token request", response).json()["access_token"]
        )
        return self.state.token

    def channel(self) -> bool:
        """Take the file list from the bulk channel, if the content names one with a manifest."""
        _need(self.state.source, "metadata")
        manifest_url = self.state.manifest_url
        if manifest_url is None:
            self.trace.note("channel", "skipped: the content names no bulk channel",
                            reproduce="just step channel")  # fmt: skip
            return False
        response = self.client.get(manifest_url)
        self.trace.add("channel", response, reproduce="just step channel")
        if not response.is_success:
            return False
        manifest = Manifest.model_validate_json(response.content)
        urls = [channel_file_url(manifest_url, manifest.provider, i.path) for i in manifest.items]
        self.state.source, self.state.files = manifest_url, urls[: self.state.limit]
        return True

    def _proved(self, url: str) -> Callable[[], dict[str, str]]:
        token = _need(self.state.token, "token")
        key = self.identity.key

        def headers() -> dict[str, str]:
            # A DPoP proof is single use, so every attempt needs a new one.
            return {"Authorization": f"License {token}",
                    "DPoP": create_proof(key, "GET", url, access_token=token)}  # fmt: skip

        return headers

    def changes(self) -> int:
        """GET the channel's change feed with the token. Returns the number of changes.

        Any valid token that covers the collection may read it.
        """
        _need(self.state.source, "metadata")
        if self.state.manifest_url is None:
            raise CrawlError("the content names no bulk channel, so there is no change feed")
        url = change_feed_url(self.state.manifest_url)
        response = self.client.get(url, headers=self._proved(url)())
        feed = self._checked("changes", "change feed", response).json()
        self.state.changes = len(feed["changes"])
        return self.state.changes

    def fetch(self, url: str) -> tuple[int, int]:
        """GET one file with the token and a fresh proof. Returns (status, retries)."""
        headers = self._proved(url)
        response, retries = get_with_retry(self.client, url, headers=headers, sleep=self._sleep)
        word = "retry" if retries == 1 else "retries"
        note = f"answered after {retries} {word} on 429" if retries else None
        self.trace.add("fetch", response, reproduce=f"just step fetch {url}", note=note)
        return response.status_code, retries

    def run(self, *, origin_only: bool = False, giveback: bool = False) -> CrawlReport:
        """Run every step in order and fetch every listed file.

        With ``giveback``, commit to an offer before the token and read the
        change feed after the channel's manifest (S2).
        """
        started = time.monotonic()
        self.robots()
        self.rsl()
        self.metadata()
        self.register()
        if giveback:
            self.giveback()
        self.token()
        seconds_to_token = time.monotonic() - started
        requests_to_token = sum(1 for step in self.trace.steps if "request" in step)
        if origin_only:
            self.trace.note("channel", "skipped: origin only", reproduce="just step channel")
        else:
            self.channel()
        if giveback:
            self.changes()
        statuses: Counter[int] = Counter()
        retries = 0
        for url in self.state.files:
            status, repeated = self.fetch(url)
            statuses[status] += 1
            retries += repeated
        return CrawlReport(
            client_id=_need(self.state.client_id, "register"),
            statuses=dict(statuses),
            token=_need(self.state.token, "token"),
            source=_need(self.state.source, "metadata"),
            retries=retries,
            commitment=self.state.commitment,
            changes=self.state.changes,
            requests_to_token=requests_to_token,
            seconds_to_token=seconds_to_token,
        )


def crawl(
    client: httpx.Client,
    origin: str,
    collection: str,
    identity: BotIdentity,
    *,
    limit: int,
    origin_only: bool = False,
    sleep: Callable[[float], None] = time.sleep,
    trace: Trace | None = None,
) -> CrawlReport:
    """Run the S1 path against ``origin`` for up to ``limit`` files of ``collection``."""
    state = SessionState(origin=origin, collection=collection, limit=limit)
    session = CrawlSession(client, identity, state, trace=trace, sleep=sleep)
    return session.run(origin_only=origin_only)


def add_identity_arguments(parser: argparse.ArgumentParser) -> None:
    """Add the options that say who the bot is (shared with ``just step``)."""
    parser.add_argument("--key-file", default="/keys/crawler.key.pem")


def identity_from(args: argparse.Namespace) -> BotIdentity:
    """Build the bot's identity from the options of ``add_identity_arguments``."""
    return BotIdentity(
        name="Example crawler",
        operator_domain=OPERATOR_DOMAIN,
        contact=f"mailto:bots@{OPERATOR_DOMAIN}",
        jwks_url=f"http://{OPERATOR_DOMAIN}/jwks.json",
        key=load_private_key(Path(args.key_file)),
    )


def main(argv: list[str] | None = None) -> None:
    """Command line entry point; prints the report as JSON."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("origin", help="origin base URL, e.g. http://origin:8082")
    parser.add_argument("collection")
    parser.add_argument("--limit", type=int, default=20)
    add_identity_arguments(parser)
    parser.add_argument("--origin-only", action="store_true", help="do not use a bulk channel")
    parser.add_argument(
        "--giveback",
        nargs="?",
        const="",
        metavar="OFFER",
        help="commit to a give-back offer (default: the first) and read the change feed (S2)",
    )
    parser.add_argument("--print-token", action="store_true", help="for the replay demo (F1)")
    parser.add_argument(
        "--trace", type=Path, metavar="DIR", help="write steps.jsonl and session.json"
    )
    args = parser.parse_args(argv)
    state = SessionState(
        origin=args.origin,
        collection=args.collection,
        limit=args.limit,
        offer=args.giveback or None,
    )
    with ExitStack() as stack:
        client = stack.enter_context(httpx.Client(timeout=10))
        sink = stack.enter_context((args.trace / "steps.jsonl").open("w")) if args.trace else None
        session = CrawlSession(client, identity_from(args), state, trace=Trace(sink))
        report = session.run(origin_only=args.origin_only, giveback=args.giveback is not None)
    if args.trace:
        state.save(args.trace / "session.json")
    output: dict[str, object] = {
        "client_id": report.client_id,
        "source": report.source,
        "statuses": report.statuses,
        "retries": report.retries,
        "requests_to_token": report.requests_to_token,
        "seconds_to_token": round(report.seconds_to_token, 3),
    }
    if args.giveback is not None:
        output.update(commitment=report.commitment, changes=report.changes)
    if args.print_token:
        output["token"] = report.token
    print(json.dumps(output))  # noqa: T201


if __name__ == "__main__":  # pragma: no cover
    main()
