# 10 · PoC path

Date updated: 2026-10-08
Stack layers: L3, L4a, L4b, L5, L6 (toy), L8, L9

## Short version

- **Goal.** Show the working group, on a laptop in about 15 minutes, that a bot can do the whole loop and that the load moves:
  1. find the terms
  2. check in
  3. get a token
  4. download in bulk from the SURF channel
  5. leave a usage record

  A bot that does not check in still gets served, and a declared AI bot that asks the origin for a file the channel has is redirected to the channel copy. The demo also shows where it breaks: replay, disguised bots, revocation and takedown.
- **Shape.** This is stage 2 of [09](09-target-architecture.md):
  - a toy origin repository behind an nginx edge, with one port per edge rule (allow, throttle, block) and a redirect to the channel copy;
  - one bulk channel, standing in for SURF's, behind its own nginx proxy;
  - the DAB gateway: terms registry, check-in, licence server, directory, ledger;
  - bot scripts.

  Everything runs in Docker.
- **Separate from DAB.** The PoC lives in its own repository, `dab-gateway-poc`. DAB's MVP is not touched. See [Where the code lives](#where-the-code-lives).
- **Data.** Fixtures first, so every scenario runs offline. Then a few real CC0 and CC BY datasets from DataverseNL (M3b).
- **Key binding is in.** Tokens are bound to the bot's key with DPoP (RFC 9449), so the replay demo (F1) is real.
- **Two states.** A bot is checked in (it has a valid token) or it is not. There are no levels. Give-back is recorded in the ledger and the statements; it earns nothing technical.
- **One token for the network.** The token's audience is `urn:dabgw:network:surf`, it lists collections as `provider/collection`, and it is valid for 4 hours. Any edge and the channel accept it, but it opens only its own provider's collections.
- **Rates.** All rates live in the nginx config and not in DAB. The code calls each route a `lane`: the headers `X-Lane` and `X-Edge-Lane` and the field `lane` keep that name.

  | Route | Key | Rate | Burst |
  |-------|-----|------|-------|
  | Token (checked in) | bot ID | 25/s | 50 |
  | Default, allow | address | 20/s | 50 |
  | Default, throttle and block | address | 2/s | 5 |
  | Channel, requests without a token | address | 5/s | 20 |

  These are demo values and not recommendations.

## What the PoC must prove

| Question | How the PoC answers it |
|----------|------------------------|
| Can a bot find the terms without help? | robots.txt `License:` line → RSL file; a 429 or 403 from the edge carries `Link` headers to the RSL and the directory |
| Is check-in cheap for a bot operator? | Count steps and lines in the bot script; time from zero to first token |
| Does load move off the origin? | Same workload with and without the bulk channel; count origin requests and bytes |
| What do the three edge rules do? | Same anonymous workload under allow, throttle and block; count origin load and what the bot gets |
| Can give-back be set per collection? | Two collections with different give-back offers; a commitment is recorded in the ledger and shown in the statement. It earns nothing technical |
| Does the redirect move load for bots without a token? | A declared AI bot asks the origin for mirrorable files; the origin answers 302 to the channel copy and serves no file |
| What does blocking miss? | A bot posing as a browser passes the "block declared bots" rule and only meets the rate limit |
| What does the record look like? | Ledger entries and a statement per provider |

Out of scope:

- real payment
- an edge in front of a real repository (one cannot be put in front of DataverseNL; real data is copied into the toy origin in M3b)
- production security
- UI (the gateway is API only; a static page shows the ledger)
- a second bulk operator (a stretch goal only)

## Scenarios

Each scenario and failure demo has a bot in one of the two states: checked in or not checked in. `just demo` shows the state next to each scene's title. The not-checked-in bot behaves as AI crawlers do today: it obeys robots.txt, follows a page's links and follows redirects, and reads nothing else.

