"""The demo's scenes: scenarios S1–S6 and failure demos F1–F5 of doc 10.

Each scene runs against the stack, says in a few plain lines what happened,
and keeps the numbers doc 10 asks to record ("Measurements to record").

A scene is about one of doc 09's two states: a bot that checked in
(``dabgw.bots.checked_in``) or one that did not (``dabgw.bots.not_checked_in``).
The not-checked-in bot sends a user agent with a tag unique to the run, so the
scene counts only its own lines in the edge's access log. S3 uses green-oa,
which is not on the bulk channel: for open-data the edge sends a declared bot
without a token to the channel's copy (S6).
"""

import json
import secrets
from collections import Counter
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from typing import Any

import httpx

from dabgw.bulk.domain import Manifest
from dabgw.crypto.dpop import create_proof
from dabgw.crypto.keys import generate_key
from dabgw.demo.stack import EDGE_PORTS, Load, Stack, origin_load
from dabgw.spec.agents import declared_ai_bot
from dabgw.spec.revocations import REVOKED

BROWSER_UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 15_0) Firefox/140.0"
GPTBOT_UA = "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; GPTBot/1.2)"
FILE = "/files/open-data/open-data-0001.csv"
GREEN_FILE = "/files/green-oa/green-oa-0001.txt"
CHANNEL_HOST = "bulk:8000"
"""Where the edge's redirects lead, as the not-checked-in bot reports a host."""
CHECKED_IN, NOT_CHECKED_IN = "Checked in", "Not checked in"
"""The bot's state in a scene (doc 09)."""
TERMS = "/admin/providers/toy-repo/terms"
REVOCATION_WAIT_SECONDS = 20.0
"""Longer than the stack's revocation poll (10 s)."""
TAKEDOWN_WAIT_SECONDS = 15.0
"""Longer than the stack's takedown poll (5 s)."""
REPORT_WAIT_SECONDS = 10.0
"""Longer than the channel's report interval in the stack (2 s)."""


@dataclass
class Scene:
    """One scene's outcome: what to say and the numbers to record.

    ``bot`` is the state of the scene's bot, if it has one.
    """

    id: str
    title: str
    bot: str = ""
    lines: list[str] = field(default_factory=list)
    numbers: dict[str, Any] = field(default_factory=dict)

    def say(self, text: str) -> None:
        """Add a line to show."""
        self.lines.append(text)


SceneRun = Callable[[Stack], Scene]
"""A scene: runs against the stack and returns what it showed."""


def _kb(size: int) -> str:
    """Bytes as kB.

    Examples
    --------
    >>> _kb(15323)
    '15.3 kB'
    """
    return f"{size / 1000:.1f} kB"


def _requests(n: int) -> str:
    """A request count as text.

    Examples
    --------
    >>> _requests(1), _requests(2)
    ('1 request', '2 requests')
    """
    return f"{n} request" + ("" if n == 1 else "s")


def _statuses(statuses: dict[Any, int]) -> str:
    """Status counts as text.

    Examples
    --------
    >>> _statuses({429: 14, 200: 6})
    '6 × 200, 14 × 429'
    """
    return ", ".join(f"{n} × {status}" for status, n in sorted(statuses.items()))


