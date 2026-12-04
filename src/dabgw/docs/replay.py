"""Record the gateway viewer's answers, so the docs site can replay them without a server.

Run as ``python -m dabgw.docs.replay http://localhost:8095 docs/gateway/replay/run.json``
(``just replay-record``, with ``just up`` and ``just viewer`` running).

For every choice the replay offers (edge rule, collection, the other bot's user agent,
give-back) it runs the checked-in bot and then the other bot through the viewer's
``POST /api/run``, and saves the provider's view (``GET /api/provider/...``) before, between
and after, once the bulk channel's reports have arrived. The docs build publishes the viewer
page unchanged with ``replay.js``, which answers the page's API calls from this file.

The viewer's trace already redacts the bot's secrets, and the stack's keys are throwaway
demo keys (``just keys``).
"""

import itertools
import json
import sys
import time
from datetime import date
from pathlib import Path
from typing import Any

import httpx

RECORDED_COLLECTIONS = ["open-data", "green-oa"]
# Enough files for the other bot to pass the throttle rule's burst (edge/nginx/conf.d/edge.conf).
LIMIT = 8
# Text bodies are cut here to keep the fixture small; the viewer shows them only in "Raw".
BODY_LIMIT = 500
SETTLE_SECONDS = 2.0
SETTLE_POLLS = 10


def configs(options: dict[str, Any]) -> list[dict[str, Any]]:
    """Every combination of the viewer's choices that the replay offers."""
    return [
        {"origin": o["url"], "collection": c, "user_agent": a["value"], "giveback": g}
        for o, c, a, g in itertools.product(
            options["origins"], RECORDED_COLLECTIONS, options["user_agents"], (False, True)
        )
    ]


def page(viewer_html: str) -> str:
    """The viewer page with the replay stub loaded before the viewer's own script."""
    return viewer_html.replace("<script>", '<script src="replay.js"></script>\n<script>', 1)


def _cut(body: Any) -> Any:
    if isinstance(body, str) and len(body) > BODY_LIMIT:
        return f"{body[:BODY_LIMIT]}\n… (cut for the replay, {len(body)} characters in all)"
    return body


def trimmed(run: dict[str, Any]) -> dict[str, Any]:
    """The run with long text bodies cut; headers, tokens and JSON bodies stay as recorded."""
    for row in run["requests"]:
        for part in ("request", "response"):
            row[part]["body"] = _cut(row[part]["body"])
    return run


def _settled(client: httpx.Client, provider: str) -> dict[str, Any]:
    """The provider's view once its statement stops changing (bulk reports come every few seconds)."""
    url = f"/api/provider/{provider}"
    time.sleep(SETTLE_SECONDS)
    last = client.get(url).raise_for_status().json()
    for _ in range(SETTLE_POLLS):
        time.sleep(SETTLE_SECONDS)
        now = client.get(url).raise_for_status().json()
        if now["statement"] == last["statement"]:
            return dict(now)
        last = now
    return dict(last)


def record(client: httpx.Client) -> dict[str, Any]:
    """Run every configuration through the viewer and return the replay fixture."""
    options = client.get("/api/options").raise_for_status().json()
    options["collections"] = RECORDED_COLLECTIONS
    provider = options["providers"][0]
    snapshots = [_settled(client, provider)]
    pairs = []
    for config in configs(options):
        runs = {}
        for bot in ("checked_in", "not_checked_in"):
            body = {**config, "bot": bot, "limit": LIMIT}
            runs[bot] = trimmed(client.post("/api/run", json=body).raise_for_status().json())
            snapshots.append(_settled(client, provider))
        last = len(snapshots) - 1
        pairs.append({"config": config, "runs": runs, "provider": [last - 2, last - 1, last]})
    return {
        "recorded": date.today().isoformat(),
        "limit": LIMIT,
        "options": options,
        "snapshots": snapshots,
        "pairs": pairs,
    }


def main(argv: list[str]) -> None:
    viewer, out = argv
    with httpx.Client(base_url=viewer, timeout=120) as client:
        fixture = record(client)
    Path(out).write_text(json.dumps(fixture, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