| # | Content (fixture) | Bot | Expected outcome | Shows |
|---|-------------------|-----|------------------|-------|
| S1 | **Open dataset collection**, CC BY, mirrorable | Checked in: research lab crawler | robots.txt → RSL → register (immediate) → token → directory → snapshot from the bulk channel; usage in the ledger | The whole loop; load off the origin |
| S2 | Same collection; the provider asks a contribution | Checked in: AI lab pipeline | Commits a contribution (recorded in the ledger and the statement) and reads the change feed. The feed is open to any checked-in bot | Give-back is recorded and earns nothing technical |
| S3 | **Green open access articles** (not on the channel, so the rules show) | Not checked in: an AI crawler with GPTBot's user agent, starting at the collection's folder page | Run three times, once per edge rule: allow → served; throttle → 429 after a few requests; block → 403 on the folder page, so it finds no files. Every refusal carries `Link` headers to DAB. | The edge rule is the origin's choice; the pointer to DAB |
| S4 | **Green open access articles**, free to read and not mirrorable | Checked in: S1's crawler | The directory says "origin only"; the token gets the files at the origin by the token route; the bulk channel refuses to harvest these items | The mirrorable flag; tokens cover what bulk cannot |
| S5 | S1 collection; the provider adds `prohibits ai-train` for commercial use | Checked in: S2's pipeline | Token renewal refused until the bot accepts the new terms version; the ledger shows the change | Terms change and re-acceptance |
| S6 | S1 collection, mirrorable, after a harvest | Not checked in: S3's bot, inside the Docker network, under the allow rule | The origin serves the folder page and answers each file the channel has with a 302 to the copy. The channel serves files without a token until its own rate limit answers 429. The provider's report counts the channel's files under the bot's declared name, unverified | The redirect: load moves to the copy for a bot that never checks in. Under block the folder page is refused, so there is nothing to redirect |

The [replay page](replay.md) in the docs site is the gateway viewer playing back a recording of S1, S2, S3, S6 and F2 under every edge rule. `just replay-record` records it again from the running stack (`just up`, `just viewer`).

## Failure demos

| # | Bot | Demo | What happens | What the audience learns |
|---|-----|------|--------------|--------------------------|
| F1 | Checked in | **Replay.** Copy S1's token to another machine without the key | Edge and bulk channel reject it: proof of key missing | Key binding works; plain bearer tokens would not |
| F2 | Not checked in | **Disguised bot.** The S3 bot switches to a browser user agent | Passes the "block declared bots" rule; only the per-IP rate limit slows it | Blocking catches honest bots; other defences are still needed ([09](09-target-architecture.md)) |
| F3 | Not checked in | **Spoofed good name.** `curl -A "GPTBot"` without a token, on `green-oa`, under allow and block | Without a token, the name gets what a browser gets (allow) or a refusal (block) | User-agent strings are not identity |
| F4 | Checked in | **Revocation.** Revoke S1's bot, reuse its live token at the origin and at the bulk channel | Works until the revocation list is polled (10 s) | The real delay. A 4-hour token is safe to give out only because revocation does not wait for expiry |
| F5 | — | **Takedown.** The provider removes one file | Takedown feed entry; the bulk channel removes it (later requests get 410); the ledger records the confirmation | Takedown handling, kept simple by having one operator |

## Setup

```text
compose.yml (in dab-gateway-poc)
  origin       nginx serving fixture files; robots.txt with License: and Content-Usage lines;
               edge: token check, one port per edge rule (8080 allow, 8081 throttle,
               8082 block declared bots), 302 to the channel copy for declared bots
               without a token, Link headers on 401/403/429
  gateway      FastAPI service: terms registry + RSL, /register, OLP /token /introspect /key,
               JWKS, /directory, /ledger, /takedowns, /revocations
  bulk         nginx proxy in front of bulk-app: limits requests without a token
  bulk-app     the "SURF" bulk channel: serve manifests and files without a token, the
               change feed with a token check, report usage, poll takedowns
  harvest      job: copy mirrorable items from origin into the channel, write the
               edge's redirect maps
  verifier     small service used by origin and bulk: JWKS cache, JWT + key-proof check
  bots         scripts: checked in (S1, S2, S4, S5), not checked in (S3, S6, F2), failure demos;
               also serves each bot operator's JWKS for the domain proof
```

