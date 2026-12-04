"""Run one step of the crawler's path and print what was sent and received.

The crawl trace's ``reproduce`` commands call this. Run it inside the Docker
network, where the RSL URLs resolve:

    just step start http://origin:8082 open-data --limit 2
    just step robots
    just step rsl
    just step metadata
    just step register
    just step giveback         # optional (S2): commit to a give-back offer
    just step token
    just step channel
    just step changes          # optional (S2): the change feed
    just step fetch            # the first listed file
    just step fetch <url>      # any file

Between runs, what the bot knows is in ``session.json`` and the steps so far in
``steps.jsonl``, both in ``--dir`` (``/trace`` in the container, ``var/trace``
on the host). ``just trace`` leaves the same two files, so any step of a full
crawl can be run again. A token lives five minutes; ``just step token`` gets a
new one with the same client.
"""

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx

from dabgw.bots.checked_in import (
    BotIdentity,
    CrawlError,
    CrawlSession,
    SessionState,
    add_identity_arguments,
    identity_from,
)
from dabgw.bots.trace import Trace

# What each step does, in order. `just step --help` shows these.
STEP_HELP = {
    "robots": "GET /robots.txt at the origin and follow its License: line to the RSL file.",
    "rsl": "GET the RSL file: the licences per collection and where each licence server is.",
    "metadata": "GET the collection's metadata index and pick the RSL <content> covering it.",
    "register": "POST /register at the gateway with the bot's name, domain, contact and "
    "JWKS URL. Returns a client ID and secret.",
    "giveback": "Optional (S2). GET /directory at the gateway for the collection's give-back "
    "offers, then POST a commitment to one. The gateway records it.",
    "token": "POST /token at the licence server with the client ID and secret, one offered "
    "<license> and a DPoP proof. Returns a licence token bound to the bot's key.",
    "channel": "GET the bulk channel's manifest, if the RSL content names one. The files "
    "then come from the channel instead of the origin.",
    "changes": "Optional (S2). GET the channel's change feed with the token.",
    "fetch": "GET one file with Authorization: License <token> and a fresh DPoP proof.",
}
SESSION_FILE, STEPS_FILE = "session.json", "steps.jsonl"


@dataclass(frozen=True)
class StepResult:
    """The steps one command ran, and the error that stopped it, if any."""

    steps: list[dict[str, Any]]
    error: str | None = None


def start_session(
    directory: Path, origin: str, collection: str, limit: int, offer: str | None = None
) -> SessionState:
    """Begin a new session in ``directory`` and clear its steps."""
    state = SessionState(origin=origin, collection=collection, limit=limit, offer=offer)
    state.save(directory / SESSION_FILE)
    (directory / STEPS_FILE).write_text("")
    return state


def read_steps(directory: Path) -> list[dict[str, Any]]:
    """Return the steps recorded in ``directory`` so far."""
    path = directory / STEPS_FILE
    lines = path.read_text().splitlines() if path.exists() else []
    return [json.loads(line) for line in lines if line]


def _run(session: CrawlSession, step: str, url: str | None) -> None:
    if step != "fetch":
        getattr(session, step)()
        return
    if url is None:
        if not session.state.files:
            raise CrawlError("run `just step metadata` first")
        url = session.state.files[0]
    session.fetch(url)


def run_step(
    directory: Path,
    client: httpx.Client,
    identity: BotIdentity,
    step: str,
    url: str | None = None,
) -> StepResult:
    """Run one step from the session saved in ``directory``, then save it again.

    A failed step is still recorded when it got an answer; ``error`` says why
    it failed. Raises CrawlError if there is no session or no such step.
    """
    if step not in STEP_HELP:
        raise CrawlError(f"unknown step {step}")
    session_file = directory / SESSION_FILE
    if not session_file.exists():
        raise CrawlError("no session: run `just step start <origin> <collection>` first")
    state = SessionState.load(session_file)
    done = len(read_steps(directory))
    with (directory / STEPS_FILE).open("a") as sink:
        trace = Trace(sink, start=done)
        session = CrawlSession(client, identity, state, trace=trace)
        try:
            _run(session, step, url)
        except (CrawlError, httpx.HTTPError) as exc:
            return StepResult(trace.steps, error=str(exc) or type(exc).__name__)
        finally:
            state.save(session_file)
    return StepResult(trace.steps)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dir", type=Path, default=Path("/trace"))
    add_identity_arguments(parser)
    steps = parser.add_subparsers(dest="step", required=True)
    start = steps.add_parser("start", help="begin a new session")
    start.add_argument("origin", help="origin base URL, e.g. http://origin:8082")
    start.add_argument("collection")
    start.add_argument("--limit", type=int, default=20)
    start.add_argument("--offer", help="the give-back offer for `giveback` (default: the first)")
    for name, text in STEP_HELP.items():
        command = steps.add_parser(name, help=text)
        if name == "fetch":
            command.add_argument("url", nargs="?", help="default: the first listed file")
    return parser


def main(argv: list[str] | None = None) -> None:
    """Command line entry point; prints the steps it ran as a JSON list."""
    args = _parser().parse_args(argv)
    if args.step == "start":
        start_session(args.dir, args.origin, args.collection, args.limit, args.offer)
        session = str(args.dir / SESSION_FILE)
        print(json.dumps({"session": session, "next": "just step robots"}))  # noqa: T201
        return
    with httpx.Client(timeout=10) as client:
        try:
            url = getattr(args, "url", None)
            result = run_step(args.dir, client, identity_from(args), args.step, url)
        except CrawlError as exc:
            raise SystemExit(str(exc)) from exc
    print(json.dumps(result.steps, indent=2))  # noqa: T201
    if result.error:
        raise SystemExit(result.error)


if __name__ == "__main__":  # pragma: no cover
    main()