def _not_checked_in(
    stack: Stack, rule: str, user_agent: str, collection: str
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Run the not-checked-in bot on a collection at one edge rule.

    Return its report and the origin's log entries for its requests.
    """
    tagged = f"{user_agent} demo-{secrets.token_hex(3)}"
    since = stack.log_size()
    report = stack.not_checked_in(collection, tagged, rule=rule)
    return report, [e for e in stack.origin_log(since) if e["ua"] == tagged]


def _answers(entries: list[dict[str, Any]]) -> dict[int, int]:
    """The origin's answers by status, for robots.txt, pages and files alike."""
    return dict(Counter(e["status"] for e in entries))


def _load(scene: Scene, key: str, load: Load) -> Load:
    scene.numbers[key] = asdict(load)
    return load


def s3_edge_rules(stack: Stack) -> Scene:
    """S3: the same declared AI bot, not checked in, under each edge rule.

    It crawls green-oa, which the bulk channel does not hold, so the rules show.
    Under block the origin refuses the folder page too, so the bot finds no files.
    """
    scene = Scene(
        "S3", "The origin's choice: one bot under allow, throttle and block", NOT_CHECKED_IN
    )
    for rule in EDGE_PORTS:
        _, entries = _not_checked_in(stack, rule, GPTBOT_UA, "green-oa")
        answers, load = _answers(entries), origin_load(entries)
        scene.numbers[rule] = {"answers": answers, **asdict(load)}
        scene.say(
            f"{rule}: the origin answered {_statuses(answers)} "
            f"and served {load.files} files ({_kb(load.bytes)})"
        )
    response = stack.http.get(stack.edge["block"] + GREEN_FILE, headers={"User-Agent": GPTBOT_UA})
    links = response.headers.get_list("Link", split_commas=True)
    scene.numbers["refusal_links"] = [link.strip() for link in links]
    scene.say(f"A refusal ({response.status_code}) points to DAB:")
    scene.lines.extend(f"  {link.strip()}" for link in links)
    return scene


def _reported(stack: Stack, agent: str) -> int:
    """Files of open-data the gateway's reports list for a declared AI bot without a token."""
    reports = stack.http.get(stack.gateway + "/reports").raise_for_status().json()
    return sum(
        total["files_served"]
        for total in reports["without_token"]
        if total["collection"] == "open-data" and total["declared_agent"] == agent
    )


def s6_redirect(stack: Stack) -> Scene:
    """S6: a declared bot, not checked in, crawls the origin and is sent to the channel's copy.

    It runs under the allow rule: under block the origin refuses the folder page,
    so the bot would find no file to be redirected. The provider's view is what
    the gateway's ``/reports`` gained, once the channel has reported.
    """
    scene = Scene(
        "S6", "Redirect: a declared bot's files come from the channel copy", NOT_CHECKED_IN
    )
    agent = declared_ai_bot(GPTBOT_UA) or ""
    before = _reported(stack, agent)
    report, entries = _not_checked_in(stack, "allow", GPTBOT_UA, "open-data")
    load = origin_load(entries)
    redirects = sum(1 for e in entries if e["status"] == httpx.codes.FOUND)
    from_channel = report["served_by"].get(CHANNEL_HOST, 0)
    stack.wait(lambda: _reported(stack, agent) >= before + from_channel, REPORT_WAIT_SECONDS)
    reported = _reported(stack, agent) - before
    scene.numbers.update(
        redirects=redirects,
        origin_files=load.files,
        channel_files=from_channel,
        served_by=report["served_by"],
        statuses=report["statuses"],
        reported=reported,
    )
    scene.say(
        f"{agent} crawled open-data's folder page under the allow rule and followed what it was "
        f"told: {_statuses(report['statuses'])}"
    )
    scene.say(
        f"The origin answered {redirects} times with a redirect and served {load.files} files"
    )
    scene.say(f"{from_channel} files came from the bulk channel ({CHANNEL_HOST})")
    scene.say(
        f"The provider's report gained {reported} files for {agent}: "
        "counted by the channel, under a name nobody verified"
    )
    return scene


def s1_good_path(stack: Stack) -> Scene:
    """S1: the crawler checks in and takes the snapshot; origin load with and without it."""
    scene = Scene("S1", "The good path: check in, get a token, use the bulk channel", CHECKED_IN)
    since = stack.log_size()
    report = stack.crawl("open-data")
    channel = _load(scene, "with_channel", origin_load(stack.origin_log(since)))
    since = stack.log_size()
    stack.crawl("open-data", "--origin-only")
    alone = _load(scene, "origin_only", origin_load(stack.origin_log(since)))
    [harvest] = stack.harvest("--only", "toy-repo/open-data")
    scene.numbers.update(
        requests_to_token=report["requests_to_token"],
        seconds_to_token=report["seconds_to_token"],
        harvest={k: harvest[k] for k in ("origin_requests", "bytes_fetched")},
    )
    scene.say(
        f"{report['client_id']} checked in with {_requests(report['requests_to_token'])} "
        f"in {report['seconds_to_token']:.2f} s and got a token"
    )
    scene.say(
        f"From the bulk channel: {_statuses(report['statuses'])}. The origin saw "
        f"{_requests(channel.requests)} ({_kb(channel.bytes)}) and served {channel.files} files"
    )
    scene.say(
        f"The same crawl without the channel: {_requests(alone.requests)} at the origin, "
        f"{alone.files} files ({_kb(alone.bytes)})"
    )
    scene.say(
        f"Refreshing the channel's copy took {_requests(harvest['origin_requests'])} "
        f"({_kb(harvest['bytes_fetched'])}) at the origin, once for all bots"
    )
    return scene


def s2_giveback(stack: Stack) -> Scene:
    """S2: the pipeline commits a contribution and reads the change feed with its token."""
    scene = Scene(
        "S2", "Give-back: a contribution is recorded, the change feed is open", CHECKED_IN
    )
    report = stack.crawl("open-data", "--giveback", limit=2)
    scene.numbers.update(commitment=report["commitment"], changes=report["changes"])
    scene.say(
        f"{report['client_id']} committed to the first give-back offer "
        f"({report['commitment']}); the ledger records it and the statement shows it"
    )
    scene.say(
        f"Like any checked-in bot, it read the channel's change feed: {report['changes']} changes"
    )
    return scene


def s4_not_mirrorable(stack: Stack) -> Scene:
    """S4: green open access stays at the origin; the token gives the registered rate."""
    scene = Scene("S4", "Not everything can be mirrored", CHECKED_IN)
    since = stack.log_size()
    report = stack.crawl("green-oa", limit=10)
    entries = stack.origin_log(since)
    load = _load(scene, "origin", origin_load(entries))
    token_lane = sum(1 for e in entries if e["lane"] == "token")
    [harvest] = stack.harvest("--only", "toy-repo/green-oa")
    scene.numbers.update(token_lane=token_lane, harvest_refused=harvest.get("refused"))
    scene.say(f"green-oa came from {report['source']}: {_statuses(report['statuses'])}")
    scene.say(f"The origin served {load.files} files, {token_lane} on the token lane")
    scene.say(f"The bulk channel refuses to harvest it: {harvest.get('refused')}")
    return scene


def s5_terms_change(stack: Stack) -> Scene:
    """S5: the provider changes the terms; the bot's renewal waits for re-acceptance.

    The bot steps through S1 with ``just step``, which overwrites the saved
    session in ``var/trace``. The original terms are put back at the end.
    """
    scene = Scene(
        "S5", "Terms change: renewal waits until the bot accepts the new terms", CHECKED_IN
    )
    stack.step("start", "http://origin:8082", "open-data", "--limit", "1")
    for name in ("robots", "rsl", "metadata", "register", "token"):
        stack.step(name)
    fixtures = stack.root / "fixtures"
    change = stack.admin(
        "PUT", TERMS, content=(fixtures / "terms-variants" / "toy-repo-s5.yaml").read_bytes()
    )
    try:
        refused = stack.step("token", check=False)
        stack.step("rsl")
        stack.step("metadata")
        renewed = stack.step("token")
    finally:
        stack.admin("PUT", TERMS, content=(fixtures / "terms" / "toy-repo.yaml").read_bytes())
    claims = json.loads(renewed.out)[0]["decoded"]["licence_token"]["claims"]
    reason = refused.err.strip().splitlines()[-1] if refused.code else None
    scene.numbers.update(
        previous_version=change["previous_version"],
        version=change["version"],
        renewal_refused=reason,
        usages=claims["usages"],
    )
    scene.say(f"The provider changed open-data's terms to version {change['version'][:19]}…")
    scene.say(f"The bot's renewal was refused: {reason}" if reason else "Renewal was NOT refused")
    scene.say(f"After reading the RSL again, its new token allows {', '.join(claims['usages'])}")
    scene.say("The original terms are back")
    return scene


def f1_replay(stack: Stack) -> Scene:
    """F1: S1's token, copied without the bot's key, at the edge and at the channel."""
    scene = Scene("F1", "Replay: the token without the bot's key", CHECKED_IN)
    token = stack.crawl("open-data", limit=1)["token"]
    places = {"edge": stack.edge["block"] + FILE, "channel": f"{stack.bulk}/toy-repo{FILE}"}
    for place, url in places.items():
        statuses = {
            name: stack.http.get(url, headers=licence_headers(token, url, key)).status_code
            for name, key in (
                ("bot_key", stack.crawler_key()),
                ("no_proof", None),
                ("other_key", generate_key()),
            )
        }
        scene.numbers[place] = statuses
        scene.say(
            f"At the {place}: with the bot's key {statuses['bot_key']}, without a proof "
            f"{statuses['no_proof']}, with a proof from another key {statuses['other_key']}"
        )
    return scene


def licence_headers(token: str, url: str, key: Any) -> dict[str, str]:
    """``Authorization: License`` with a DPoP proof made with ``key``; no proof if ``key`` is None."""
    headers = {"Authorization": f"License {token}"}
    if key is not None:
        headers["DPoP"] = create_proof(key, "GET", url, access_token=token)
    return headers


def f2_disguised(stack: Stack) -> Scene:
    """F2: the S3 bot with a browser's user agent passes the block rule."""
    scene = Scene(
        "F2", "The disguised bot: a browser's user agent passes the block rule", NOT_CHECKED_IN
    )
    _, entries = _not_checked_in(stack, "block", BROWSER_UA, "open-data")
    answers, load = _answers(entries), origin_load(entries)
    scene.numbers["block"] = {"answers": answers, **asdict(load)}
    scene.say(
        f"block: the origin answered {_statuses(answers)} and served {load.files} files. "
        "Only the per-IP rate limit slows it down"
    )
    scene.say(
        "It names no AI bot, so the edge sends it nowhere else: the provider's reports never "
        "list it, only the origin's log"
    )
    return scene


def f3_spoofed_name(stack: Stack) -> Scene:
    """F3: a famous bot name without a token buys nothing extra."""
    scene = Scene("F3", "A spoofed good name: GPTBot without a token", NOT_CHECKED_IN)
    for rule, name, user_agent in (
        ("allow", "gptbot", GPTBOT_UA),
        ("allow", "browser", BROWSER_UA),
        ("block", "gptbot", GPTBOT_UA),
    ):
        response = stack.http.get(stack.edge[rule] + GREEN_FILE, headers={"User-Agent": user_agent})
        lane = response.headers.get("X-Edge-Lane")
        scene.numbers[f"{rule}_{name}"] = {"status": response.status_code, "lane": lane}
        scene.say(f"{rule}, {name}: {response.status_code} on the {lane} lane")
    scene.say("The name gets the same lane as a browser, or a refusal; never more")
    return scene


def _revoked(response: httpx.Response) -> bool:
    return response.status_code == httpx.codes.UNAUTHORIZED and REVOKED in response.headers.get(
        "WWW-Authenticate", ""
    )


def f4_revocation(stack: Stack) -> Scene:
    """F4: revoke the bot; its live token works until edges and channel poll the list."""
    scene = Scene("F4", "Revocation: the bot's live token after the revocation", CHECKED_IN)
    report = stack.crawl("open-data", limit=1)
    token, key = report["token"], stack.crawler_key()
    places = {"edge": stack.edge["block"] + FILE, "channel": f"{stack.bulk}/toy-repo{FILE}"}

    def get(url: str) -> httpx.Response:
        return stack.http.get(url, headers=licence_headers(token, url, key))

    before = {place: get(url).status_code for place, url in places.items()}
    stack.admin("PUT", f"/admin/bots/{report['client_id']}/revocation", json={"reason": "F4 demo"})
    started = stack.clock()
    refused: dict[str, float] = {}

    def all_refused() -> bool:
        for place, url in places.items():
            if place not in refused and _revoked(get(url)):
                refused[place] = round(stack.clock() - started, 1)
        return len(refused) == len(places)

    stack.wait(all_refused, REVOCATION_WAIT_SECONDS)
    scene.numbers.update(before=before, refused_after_seconds=refused)
    scene.say(f"Before the revocation: {before}")
    for place in places:
        scene.say(
            f"The {place} refused the live token {refused[place]} s after the revocation"
            if place in refused
            else f"The {place} still served it after {REVOCATION_WAIT_SECONDS:.0f} s"
        )
    scene.say(
        "Edges and the channel poll the revocation list, so a token that lives for hours"
        " is still refused within one poll"
    )
    return scene


def f5_takedown(stack: Stack) -> Scene:
    """F5: the provider takes one file down; the channel removes it and confirms."""
    scene = Scene("F5", "Takedown: the provider removes one file")
    manifest_url = f"{stack.bulk}/toy-repo/open-data/manifest.json"

    def listed() -> list[str]:
        manifest = Manifest.model_validate_json(stack.http.get(manifest_url).content)
        return [item.path for item in manifest.items]

    path = listed()[-1]
    body = {"collection": "open-data", "path": path, "reason": "F5 demo"}
    takedown = stack.admin("POST", "/admin/providers/toy-repo/takedowns", json=body)

    def confirmations() -> list[dict[str, Any]]:
        params = {"since": takedown["seq"] - 1}
        feed = stack.http.get(f"{stack.gateway}/takedowns", params=params).json()
        return [
            c for t in feed["takedowns"] if t["id"] == takedown["id"] for c in t["confirmations"]
        ]

    stack.wait(lambda: bool(confirmations()), TAKEDOWN_WAIT_SECONDS)
    confirmed = confirmations()
    entries = stack.http.get(f"{stack.gateway}/ledger").json()["entries"]
    in_ledger = any(
        e["kind"] == "takedown.confirmed" and e["data"]["takedown"] == takedown["id"]
        for e in entries
    )
    origin = stack.http.get(stack.edge["allow"] + path, headers={"User-Agent": BROWSER_UA})
    still_listed = path in listed()
    scene.numbers.update(
        path=path,
        takedown=takedown["id"],
        confirmations=[{"channel": c["channel"], "seconds": c["seconds"]} for c in confirmed],
        still_listed=still_listed,
        in_ledger=in_ledger,
        origin_status=origin.status_code,
    )
    scene.say(f"The provider took down {path} ({takedown['id']})")
    scene.lines.extend(
        f"The {c['channel']} channel removed it and confirmed {c['seconds']:.1f} s later"
        for c in confirmed
    )
    if not confirmed:
        scene.say(f"No channel confirmed within {TAKEDOWN_WAIT_SECONDS:.0f} s")
    scene.say(
        f"Still in the channel's manifest: {'yes' if still_listed else 'no'}. "
        f"Confirmation in the ledger: {'yes' if in_ledger else 'no'}"
    )
    scene.say(
        f"The origin still serves it ({origin.status_code}): removing it there is the provider's job"
    )
    return scene