- **Gateway code.** One Python package with the layering `api` → `application` → `domain` and in-memory state held by the services.
- **Repository data.** Fixture files with checksums first. Then M3b took a few real DataverseNL datasets and serves them from the toy origin.
- **Libraries.** `pyjwt[crypto]` and `cryptography`.

### Where the code lives

The PoC has its own repository, `dab-gateway-poc`, separate from DAB. Reasons:

- A PoC branch inside DAB would never be merged.
- DAB's delivery pipeline (lint, test, build, package, deploy) would run on every push.
- The PoC can be shared with DANS, SURF or the RSL Collective without sharing DAB.
- The gateway is a sibling service and not a DAB feature.

DAB code was used in one place only: M3b used DAB's Dataverse connector to take the DataverseNL snapshot. The importer and the dependency were removed afterwards, and the snapshot stays as static data. Doc 10 is kept up to date in this repository.

### What the RSL 1.0 spec fixes

Checked against the RSL 1.0 specification on 2026-10-02. These points shape the build:

- **Client authentication.** OLP requires HTTP Basic with a client ID and secret (spec section 5.3.1). Check-in returns both.
- **Token request.** `/token` takes `grant_type=client_credentials`, the `<license>` element the bot accepts, and the `resource` (the `url` of the `<content>` element). So accepting the terms and asking for a token are one step. The response has `token_type: "License"`.
- **Token use.** Bots send `Authorization: License <token>` (section 6.2). A refusal is a 401 with `WWW-Authenticate: License error="…"` and a `Link` header with `rel="license"; type="application/rsl+xml"` (section 6.3).
- **`/key` is not the signing key.** In OLP, `/key` hands out decryption keys for encrypted content (section 5.6). The PoC has no encrypted content, so `/key` refuses every request. The gateway's signing keys are published as a JWKS at `/.well-known/jwks.json`.
- **Bulk downloads fit RSL.** `<alternate>` (section 3.14) can point to the snapshot on the SURF bulk channel, and alternates inherit the licence. The directory is still needed for the change feed and the give-back offers.
- **Usage receipts fit RSL.** `<reporting type="telemetry" profile="…" endpoint="…">` (section 3.12) tells the bot or channel where to send usage reports.
- **Extensions are allowed.** Usage and payment values may be `prefix:name` tokens from other namespaces (Appendix A), and unknown elements in other namespaces are ignored.

What the PoC adds on top of RSL 1.0, and labels as an extension:

