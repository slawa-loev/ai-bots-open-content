# Current architecture of the PoC

Date updated: 2026-10-08

The PoC as it is built now (milestones M0–M7, the crawl trace and the viewer, the network token and the redirect to the channel) is described here. The target design is [doc 09](09-target-architecture.md). The [direction tracker](direction.md) records how the direction changed since. [flows.md](flows.md) gives what each step sends and gets back.

## Short version

- A bot is in one of two states: **checked in** (it has a valid token) or **not**. There are no levels.
- A toy **origin** repository is behind an nginx **edge**. The edge asks a **verifier** about every file request, then serves it by one of two routes: the token route (a valid licence token, one rate per bot) or the default route (the repository's own rule: allow, throttle or block). On the default route, a declared AI bot that asks for a file the channel has is redirected (302) to the channel copy. The code calls each route a `lane`: the headers `X-Lane` and `X-Edge-Lane` and the field `lane` keep that name.
- The **gateway** publishes the terms as RSL, checks bots in, issues licence tokens (RSL's Open License Protocol, OLP), lists where each collection can be fetched (`/directory`) and takes usage reports. It takes **give-back** commitments, takes **terms changes** from the provider while it runs, and records what happens in a hash-chained **ledger**. Give-back is recorded and shown in the statement; it earns nothing technical. From the ledger the gateway builds a **statement** per provider. The provider can check the statement against the ledger itself.
- The **bulk channel** (a stand-in for SURF's) keeps copies of the mirrorable collections. A **harvest** job fills it from the origin and writes the edge's redirect maps. An nginx proxy (`bulk`) is in front of the channel app (`bulk-app`). Manifests and single files are open without a token, with a rate limit for requests without one. Change feeds need a token. Files served under a token are reported to the gateway.
- Tokens are **network tokens**: one audience (`urn:dabgw:network:surf`) for every edge and channel, collections named `provider/collection`, valid for 4 hours. A token opens only its own provider's collections.
- Tokens are bound to the bot's key with DPoP. A token copied without the key is of no use.
- Everything runs in one Docker Compose stack on a laptop. Stores are in memory or on local volumes. Keys are throwaway.

## Components

| Service | Code | Port (host → container) | What it does | Started by |
|---|---|---|---|---|
| `fixtures` | `dabgw.origin.fixtures` | none | One-shot job. Writes the generated collections and the DataverseNL snapshot into the `origin-data` volume. | `just up` |
| `origin` | nginx config in `edge/` | 8080, 8081, 8082 | The toy repository and its edge. One port per edge rule: 8080 allow, 8081 throttle, 8082 block. Redirects declared bots to the channel copy, using the maps in the `edge-redirects` volume. nginx reads them at reload. | `just up` (reloaded by `just up` and `just harvest`) |
| `verifier` | `dabgw.verifier` | 8001 | Answers nginx's `auth_request`: which route, or a 401/403. Polls the gateway's revocation list every 10 s. | `just up` |
| `gateway` | `dabgw.gateway` | 8100 → 8000 | RSL terms, check-in, issuer keys, OLP licence server, directory, usage reports, give-back, ledger, statements, revocation list, takedown feed, admin. | `just up` |
| `bulk` | nginx config in `edge/channel/channel.conf` | 8090 → 8000 | Proxy in front of the channel app. Limits requests without an `Authorization` header to 5 r/s per address (burst 20), then answers 429 `slow_down`. Keeps the name `bulk:8000` that bots and the RSL document use. | `just up` |
| `bulk-app` | `dabgw.bulk.api` | none (behind `bulk`) | SURF bulk channel. Manifests and single files are open; change feeds need a token that covers the collection. Files carry `Link: <origin URL>; rel="canonical"`. Polls the gateway's revocation list every 10 s and its takedown feed every 5 s. | `just up` |
| `harvest` | `dabgw.bulk.harvest` | none | One-shot job. Copies mirrorable collections from the origin into the `bulk-data` volume, leaving out taken-down items. Writes the redirect maps into the `edge-redirects` volume. | `just up` (once), `just harvest`. Both then reload the origin's nginx. |
| `crawler-site` | `python -m http.server` | none (network alias `crawler.example.org`) | The crawler operator's web site. Serves the crawler's public keys at `/jwks.json`. | `just up` |
| `crawler` | `dabgw.bots.checked_in` | none | Scenario S1: the checked-in bot; with `--giveback`, S2. Also runs single steps (`dabgw.bots.step`). | `just crawl`, `just trace`, `just step` |
| `viewer` | `dabgw.bots.viewer` | 8095 | Web page with two tabs: both bots replayed side by side, request by request, and the provider's statement checked against the ledger. | `just viewer` |
| `crawler` | `dabgw.bots.not_checked_in` | none | Scenarios S3 and S6, demo F2: a bot that never checks in. It obeys `robots.txt`, follows a folder page's links and follows redirects, as AI crawlers do today. Runs in the crawler's image. | `just not-checked-in` |
| (host) | `dabgw.demo.run` | none | The demo (S1–S6, F1–F5, N1, N2): runs the scenes and failure demos against the stack, says what each shows and records the numbers. Runs the crawler, its steps and the harvest with `docker compose run`, and calls the gateway's admin API (S5, F4, F5). | `just demo` |

Ports 8000, 8001 and 8090 are open on the host for debugging. Inside the Docker network the services call each other by name (`http://gateway:8000`, `http://bulk:8000`, `http://origin:8080`). The RSL file and the directory use those names, so the crawler and the viewer run inside the network.

## Diagram

```mermaid
flowchart LR
    subgraph bots[Bots]
        crawler[checked in: crawler / viewer<br/>S1 and S2, with token]
        scraper[not checked in<br/>S3, S6 and F2, no token]
    end

    subgraph origin[origin: nginx]
        front[front servers<br/>8080 allow · 8081 throttle · 8082 block]
        lt[lane_token<br/>rate per bot]
        ld[lane_default<br/>redirect, then edge rule]
        maps[(edge-redirects<br/>maps from the harvest)]
        files[(origin-data<br/>files + metadata)]
        front -- auth_request --> verifier
        front --> lt --> files
        front --> ld --> files
        maps -.-> ld
    end

    verifier[verifier :8001]
    gateway[gateway :8000<br/>RSL · register · OLP · directory · reports · give-back · ledger · statements]
    proxy[bulk proxy :8090<br/>5 r/s without a token]
    bulk[bulk-app<br/>manifest · changes · files]
    store[(bulk-data<br/>objects + manifests)]
    harvest[harvest job]
    site[crawler-site<br/>crawler.example.org/jwks.json]

    crawler -- robots.txt, metadata, files --> front
    scraper -- robots.txt, folder page, files --> front
    ld -- 302 to channel copy --> proxy
    scraper -- follows the redirect --> proxy
    crawler -- RSL, register, give-back, token --> gateway
    crawler -- manifest, files, change feed --> proxy
    proxy --> bulk
    gateway -- fetch bot JWKS at check-in --> site
    verifier -- issuer JWKS at start --> gateway
    bulk -- issuer JWKS at start --> gateway
    bulk -- usage receipts every 2 s --> gateway
    harvest -- directory --> gateway
    harvest -- index + files --> front
    harvest --> store
    harvest -- redirect maps --> maps
    bulk --> store
```

## The edge

The origin's nginx config is in [edge/nginx/conf.d/edge.conf](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/nginx/conf.d/edge.conf) and [edge/nginx/snippets/front.conf](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/nginx/snippets/front.conf).

### Front servers

Ports 8080, 8081 and 8082 serve the same content. Each sets `$edge_rule` (allow, throttle or block), so scenario S3 can run under each rule side by side. The redirect applies under every rule.

### Open paths

These skip the verifier under every rule:

- `/robots.txt` (with the `License:` line, `Content-Signal` and `Content-Usage`)
- `/.well-known/tdmrep.json`
- `/metadata/` (the collection indexes)
- `/healthz` and `/healthz/ready`

All other paths pass through `auth_request /_verify`. nginx sends the verifier the original URL, the method, and the `Authorization` and `DPoP` headers. The verifier answers:

- 200 with `X-Lane: default`, when there is no licence token;
- 200 with `X-Lane: token` and `X-Bot-Id`, when the token and its DPoP proof check out;
- 401 with `WWW-Authenticate: License error="invalid_token", ...`, when the token or proof fails a check;
- 403 with `error="insufficient_scope"`, when the token does not cover the collection in the path.

nginx then proxies the request to the route. Each route is an internal server on 127.0.0.1.

| Route | Rule | Limit |
|---|---|---|
| token | any | Per bot ID: 25 r/s (burst 50), the same for every checked-in bot |
| default | allow | Per IP: 20 r/s (burst 50) |
| default | throttle | Per IP: 2 r/s (burst 5) |
| default | block | Declared AI user agents (GPTBot, ClaudeBot, CCBot, ExampleAIBot and others): 403 with a pointer to the directory. Other user agents: 2 r/s (burst 5) |

All rates live in the nginx config and not in DAB. They are demo values. A token route exists under every rule, block included. Getting a token is free (principle P1 in doc 09).

### The redirect

On the default route, before the edge rule, a declared AI bot (the same user-agent list as the block rule) that asks for a file the channel has gets `302` to the channel copy. This happens under every rule. The token route, browsers and disguised bots are not redirected: a bot with a token finds the channel through the RSL document, and a browser cannot be told from a person (F2). The map from path to channel URL is written by the harvest into `/etc/nginx/redirects/<provider>/<channel>.map` (for example `toy-repo/surf.map`). The edge includes only its own provider's folder, so another provider's map cannot redirect its files. Provider and collection IDs in the directory must be plain names. nginx reads the maps at reload, so `just up` and `just harvest` reload the origin's nginx after the harvest. Before the first harvest nobody is redirected. Scene S6 shows it: the origin answers 20 times with a 302 and serves no file.

Every response carries these headers:

- `Link: <http://gateway:8000/rsl/toy-repo.xml>; rel="license"` (RSL 1.0 section 6);
- `X-Edge-Rule` (the port's rule) and `X-Edge-Lane` (the route that served it). These are there for the trace; a real edge may not want to say;
- on 401, 403 and 429 also: `Link: <http://gateway:8000/directory>; rel="alternate"`;
- on 429 also: `Retry-After: 1`.

The access log is JSON lines in `var/log/origin/access.log`: status, URI, user agent, IP, rule, route and bot. `just origin-log` follows it.

## Trust: keys, audiences and secrets

| What | Who has the private part | Who checks it | Where |
|---|---|---|---|
| Issuer key (`issuer-1`, EC P-256) | gateway | verifier and bulk channel, through `GET /.well-known/jwks.json`, fetched once at start | `var/keys/issuer.key.pem` |
| Crawler bot key (`crawler-1`, EC P-256) | crawler and viewer | gateway at `/token` (is the proof key in the bot's JWKS?); verifier and channel on every request (is the proof key the token's `cnf.jkt`?) | `var/keys/crawler.key.pem`; public set served by `crawler-site` |
| Client ID and secret | bot | gateway at `/token` and `/introspect` (HTTP Basic). Stored there as a hash only. | returned once by `/register`; the bot keeps it in `var/trace/session.json` (mode 600) |
| Channel report secret | bulk channel and gateway | gateway at `POST /reports` (HTTP Basic, channel ID and secret) | `var/keys/channel.env` as `DABGW_CHANNEL_SECRET_SURF` |
| Admin token | operator | gateway at `/admin/...` (`X-Admin-Token`) | `var/keys/admin.env`, written by `just keys`. Without `DABGW_ADMIN_TOKEN` the admin endpoints answer 404. |

`just keys` writes the key pairs and the channel secret, unless they exist. `just up` runs it first. `var/` is in `.gitignore`.

### Audience and scope

A licence token has one audience, `urn:dabgw:network:surf`. Every edge and channel in the network accepts it. Its `collections` claim lists collections as `provider/collection` (for example `toy-repo/open-data`). The verifier is told its provider (`DABGW_PROVIDER`), and the channel takes the provider from the request path, so a token opens only its own provider's collections. One token works at the origin and at the channel, for the collections it lists and nowhere else.

### Lifetime

A token is valid for 4 hours by default (`DABGW_TOKEN_LIFETIME_SECONDS`). Edges check it offline. A revoked bot is refused at the next poll of the revocation list (10 s), so the long lifetime does not slow revocation down.

### Bot check-in

At `/register` the gateway fetches the bot's JWKS. The JWKS URL must be on the operator domain the bot gives, and must contain at least one EC P-256 key. Only those keys can be bound to tokens. A checked-in bot gets a token on request; there is nothing else to earn.

## Where the data comes from

| Data | Source | Read by |
|---|---|---|
| Licence terms per collection | [fixtures/terms/toy-repo.yaml](https://github.com/slawa-loev/ai-bots-open-content/blob/main/fixtures/terms/toy-repo.yaml); the S5 change in [fixtures/terms-variants/](https://github.com/slawa-loev/ai-bots-open-content/tree/main/fixtures/terms-variants) | gateway (renders RSL, builds the directory), `just signals`, viewer (collection list) |
| Bulk channels | [fixtures/channels.yaml](https://github.com/slawa-loev/ai-bots-open-content/blob/main/fixtures/channels.yaml) | gateway (directory, report secrets) |
| robots.txt and tdmrep.json | [edge/origin/](https://github.com/slawa-loev/ai-bots-open-content/tree/main/edge/origin), generated from the terms by `just signals` | origin (served as static files) |
| Generated collections | `fixtures/collections.yaml`, through the `fixtures` job | origin (`origin-data` volume) |
| Real DataverseNL files | `fixtures/dataversenl/`, a fixed snapshot (2026-10-02) | origin (`origin-data` volume) |
| Bulk snapshot | the harvest job; the bulk channel removes taken-down items | bulk channel (`bulk-data` volume) |
| Redirect maps | the harvest job, one folder per provider | origin's nginx (`edge-redirects` volume, read at reload) |
| Crawl trace | `just trace`, `just step` | `var/trace/steps.jsonl` and `session.json` |
| Demo numbers | `just demo` | `var/demo/results.json` |

The collections:

| Collection | Licence | Mirrorable | On the bulk channel | RSL terms |
|---|---|---|---|---|
| `open-data` | CC BY 4.0 | yes | yes | all usages, attribution |
| `green-oa` | none | no | no | search, ai-index, ai-input; ai-train prohibited; free |
| `dvnl-cc0` | CC0 | yes | yes | all usages, free |
| `dvnl-cc-by` | CC BY 4.0 | yes | yes | all usages, attribution |

The bulk store's layout on disk is:

```text
objects/<sha256[:2]>/<sha256>          file content, stored once per checksum
<provider>/<collection>/manifest.json  what the channel holds of the collection
<provider>/<collection>/changes.jsonl  the change feed, one change per line
```

## Code layout

The package is `src/dabgw/`. Each service follows the same layering as DAB: `api` → `application` → `domain`, with `connectors` behind ports where a service talks to the outside (the gateway keeps its state in memory and has no persistence layer; `persistence` exists in the bulk channel only). Inner layers do not import outer ones.

| Module | What it contains |
|---|---|
| `spec` | Wire formats that more than one service shares: RSL parsing and rendering (`rsl`), licence tokens and their checks (`tokens`), trust settings (`trust`), the directory (`directory`), usage receipts (`receipts`), the ledger format and chain check (`ledger`), statements built from the ledger and their check (`statements`), polite retry on 429 (`retry`) |
| `terms` | The terms model, loading from YAML and keeping each version (`registry`), robots.txt-style path matching (`matching`), and the declarations generator (`signals`) |
| `crypto` | DPoP proofs and the replay cache (`dpop`), key files and JWK thumbprints (`keys`) |
| `gateway` | `api`, `config`; `application`: `licensing` (OLP), `registration` (check-in), `reporting` (usage receipts), `errors` (the one refusal type), `ledger` (appends entries), `giveback` (commitments), `terms` (terms changes); `domain`: bots, directory, licences; `connectors/jwks` (fetches bot key sets); state is in memory: bots in `registration`, issued tokens in `licensing`, the ledger in `ledger`, usage totals summed from the ledger |
| `verifier` | `api` (the `auth_request` endpoint) and `application` (the route decision) |
| `bulk` | `api`, `harvest` (command line, also writes the redirect maps); `application`: `harvesting`, `serving`, `takedowns`, `usage`; `domain` (manifest, change feed); `connectors`: `http` (origin reader), `reports` (sends receipts), `takedowns` (reads the feed); `persistence/files` (the snapshot store) |
| `bots` | `checked_in` (S1, S2), `not_checked_in` (S3, S6, F2), `step` (one step at a time), `trace` (records steps), `viewer` (web page and `viewer.html`) |
| `origin` | `fixtures` (generated collections and the copy of the DataverseNL snapshot), `models` (the metadata index) |

## What is not real

These are PoC shortcuts. Each is a decision to revisit before a pilot; see [doc 11](11-open-questions-risks-and-decisions.md).

- **State lives in memory.** The gateway keeps bots, issued tokens, receipts and the ledger in memory. A restart forgets every bot, and tokens issued before it no longer introspect. The DPoP replay caches are per process.
- **One process each.** The replay cache works only because there is one verifier and one channel. More replicas need a shared cache.
- **Keys are loaded once.** The verifier and the channel fetch the issuer JWKS at start. Key rotation needs a restart.
- **HTTP inside Docker.** No TLS. Host names such as `gateway` and `crawler.example.org` exist only in the Docker network.
- **One provider.** Only `toy-repo` has terms. The verifier and the edge's redirect include are set for it.
- **The harvest uses the origin's public URLs, without a token.** This stands in for an agreement with the repository (in practice OAI-PMH or ResourceSync).
- **Receipts can be lost.** The channel keeps unsent receipts in memory and loses them if it dies. Downloads without a token are not counted at all.
- **The redirect covers files the channel has, for declared bots only.** A browser or a disguised bot is not redirected. Limits per network (IPv4 /24, IPv6 /48) are advice in [edge/README.md](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/README.md) and are not built.
- **The viewer has no login.** It is published on localhost only. Its two bots share one address at the edge.
- **The ledger is open.** Anyone can read `GET /ledger`. Its hash chain shows tampering but does not prevent it, and the head hash is not published anywhere else.
- **Give-back moves no money.** A commitment and its fulfilment are only recorded. They earn nothing technical.
- **Terms changes take effect only at the gateway.** `just terms-change` changes the RSL document, the directory and what the licence server accepts. robots.txt and `tdmrep.json` are static files from `just signals`, and the bulk channel learns about mirroring only at its next harvest. Tokens issued before a change work at the edge and the channel until they expire (up to 4 hours); revocation is the faster tool.
- **Statements are not signed.** `just statement` checks a statement against the ledger, but both come from the gateway.
- **Revocation is a polled list.** The verifier and the channel learn of a revocation at their next poll of `GET /revocations` (every 10 s in the stack). A revoked bot's live token therefore works for up to that long and not for the token's 4 hours. The list lives in memory, and a revocation cannot be lifted.
- **Takedowns apply only to the bulk channel.** The gateway does not remove the file from the origin; that is the provider's job. The channel and a harvest both write the snapshot, with no lock between them.
- **No encrypted content.** `/key` always refuses.