- **DPoP key binding.** The token carries `cnf.jkt`, and each request carries a `DPoP` proof header next to `Authorization: License <token>`. The DPoP key must be one of the keys the bot registered. RFC 9449 would use the `DPoP` authorisation scheme; the PoC keeps OLP's `License` scheme instead.
- **`/register`.** OLP leaves registration out of scope (section 5.1). The PoC defines its own endpoint.
- **SSRF guard on check-in.** The gateway fetches the `jwks_url` a bot gives, so it only fetches from hosts on an allowlist (`DABGW_JWKS_ALLOWED_HOSTS`, comma-separated, subdomains included; default `crawler.example.org`, the demo crawler). Other schemes than http(s), credentials in the URL and any IP address (loopback, link-local, cloud metadata) are refused, and redirects are not followed. The PoC deviates in two ways: HTTP is allowed, since the Docker network has no TLS, and the guard is an allowlist of names rather than a block on private address ranges, because the demo hosts are private names. See `jwks_url_allowed` in `dabgw.gateway.domain.bots`.
- **`invalid_dpop_proof` at `/token`.** A missing, bad or unregistered key proof gives this RFC 9449 error code. OLP does not list it.
- **One audience for the network.** OLP leaves the token's audience open. The PoC uses `urn:dabgw:network:surf` for every token, so one token works at any edge and at the channel.
- **Provider-qualified collections.** The token's `collections` claim lists `provider/collection` entries (for example `toy-repo/open-data`), because collection IDs are only unique within a provider. A token opens only its own provider's collections.
- **Four-hour tokens.** Tokens are valid for 4 hours by default (`DABGW_TOKEN_LIFETIME_SECONDS`). Edges check them offline, so revocation works through a polled list (10 s) and does not wait for expiry.
- **Per-provider licence server URLs.** The RSL `server` is `http://gateway:8000/olp/toy-repo`, and `/token`, `/introspect` and `/key` sit below it. Assumption: OLP endpoint paths are relative to `server`.
- **Files without a token on the channel.** Manifests and single files are served to anyone. RSL 1.0 does not provide for access to a channel without a token. An nginx proxy in front limits requests without an `Authorization` header to 5 r/s per address (burst 20) and then answers 429 `slow_down`. Every file carries `Link: <origin URL>; rel="canonical"`, items removed by a takedown answer 410, and paths never held answer 404. Downloads without a token are counted per declared AI bot and reported apart from checked-in bots; RSL 1.0 has no such receipt.
- **Redirect.** A declared AI bot without a token that asks the origin for a file the channel has gets a 302 to the channel copy. RSL does not define this. The standard way is the `<alternate>` in the RSL document, and a bot with a token follows it.
- **Give-back offers.** RSL's `<payment>` states a payment type and does not say what a bot gives back. The offers sit in the terms file and the directory (`giveback`, `giveback_url`) and are absent from the RSL document.
- **403 for the block rule.** CAP lists 401, 402 and 403. The PoC uses 401 for a bad token or key proof, 403 `insufficient_scope` when the token does not cover the collection, and 403 when the edge rule blocks a declared bot without a token. All carry the `Link` headers.

### Edge config: one nginx detail that matters

nginx runs `limit_req` (pre-access phase) **before** `auth_request` (access phase). So one `location` cannot pick a rate limit from the auth result. The workaround:

```nginx
# Outline only. The verifier decides the lane, then traffic goes to one of two
# internal servers, each with its own limit. The edge rule applies in lane_default.
location /files/ {
    auth_request /_verify;                      # 200 = ok (lane in header), 401 = bad token
    auth_request_set $lane $upstream_http_x_lane;
    proxy_pass http://lane_$lane;               # lane_token or lane_default upstreams
}
```

- **Token route.** One rate per bot (25 r/s, burst 50), the same for every checked-in bot.
- **Default route.** First, a declared AI bot that asks for a file the channel has gets a 302 to the channel copy, under every rule. The `return 302` runs in nginx's rewrite phase, before `limit_req`, so redirects are not counted against any limit (under throttle, 10 files gave 10 × 302 and no 429). Otherwise the origin's edge rule applies:
  - allow: normal per-IP limit (20 r/s);
  - throttle: low per-IP limit (2 r/s);
  - block declared bots: a `map` on known bot user agents returns 403.
- **Refusals.** Every 429 and 403 answers with:

  ```text
  Link: <https://gateway/terms/provider.rsl>; rel="license"; type="application/rsl+xml"
  Link: <https://gateway/directory>; rel="alternate"
  ```
- **Bad tokens.** A token that is presented but invalid gets a 401.

## Milestones

| # | Milestone | Done when |
|---|-----------|-----------|
| M0 | Repository `dab-gateway-poc`, `compose.yml` skeleton, fixtures with checksums | Stack starts |
| M1 | Origin edge + verifier with a hand-made key; three edge rules; Link headers | S3 runs under all three rules; a hand-made token gets the token route |
| M2 | Gateway: terms registry, RSL output, `/register` with domain proof, OLP `/token` and `/introspect` with DPoP key binding, JWKS | The crawler goes from robots.txt to a token; a copied token without the key is refused |
| M3 | Directory + bulk channel (harvest, manifest check, token check, usage reports) | S1 and S4 run; origin request count drops |
| M3b | Real data: fetch a few small CC0 and CC BY datasets from DataverseNL through DAB's `DataverseConnector`, add licence reading, serve them from the toy origin, harvest them into the bulk channel | S1 runs on real DataverseNL files; checksums match DataverseNL's |
| M4 | Ledger (append-only, hash-chained), give-back commitments, terms versions | S2 and S5 run; statement per provider |
| M5 | Takedown feed and revocation list | F4 and F5 run |
| M6 | Demo scripts, failure demos, measurements | F1–F5 from one script; numbers recorded |
| M7 | Write-up into the report | Section in the technical report |

The network token (P6) and the redirect (P8) came later. The [direction tracker](direction.md) lists them.

**Stretch:**

- A second bulk channel run by the "repository", using the same spec (a stage 3 test).
- A Web Bot Auth signature check at the edge.
- A ResourceSync change list from the bulk channel.
- A COUNTER-style report from the ledger.

## Progress

The PoC as built is described in [architecture.md](architecture.md) and, step by step with inputs and outputs, in [flows.md](flows.md). The direction tracker, [direction.md](direction.md), says what changed since the first plan and why. The PoC first had four tiers of bots with a rate each. They were collapsed into two states, checked in or not, and the rates moved into the nginx config.

| Milestone | State | Notes |
|-----------|-------|-------|
| M0 | Done | Fixtures: `open-data` (CC BY 4.0, 40 files) and `green-oa` (no open licence, 10 files) |
| M1 | Done | Edge with three rules on three ports, verifier, token route, Link headers. The DPoP code was built here and not in M2 |
| M2 | Done | Terms and RSL (M2a), check-in (M2b), OLP licence server (M2c), crawler bot (M2d) |
| M3 | Done | Directory, harvest, bulk channel, usage reports, crawler on the channel |
| M3b | Done | Real DataverseNL files (CC0 and CC BY 4.0) at the origin and in the bulk channel |
| Signals | Done | robots.txt and `tdmrep.json` generated from the terms (`just signals`) |
| Trace and viewer | Done | `just trace`, `just step`, and `just viewer` at http://localhost:8095: both bots replayed side by side, provider view |
| M4 | Done | Ledger (M4a), give-back commitments (M4b), terms changes (M4c), statements (M4d). S2 and S5 run |
| M5 | Done | Revocation (M5a), takedown feed (M5b), the channel applying it (M5c). F4 and F5 run |
| M6 | Done | `just demo` runs S1–S6, F1–F5, N1 and N2 in one run, about a minute. Results: [Measured](#measured) |
| M7 | Done | The PoC's section for the report: [14 · What the PoC showed](14-poc-findings.md) |
| P6 | Done | One network token: audience `urn:dabgw:network:surf`, provider-qualified collections, valid 4 hours |
| P8 | Done | The edge redirects declared bots without a token to the channel copy (S6). The channel serves single files without a token |

### Open gaps

Each section lists what a pilot would have to fix. The PoC ran without these.

#### M1 and M2 (edge, check-in, licence server)

The rates in the nginx config are demo values and are not advice. `X-Edge-Rule` and `X-Edge-Lane` say why the edge decided as it did; a real edge may not want to. The verifier and the channel load the gateway's keys once at start, so a key rotation needs a restart. Replay caches live in each process, so more than one verifier or channel needs a shared cache. The check-in fetch of a bot's JWKS has a timeout, a size cap and no redirects, and only fetches from hosts on an allowlist (see "SSRF guard" above). The allowlist checks names and does not check the addresses they resolve to, so a listed name whose DNS is changed to point inside would still get through. OLP leaves endpoint paths open; the PoC assumes they sit below the `server` URL. The crawler assumes `/register` is on the host that serves the RSL document and takes the first licence offered.

#### M3 and M3b (directory, harvest, channel, real data)

The harvest needs no token. It stands in for an agreement with the repository (in practice OAI-PMH or ResourceSync). The channel counts a file when it hands it out and not when the download ends, and loses unsent receipts if it dies. The channel also counts files it serves without a token, per AI bot the User-Agent declares (browsers and undeclared bots in one group). Those counts are unverified, since anyone can send a bot name (F2), so receipts, `GET /reports` and statements keep them apart from checked-in bots and never give a bot ID. `GET /reports` is open. An aborted harvest leaves stored files that no manifest lists; the next harvest removes them. A collection named `files` would collide with the channel's file route. The metadata index is at `/metadata/{collection}.json` by convention. The DataverseNL snapshot is fixed (2026-10-02), picked by hand and not refreshed. Most DataverseNL datasets (about 4,600 of 8,900) have custom terms that a bulk channel cannot copy without reading them.

#### Usage declarations, trace and viewer

No major crawler is known to read RSL yet, and no evidence was found that crawlers act on `Content-Signal` or `Content-Usage` beyond robots.txt either (doc 02, U13 in doc 11). The aipref drafts may change. `ai-use` is taken as the closest term to RSL's `ai-input`; `ai-index` has no counterpart. The origin does not send the `tdm-reservation` header. The trace keeps one session at a time and cuts bodies over 2,000 characters. The viewer has no login; it is published on localhost only.

#### M4 (ledger, give-back, terms changes, statements)

All stores are in memory, so a restart starts a new ledger chain and forgets bots, tokens and receipts. The ledger, statements, give-back list and report totals are open to anyone; a pilot would show each provider and bot only its own. A statement covers the whole ledger, is not signed and does not count origin files served by the token route. Give-back is recorded and moves no money; fulfilment is recorded by an admin and nothing checks it. A commitment stays valid when the provider drops the offer. A terms change takes effect at the gateway at once, but tokens issued before it stay valid at the edges and the channel until they expire (4 hours by default). Introspection reports them as not permitted, and revocation is the faster tool. robots.txt and `tdmrep.json` are generated files and do not follow a runtime change. A provider cannot be added or removed at runtime.

#### M5 (revocation and takedown)

The list revokes whole bots and not single tokens. A revocation cannot be lifted. If a poll fails, a server keeps its last list. A takedown identifies one item by path and cannot be withdrawn. Nothing chases a channel that never confirms, and no agreed time is set. The channel and a harvest can write the same manifest at once with no lock. Bots that already hold a file keep it; the change feed tells only those who follow it. What bots owe on a takedown is one line in the terms, for the working group to word (W7).

#### M6 (demo)

All numbers come from one laptop (macOS, Docker Desktop) with every service local. The latencies leave out the network between edge and gateway. That network is what makes introspection slow in practice. F4's delay depends on where in the 10 s poll the revocation falls, so it varies between 0 and 10 s. S5 overwrites the crawler's saved session in `var/trace`. F5 takes down one more file each run, and the next harvest brings it back. N1 registers one more client each run. N2 counts all three edge rules and both routes; an origin needs one rule. Lines of bot code are not counted, because the PoC crawler also traces and runs steps one by one. The not-checked-in bot finds files through a folder page (nginx `autoindex`, on in both routes); a real crawler finds them through landing pages and sitemaps, and the edge answers a file the same way however its URL was found. It does not retry after a 429, and it does not read the channel host's robots.txt after a redirect.

#### P6 and P8 (network token, redirect)

The token is valid for 4 hours (`DABGW_TOKEN_LIFETIME_SECONDS`). Revocation polling is unchanged, so a longer token does not slow revocation. The redirect covers only files the channel has. A browser or a disguised bot is not redirected, because it cannot be told from a person (F2). The origin's nginx reads the redirect maps at reload, so `just up` and `just harvest` reload it; before the first harvest nobody is redirected. The edge includes only its own provider's map folder, and provider and collection IDs in the directory must be plain names. Limits per network (IPv4 /24, IPv6 /48) are advice in [edge/README.md](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/README.md) and are not built. Web Bot Auth is recommended in the report and is not built. Under block the edge refuses a declared bot's folder page too, because the redirect map lists only files. A bot that follows links finds nothing to be redirected, so the redirect under block helps only bots that already know file URLs.

#### Open question: the channel's limit for bots without a token

The channel limits requests without a token to 5 r/s per address, burst 20 (`edge/channel/channel.conf`). That works against the redirect. In S6 a crawler that takes the whole of `open-data` gets 21 of 39 files from the channel, then 429 for the rest. The copy exists to take exactly this load off the origin. What rate should a channel give bots that do not check in, and per what key? A lower limit protects the channel; a higher one makes the redirect worth following. The channel operator decides, as the origin decides its edge rule.

#### Open question: should redirects count against the repository's limit?

In the PoC they are not counted (see "Edge config" above). A 302 is cheap, but the repository still answers one request per file, and at crawler scale the number of requests costs connections, TLS and log lines. Counting them in a separate, generous zone would protect the repository. It would also slow bots down exactly when they are sent to the cheaper copy. Decide after the traffic-split measurement shows how much of the load is declared bots fetching files the channel has, and how much is pages ([09](09-target-architecture.md#how-a-bot-meets-dab-robotstxt-and-the-edge)).

#### P9, reduced (licence per item)

Every file the origin serves carries `Link: <licence URL>; rel="license"` with that item's own licence, and the channel sends the same link next to `rel="canonical"`. This `Link rel="license"` per item is a PoC addition: RSL 1.0 gives the licence of a collection and not of an item. The licence comes from the metadata index. A script after the fixtures job turns the indexes into an nginx map from path to licence (`licences.map`), so the DataverseNL snapshot is covered too. The harvest already took an item only if its own licence is on the list of licences that allow copying (`MIRRORABLE_LICENCES`). So an item with another licence is excluded from the channel and from the redirect map, even in a collection that is open. In the toy fixtures `open-data-0038` has CC BY-NC, so `open-data` has 39 files on the channel. An item without a licence gets no link. This is not the per-item collections model: terms, directory and RSL still work per collection. The licence list is one fixed set; a provider cannot add to it. About 4,600 of the 8,900 DataverseNL datasets have custom terms. The channel would still have to read those to know whether it may copy them.

## Demo script (about 15 minutes)

1. **The problem.** An AI crawler that never checks in takes every file it finds. (S3, allow rule)
2. **The origin's choice.** The same bot under allow, throttle and block. Every refusal points to DAB. (S3)
3. **The redirect.** The same bot follows the origin's 302 to the channel copy without knowing it. The origin serves only the file the channel does not hold, and the provider sees the channel's count under a name nobody verified. (S6)
4. **The good path.** The crawler reads the RSL, checks in within seconds, gets a token and pulls the snapshot from the bulk channel. The origin's request count barely moves. (S1)
5. **Give-back.** The pipeline commits a contribution. The ledger and the statement show it. (S2)
6. **Not everything can be mirrored.** Green open access stays at the origin, where the token gets the files by the token route. (S4)
7. **Terms change.** The provider prohibits commercial training, and token renewal waits for re-acceptance. (S5)
8. **Failures.** F1–F5, with the disguised bot (F2) as the honest limit.
9. **Numbers.**
   - origin load under each edge rule, with and without the bulk channel and the redirect
   - lines of edge config
   - milliseconds per token check
   - revocation and takedown delay
   - all of these come from `just demo`; see [Measured](#measured)

## Measurements to record

| Measure | Why |
|---------|-----|
| Origin requests and bytes, with and without the bulk channel | The core claim: load moves |
| Origin load under allow, throttle and block | What the edge rule is worth |
| Steps and lines for a bot to go from zero to first token | Cost of P1's "free and immediate" |
| Lines of edge config and verifier code for an origin | Adoption cost for repositories |
| Added latency per request (offline check vs. introspection) | Feasibility |
| Revocation and takedown delay | F4, F5 |
| Terms that could not be expressed in RSL | Input for the RSL vs. ODRL question ([RSL terms](../research/solutions/technical/usage-signals/rsl-terms.md)) |
| Traffic split at a real repository: share of requests and bytes from declared AI bots, search engines, other bots and browsers, to files and to pages | Sizes the load that DAB can move to a copy |

To take the traffic split, a repository operator runs Peil (`just peil`) on their own access logs. The steps are in [edge/peil/README.md](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/peil/README.md), how the code works in [Peil code](../peil/code.md). The report contains only aggregated network prefixes, never a full IP address. A User-Agent is a claim, so disguised bots count as browsers: the bot share is a lower bound.

### Measured

From one `just demo` run on 2026-10-19, one laptop (macOS, Docker Desktop), on a stack that had just been started and harvested. Single run: latencies and the F4 and F5 delays vary from run to run. S3 crawls `green-oa` (10 files), because the redirect would send `open-data` requests to the channel. S6 and F2 crawl `open-data` (40 files), S1 takes all of it. The not-checked-in bot also asks for robots.txt and the folder page, so its request counts include two more than its files. Rates and limits are the values in the [short version](#short-version).

| Measure | Result | Scene |
|---------|--------|-------|
| Origin load with the bulk channel | 2 requests (robots.txt and the metadata index), 16.1 kB, no files | S1 |
| Origin load without it | 42 requests, 40 files, 671.4 kB | S1 |
| Keeping the channel's copy current | 1 request at the origin per refresh, for all bots | S1 |
| Origin load under allow | 10 of 10 files, 84.1 kB | S3 |
| Under throttle | 5 of 10 files (44.0 kB), then 429 | S3 |
| Under block | No files: the folder page was refused (403), pointing to the RSL document and the directory. 0.9 kB | S3 |
| Redirect, declared bot under allow | 39 of 40 files answered with a 302; 1 file served at the origin (`open-data-0038`, CC BY-NC and not on the channel); 21 files from the channel, then 18 × 429 from the channel's own limit | S6 |
| What the provider sees of it | 21 files for `GPTBot` in `GET /reports`, kept apart as unverified | S6 |
| Disguised bot under block | 5 of 40 files (93.7 kB), then 429. Only the rate limit stops it; the provider's reports never list it | F2 |
| Zero to first token | 5 requests, 0.02 s | S1 |
| Lines of edge config | 157 (nginx, all three rules, both routes and the redirect) | N2 |
| Lines of verifier code | 135, plus 283 lines of token and proof checks shared with the bulk channel | N2 |
| Offline token check | 0.22 ms | N1 |
| A file at the edge, with a token | 1.88 ms, against 1.22 ms without one (medians of 15) | N1 |
| Introspection instead | 1.07 ms per request, all local | N1 |
| Revocation delay | 7.7 s at the edge and at the channel (poll every 10 s) | F4 |
| Takedown delay | 4.6 s until the channel confirmed (poll every 5 s) | F5 |
| Replayed token | 401 without a proof and with another key's proof, at the edge and the channel | F1 |
| Terms that could not be expressed in RSL | Give-back offers, the content's own licence and whether it may be mirrored, takedowns, revocation, key binding, registration. See [14](14-poc-findings.md#terms-in-rsl-what-fit-and-what-did-not) | — |

The N2 line count includes the redirect lines in `edge.conf`. The channel's own proxy (`edge/channel/channel.conf`) is not counted: it belongs to the channel.

## Sources

nginx phase order: the nginx development guide (phases), plus the `ngx_http_auth_request_module`, `ngx_http_limit_req_module` and `ngx_http_map_module` docs. Standards and bulk protocols are listed in [09](09-target-architecture.md), [12](12-content-scope-and-channel-network.md) and the References sections of the files in [research/solutions](../research/solutions/).
