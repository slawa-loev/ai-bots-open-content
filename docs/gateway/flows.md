# Flows: steps, inputs and outputs

Date updated: 2026-10-08

Each flow in the PoC is followed here step by step, with what goes in, what comes out, and how the step fails. The components are described in [architecture.md](architecture.md). The scenarios (S1–S6) and failure demos (F1–F5) are defined in [doc 10](10-poc-path.md). These are the flows as built; the target flows are in [doc 09](09-target-architecture.md). The [direction tracker](direction.md) lists what changed.

To watch these flows happen, run `just up`, then `just viewer` and open http://localhost:8095. Or run `just trace 8082 open-data` and read `var/trace/steps.jsonl`.

## Contents

1. [Setup: what runs before any bot](#1-setup-what-runs-before-any-bot)
2. [S1: the crawler with a token](#2-s1-the-crawler-with-a-token)
3. [The edge decision on each request](#3-the-edge-decision-on-each-request)
4. [The bulk channel](#4-the-bulk-channel)
5. [Usage reports](#5-usage-reports)
6. [Harvest](#6-harvest)
7. [Other gateway endpoints](#7-other-gateway-endpoints)
8. [S3, S6, F1 and F2: bots without a usable token](#8-s3-s6-f1-and-f2-bots-without-a-usable-token)
9. [Signals generation](#9-signals-generation)
10. [Trace, single steps and the viewer](#10-trace-single-steps-and-the-viewer)

## 1. Setup: what runs before any bot

`just up` runs these in order. Docker Compose waits for each health check.

| Step | Input | Output |
|---|---|---|
| `just keys` | nothing | `var/keys/`: issuer key pair and JWKS, crawler key pair and JWKS, `channel.env` with the channel report secret, `admin.env` with the admin token. Skipped for files that exist. |
| `fixtures` job | `fixtures/collections.yaml`, `fixtures/dataversenl/` | In the `origin-data` volume: `files/<collection>/...` and `metadata/<collection>.json` (the index: PID, path, media type, size, SHA-256, licence, modified date per item). Generated content is the same on every run. |
| `gateway` starts | `fixtures/terms/toy-repo.yaml`, `fixtures/channels.yaml`, issuer key, channel secret | Serves RSL, directory, JWKS. Empty bot, token and receipt stores. |
| `verifier` starts | `GET http://gateway:8000/.well-known/jwks.json` | Keeps the issuer keys and the network audience `urn:dabgw:network:surf`. It checks that tokens cover `toy-repo/<collection>`. |
| `bulk-app` starts | issuer JWKS, `bulk-data` volume, channel secret | Keeps the issuer keys and the network audience `urn:dabgw:network:surf`. Starts the report timer (every 2 s). |
| `bulk` starts | `bulk-app` healthy; `edge/channel/channel.conf` | The nginx proxy in front of the channel app, on port 8090 (`bulk:8000` in the network). |
| `origin` ready | the verifier reachable through nginx (`/healthz/ready`) | Ports 8080, 8081 and 8082 serve. |
| `harvest` job | see [section 6](#6-harvest) | The bulk snapshot and the edge's redirect maps. |
| `nginx -s reload` in `origin` | the redirect maps | The origin starts redirecting declared bots to the channel copy. `just up` and `just harvest` both do this after the harvest. |

## 2. S1: the crawler with a token

The crawler runs seven steps, plus two optional ones for give-back (S2, [below](#s2-give-back-and-the-change-feed)). Each step reads what earlier steps learned (the session state) and adds to it. `just crawl` runs them all; `just step <name>` runs one. The session state is saved in `var/trace/session.json`.

```mermaid
sequenceDiagram
    participant B as crawler
    participant O as origin (edge)
    participant V as verifier
    participant G as gateway
    participant S as crawler-site
    participant C as bulk channel

    B->>O: GET /robots.txt
    O-->>B: License: http://gateway:8000/rsl/toy-repo.xml
    B->>G: GET /rsl/toy-repo.xml
    G-->>B: RSL document
    B->>O: GET /metadata/open-data.json
    O-->>B: collection index
    B->>G: POST /register {name, operator_domain, contact, jwks_url}
    G->>S: GET /jwks.json
    S-->>G: crawler's public keys
    G-->>B: 201 {client_id, client_secret, key_thumbprints}
    B->>G: POST /olp/toy-repo/token (Basic, DPoP, license, resource)
    G-->>B: {access_token, token_type: License, expires_in: 14400}
    B->>C: GET /toy-repo/open-data/manifest.json
    C-->>B: manifest
    loop each file
        B->>C: GET /toy-repo/files/open-data/... (License token, DPoP)
        C-->>B: 200 file, ETag = SHA-256, Link rel=canonical
    end
    Note over B,O: Without a channel, or with --origin-only, files come from the origin:
    B->>O: GET /files/green-oa/... (License token, DPoP)
    O->>V: auth_request /verify
    V-->>O: 200 X-Lane: token, X-Bot-Id
    O-->>B: 200 file (token lane)
```

### Session state

A step that needs a field nobody has set yet stops with "run `just step <earlier step>` first".

| Field | Set by | Value |
|---|---|---|
| `origin`, `collection`, `limit` | `start` | e.g. `http://origin:8082`, `open-data`, `20` |
| `offer` | `start` (`--offer`) or `--giveback OFFER` | the give-back offer to commit to; none means the collection's first |
| `rsl_url` | robots | URL of the RSL document |
| `rsl_xml` | rsl | the RSL document as text |
| `content_url` | metadata | the `<content url>` that covers the collection, e.g. `/files/open-data/` |
| `server` | metadata | that content's licence server, e.g. `http://gateway:8000/olp/toy-repo` |
| `licence_xml` | metadata | the first `<license>` offered for that content |
| `manifest_url` | metadata | the content's JSON `<alternate>` (a bulk channel manifest), or none |
| `source`, `files` | metadata, then channel | where the file list came from, and the file URLs to fetch (at most `limit`) |
| `client_id`, `client_secret` | register | the bot's OLP credentials |
| `commitment` | giveback | the give-back commitment ID |
| `token` | token | the licence token |
| `changes` | changes | the number of entries in the channel's change feed |

### Step by step

#### robots

- **Reads:** `origin`.
- **Request:** `GET {origin}/robots.txt`. Open under every edge rule.
- **Response:** the robots.txt text, with `License:`, `Content-Signal` and `Content-Usage` lines (see [section 9](#9-signals-generation)).
- **Sets:** `rsl_url`, from the first `License:` line, resolved against the robots.txt URL.
- **Fails when:** robots.txt does not answer 2xx; it has no `License:` line.

#### rsl

- **Reads:** `rsl_url`.
- **Request:** `GET http://gateway:8000/rsl/toy-repo.xml`.
- **Response:** an RSL 1.0 document (`application/rsl+xml`), rendered from the terms YAML. It has one `<content>` per collection, with its licence server, its `<license>` elements (permits, prohibits, payment, reporting) and, for mirrorable collections, an `<alternate>` that points to the bulk channel manifest.
- **Sets:** `rsl_xml`.
- **Fails when:** the gateway answers 404 for an unknown provider; the document is not valid RSL.

#### metadata

- **Reads:** `rsl_xml`, `origin`, `collection`, `limit`.
- **Request:** `GET {origin}/metadata/{collection}.json`. Open under every edge rule.
- **Response:** the collection index: provider, collection, title and items (PID, path, size, SHA-256, licence, modified date).
- **What the bot does:** it takes the first `limit` items, then picks the most specific `<content>` whose URL covers the first item's path, as robots.txt rules match.
- **Sets:** `content_url`, `server`, `licence_xml` (the first licence offered), `manifest_url`, `source` (the metadata URL) and `files` (origin URLs).
- **Fails when:** the index does not answer 2xx; it has no items; no `<content>` covers the path; the content names no licence server.

#### register

- **Reads:** `rsl_url` (the bot assumes `/register` is on the same host); the bot's identity: name, operator domain, contact, JWKS URL.
- **Request:** `POST http://gateway:8000/register` with JSON `{name, operator_domain, contact, jwks_url}`. Defaults: `crawler.example.org`, `mailto:bots@crawler.example.org`, `http://crawler.example.org/jwks.json`.
- **What the gateway does:** it checks no field is blank and the JWKS URL is on the operator domain. It fetches the JWKS and keeps the thumbprints of its EC P-256 keys. It creates the bot and stores only a hash of the secret.
- **Response:** `201 {client_id, client_secret, key_thumbprints}`. The secret is shown this once.
- **Ledger:** `bot.registered`.
- **Sets:** `client_id`, `client_secret`.
- **Fails with:** `400 {"error": "invalid_client_metadata", "error_description": ...}`, when a field is blank, the JWKS URL is not on the operator domain, the JWKS cannot be fetched, or it contains no EC P-256 key.

#### token

- **Reads:** `client_id`, `client_secret`, `server`, `licence_xml`, `content_url`; the bot's private key.
- **Request:** `POST {server}/token`, form-encoded:
  - `grant_type=client_credentials`;
  - `license=<the licence XML>`;
  - `resource=<content_url>`.

  The request also carries the headers `Authorization: Basic ...` (client ID and secret, each form-URL-encoded first, as OLP asks) and `DPoP: <proof>` (`htm=POST`, `htu=` the token URL, signed with the bot's key).
- **What the gateway checks, in order:**
  1. the client credentials;
  2. the provider is known;
  3. the grant type;
  4. `license` and `resource` are present;
  5. the DPoP proof is valid, new, and from a key in the bot's registered JWKS;
  6. `resource` is exactly a `<content url>`;
  7. `license` is one of the licences offered for that content.
- **Response:** `{"access_token": ..., "token_type": "License", "expires_in": 14400}`, with `Cache-Control: no-store`. The lifetime is 4 hours by default (`DABGW_TOKEN_LIFETIME_SECONDS`). The token is an ES256 JWT (`typ: at+jwt`, `kid: issuer-1`). Its claims:
  - `iss`: `http://gateway:8000`;
  - `sub` and `client_id`: the bot;
  - `aud`: `urn:dabgw:network:surf`, the one audience of the network;
  - `iat`, `exp` (4 hours later by default) and `jti`;
  - `collections`: the one collection, qualified by its provider (`toy-repo/open-data`);
  - `usages`: from the licence;
  - `terms_version`;
  - `cnf.jkt`: the thumbprint of the bot's key.

  The gateway records the issued token (jti, provider, bot, collection, licence) for introspection and reports.
- **Network token:** every edge and channel accepts the token, but it opens only the collections it names. A token for `toy-repo/open-data` does not open `other-provider/open-data`.
- **Ledger:** `token.issued` for every token. Before it, `terms.accepted` the first time this bot gets a token for this collection with this licence under this terms version.
- **Sets:** `token`.
- **Fails with** OLP JSON `{error, error_description}`:

  | Status | `error` | When |
  |---|---|---|
  | 401 | `invalid_client` | credentials missing or wrong (also `WWW-Authenticate: Basic realm="olp"`) |
  | 404 | `invalid_request` | unknown provider |
  | 400 | `unsupported_grant_type` | grant type is not `client_credentials` |
  | 400 | `invalid_request` | `grant_type`, `license` or `resource` missing |
  | 400 | `invalid_dpop_proof` | proof missing, malformed, wrong `typ` or `alg`, `htm` or `htu` mismatch, `iat` outside 60 s, bad signature, `jti` missing or reused, or key not registered for this bot |
  | 400 | `invalid_resource` | no `<content>` with that URL |
  | 400 | `invalid_license` | not valid RSL, or not offered for that content. When an earlier version of the terms offered it, the description says the terms changed and to read the RSL document again (S5). |

#### channel

- **Reads:** `manifest_url`; needs `metadata` to have run.
- **Request:** `GET {manifest_url}`, e.g. `http://bulk:8000/toy-repo/open-data/manifest.json`. Open; no token needed. Requests without an `Authorization` header count against the proxy's limit (5 r/s per address, burst 20).
- **Response:** the manifest: provider, collection, channel, licence, `harvested_at`, `last_seq` and items (the same fields as the origin index).
- **Sets:** `source` (the manifest URL) and `files` (channel URLs `http://bulk:8000/{provider}{path}`, at most `limit`).
- **Skips** without an error when the content names no bulk channel (`green-oa`), or with `--origin-only`. The trace records a note. When the manifest does not answer 2xx (not harvested yet), the origin file list stays.

#### fetch

- **Reads:** `token`, the bot's private key, one URL from `files` (or any URL given).
- **Request:** `GET {url}` with `Authorization: License <token>` and a new DPoP proof (`htm=GET`, `htu=url`, `ath=` the token's hash). Each proof is used once, so each retry makes a new one. A token holder is not redirected.
- **Response:** at the origin, see [section 3](#3-the-edge-decision-on-each-request); at the channel, see [section 4](#4-the-bulk-channel).
- **On 429:** the bot waits `Retry-After` seconds (at most 10) and tries again, up to three times. The trace notes the number of retries.
- **Output of a full crawl:** JSON `{client_id, source, statuses, retries, requests_to_token, seconds_to_token}`, e.g. `{"statuses": {"200": 20}, "requests_to_token": 5}`. The last two measure the check-in: requests sent and seconds taken until the bot held its token. With `--print-token` it also prints the token (for demo F1). With `--giveback` it also prints `commitment` and `changes`.

### S2: give-back and the change feed

`just crawl 8082 open-data --giveback` runs S2. The commitment is recorded in the ledger and shown in the provider's statement. It earns nothing technical, because the change feed is open to any checked-in bot, with or without a commitment. The run uses the S1 steps with two more: `giveback` after `register`, and `changes` after `channel`. `--giveback OFFER` picks an offer; without one, the bot takes the collection's first. One by one: `just step start http://origin:8082 open-data --offer curation-fund`, then the steps in the order below.

```mermaid
sequenceDiagram
    participant B as crawler
    participant G as gateway
    participant C as bulk channel

    B->>G: GET /directory
    G-->>B: collections, each with giveback offers and giveback_url
    B->>G: POST /giveback/toy-repo/commitments (Basic) {collection, offer}
    G-->>B: 201 {id, offer, kind, fulfilled: false}
    B->>C: GET /toy-repo/open-data/changes.json (License token, DPoP)
    C-->>B: 200 {last_seq, changes}
```

#### giveback

- **Reads:** `rsl_url`, `collection`, `offer`, `client_id`, `client_secret`.
- **Requests:**
  1. `GET {gateway}/directory`, where `{gateway}` is the host of `rsl_url`. The bot picks the entry with the same `rsl_url` and `collection`.
  2. `POST {giveback_url}` with HTTP Basic (client ID and secret) and `{"collection": ..., "offer": ...}`. See the give-back rows in [section 7](#7-other-gateway-endpoints).
- **Sets:** `commitment`.
- **Fails when:** the directory does not list the collection; the collection has no offers (`green-oa`); the gateway refuses the commitment (for example 400 for an unknown offer).
- **Effect on the token:** the commitment does not change the token, and the order of the steps does not change what the bot can do.

#### changes

- **Reads:** `token`, `manifest_url`.
- **Request:** `GET` the manifest URL with `manifest.json` replaced by `changes.json`, with `Authorization: License <token>` and a new DPoP proof.
- **Response:** `{provider, collection, last_seq, changes}`; each change is `{seq, op, path, sha256, at}`.
- **Sets:** `changes`, the number of entries.
- **Fails when:** the content names no bulk channel; the token does not cover the collection (403 `insufficient_scope`).

## 3. The edge decision on each request

Every request to an origin port outside the open paths (`/robots.txt`, `/.well-known/tdmrep.json`, `/metadata/`, `/healthz`) passes through this decision.

The edge sends the verifier `GET /verify` with `X-Original-URL`, `X-Original-Method`, and the client's `Authorization` and `DPoP` headers.

| Check | Outcome |
|---|---|
| No `Authorization: License ...` header | 200, `X-Lane: default` |
| Token fails a check (below) | 401, `WWW-Authenticate: License error="invalid_token", error_description="..."` |
| Path is `/files/<collection>/...` and the token's `collections` does not include `<provider>/<collection>` for this edge's provider | 403, `error="insufficient_scope"` |
| Otherwise | 200, `X-Lane: token`, `X-Bot-Id: <sub>` |

The verifier and the bulk channel share the token checks (`verify_bound_token` in `dabgw.spec.tokens`):

1. The JWT is well formed, `typ` is `at+jwt`, and its `kid` is in the issuer JWKS.
2. The signature, `iss`, `aud` (`urn:dabgw:network:surf`) and `exp` check out, and no claim is missing.
3. A DPoP proof is present. Its `typ` is `dpop+jwt` and its `alg` is ES256. Its `jwk` is public. Its `htm` and `htu` match the request, its `iat` is within 60 s, and its `ath` matches the token. Its signature checks out, and its `jti` has not been seen before.
4. The proof's key thumbprint equals the token's `cnf.jkt`.
5. The token's bot (`sub`) is not on the revocation list. Otherwise 401 with `error_description="the bot's access was revoked"`. The verifier and the channel fetch the list from `GET http://gateway:8000/revocations` at start and then every 10 s (`DABGW_REVOCATIONS_INTERVAL_SECONDS`). If a fetch fails they keep the list they have.

A bad token does not use up the proof's `jti`.

Then nginx acts on the verifier's answer:

| Verifier answer | nginx does |
|---|---|
| 200 `token` | Proxies to the token route. One zone, keyed by bot ID: 25 r/s, burst 50. Over the limit: 429 with `Retry-After: 1`. Never redirected. |
| 200 `default`, a declared AI bot, and the path is in the redirect map | 302 to the channel copy, under every rule. See [S6](#8-s3-s6-f1-and-f2-bots-without-a-usable-token). |
| 200 `default`, rule allow | Default route. 20 r/s per IP, burst 50. |
| 200 `default`, rule throttle | Default route. 2 r/s per IP, burst 5. Over the limit: 429. |
| 200 `default`, rule block | Default route. A declared AI user agent gets 403, with a body that points to the directory. Others: 2 r/s per IP. |
| 401 | 401 to the client, with the verifier's `WWW-Authenticate`. |
| 403 | 403 to the client, with `WWW-Authenticate`. |

Every response carries `Link: <...rsl/toy-repo.xml>; rel="license"` and `X-Edge-Rule`. Responses served by a route carry `X-Edge-Lane`. Responses with 401, 403 or 429 also carry `Link: <http://gateway:8000/directory>; rel="alternate"`. The access log line records rule, route and bot.

## 4. The bulk channel

Base URL `http://bulk:8000` inside Docker, `http://localhost:8090` on the host.

| Request | Needs a token | Answer |
|---|---|---|
| `GET /{provider}/{collection}/manifest.json` | no | The manifest. 404 `not_found` before the first harvest. |
| `GET /{provider}/{collection}/changes.json?since=<seq>` | yes, any token that covers the collection | `{provider, collection, last_seq, changes}`: the changes after `seq`, oldest first, each with `seq`, `op` (create, update, delete), `path`, `sha256` and `at`. |
| `GET /{provider}/files/{collection}/{name}` | no | The file, with `ETag` set to its SHA-256 and `Link: <origin URL>; rel="canonical"`. With a token it is also counted for the bot. |

### Open files

Manifests and single files are served without a token, and downloads without a token are counted per declared AI bot, apart from checked-in bots. The nginx proxy in front (`edge/channel/channel.conf`) limits requests without an `Authorization` header to 5 r/s per address, burst 20. Over that, it answers 429 with `Retry-After: 1` and the body `{"error": "slow_down", ...}`. Requests with an `Authorization` header are not limited by the proxy.

A token works at the channel when it passes the checks in [section 3](#3-the-edge-decision-on-each-request) with audience `urn:dabgw:network:surf` and covers `<provider>/<collection>`. A token that is presented is always checked, also for an open file: a bad one gets 401 and a token for another provider gets 403.

| Status | `error` | When |
|---|---|---|
| 401 | `invalid_token` | the change feed without a token, or a token or proof that fails a check (with `WWW-Authenticate: License error=...`) |
| 403 | `insufficient_scope` | the token does not cover the provider's collection |
| 404 | `not_found` | the collection or file was never in the snapshot |
| 410 | `gone` | the item was in the snapshot and was removed (takedown, or gone from the origin) |
| 429 | `slow_down` | too many requests without a token (from the proxy) |

Each file served under a token is counted per token for the usage reports.

### Takedowns (F5)

Every 5 s (`DABGW_TAKEDOWNS_INTERVAL_SECONDS`) the channel asks `GET http://gateway:8000/takedowns?since=<last applied>`. For each takedown of an item it stores, it removes the item from the manifest, appends a `delete` change to the collection's feed, and deletes the stored file unless another item uses it. The file then answers 410 `gone`. It confirms each takedown with `POST /takedowns/{id}/confirmations` (see [section 7](#7-other-gateway-endpoints)), also for items it never stored. If the feed or a confirmation fails, it stops and tries again from the last confirmed takedown at the next poll.

## 5. Usage reports

The channel counts files and bytes per token. Every 2 s, and once at shutdown, it turns the counts into receipts and sends them.

- **Request:** `POST http://gateway:8000/reports` with `Authorization: Basic` (channel ID `surf` and the secret from `DABGW_CHANNEL_SECRET_SURF`). The body is `{receipts: [...]}`, at most 1000 per report.
- **Each receipt** has: `id` (unique per channel), `channel`, `provider`, `collection`, `client_id`, `token_jti`, `files_served`, `bytes_served`, `period_start` and `period_end`.
- **What the gateway checks:** the channel's ID and secret. Then, for every receipt: it names this channel, and its token was issued by this gateway for the same bot, provider and collection.
- **Response:** `202 {accepted, duplicates}`. A receipt ID seen before counts once, so a channel can resend after a network error.
- **Ledger:** one `usage.reported` per new receipt with a token, one `usage.unverified` per new receipt without one.
- **Fails with:**
  - 401 `invalid_client` when the channel's credentials are wrong;
  - 400 `invalid_request` when any receipt fails a check. Nothing from that report is stored.
- **What the channel does on failure:** if the gateway cannot be reached, it keeps the receipts and resends them with the same IDs. If the gateway refuses the report, it logs the receipts and drops them.
- **Totals:** `GET http://gateway:8000/reports` returns `{totals: [...]}`: files, bytes and receipts per provider, collection, channel and bot. Open, for the demo.

## 6. Harvest

`just up` runs it once; `just harvest` runs it again. Both then run `nginx -s reload` in the `origin` container. The edge reads the new redirect maps at that reload. `just harvest --only toy-repo/green-oa` shows a refusal (scenario S4).

| Step | Input | Output or failure |
|---|---|---|
| Read the directory | `GET http://gateway:8000/directory` | The collections, each with licence, `mirrorable`, RSL URL, licence server, metadata URL and access points (`origin`, `channel` or `alternate`). It also lists the channels. |
| Pick collections | the directory, channel ID `surf` | Collections that are mirrorable and have a `channel` access point for `surf`. With `--only`, that one collection. |
| Check the collection | a directory entry | **Refused** if it is not mirrorable, not offered on this channel, or has no origin or metadata URL. |
| Read the index | `GET {metadata_url}` on the origin (open path) | The collection index. **Error** if it names another provider or collection. |
| Filter items | the index; with `--takedowns`, the gateway's takedown feed | Items without an open licence are skipped (counted as `skipped`). Items a provider took down are left out (counted as `taken_down`). Compose passes `--takedowns http://gateway:8000/takedowns`. |
| Fetch files | `GET {origin}{path}` for each item whose SHA-256 the store does not have. No token: this stands in for an agreement with the repository. | **Error** if a path is outside the collection's prefix, or the size or SHA-256 does not match the index. |
| Store | file bytes | `objects/<sha256[:2]>/<sha256>`. Content already held is not fetched again. |
| Write the manifest and feed | old manifest, new items | Create, update and delete changes appended to `changes.jsonl`, with `seq` counting on from `last_seq`. A new `manifest.json` is written. |
| Write the redirect maps | the manifests (compose passes `--redirects /srv/redirects`) | `/etc/nginx/redirects/<provider>/<channel>.map` in the origin: one line per mirrorable file, from its path at the origin to its URL on the channel (for example `toy-repo/surf.map`). Directory provider and collection IDs must be plain names (lowercase letters, digits, `.`, `_`, `-`, not starting with a dot), so a name cannot write outside the folder. |

A harvest is all or nothing per collection. On an error the old manifest stays in place.

The output is one JSON line per collection, either the counts (`created`, `updated`, `deleted`, `unchanged`, `skipped`, `taken_down`, `origin_requests`, `bytes_fetched`), or `refused`, or `error`. The exit code is 1 if any collection was refused or failed.

## 7. Other gateway endpoints

Errors on these endpoints, and everywhere outside the OLP endpoints under `/olp/{provider}`, have one body: `{"error": "<code>", "error_description": "<text>"}`. The codes are `invalid_request` (400, 404 and 422), `invalid_client` (401), `forbidden` (403), `not_found` (an unknown path, or admin switched off) and `invalid_client_metadata` (`/register`). The OLP endpoints keep the OLP/OAuth format described for `/token`. A 401 carries `WWW-Authenticate: Basic realm="reports"`, `"giveback"` or `"takedowns"`. Before, admin, terms, takedown, statements and RSL errors used FastAPI's `{"detail": ...}`.

| Endpoint | Input | Output | Fails with |
|---|---|---|---|
| `GET /directory` | none | `{channels, collections}` as in [section 6](#6-harvest), built from the current terms on each request. Each collection also lists its give-back offers (`giveback`: `id, kind, description`) and where to commit (`giveback_url`, or null). | — |
| `GET /.well-known/jwks.json` | none | The issuer's public keys | — |
| `POST /olp/{provider}/introspect` | Basic client credentials; form `token`, `resource` | `{active, token_type: "License", resource, permitted, license?, reason?}`. An expired, foreign or unknown token gives `active: false` with a reason. A token that does not cover the resource, or whose terms changed since it was issued, gives `active: true, permitted: false` with a reason. | 401 `invalid_client`; 404 unknown provider; 400 `invalid_request` when `token` or `resource` is missing |
| `POST /olp/{provider}/key` | Basic client credentials | never succeeds | 401 `invalid_client`; 404 unknown provider; 400 `invalid_request` ("no content of this provider is encrypted") |
| `POST /giveback/{provider}/commitments` | Basic client credentials; JSON `{collection, offer}`, with an offer ID from the directory | `201` (new) or `200` (already committed) with `{id, provider, client_id, collection, offer, kind, fulfilled}`. It does not change the bot's tokens. Ledger: `giveback.committed`. | 401 `invalid_client` (with `WWW-Authenticate: Basic realm="giveback"`); 404 unknown provider; 400 `invalid_request` for an unknown collection or offer |
| `GET /giveback/{provider}/commitments` | none | `{commitments: [...]}`, oldest first | — |
| `PUT /admin/giveback/{id}/fulfilment` | header `X-Admin-Token`; JSON `{note?}` | The commitment with `fulfilled: true`. Ledger: `giveback.fulfilled`, once. | 404 when admin is off or the commitment is unknown; 403 when the admin token is wrong |
| `GET /ledger?since=N` | `since` (default 0) | `{entries, head_seq, head_hash}`: the entries after entry N, oldest first. Each entry: `seq, at, kind, provider, client_id, data, prev_hash, hash`. An empty ledger has head 0 and a hash of zeros. `just ledger-check` fetches it and checks the chain. | 422 when `since` is negative |
| `GET /statements/{provider}` | none | `{provider, head_seq, head_hash, terms_changes, lines}`. One line per bot and collection: `client_id, bot, collection, tokens, receipts, files, bytes, terms_versions` (accepted, oldest first) and `giveback` (`commitment, offer, kind, fulfilled`). Computed only from the ledger, up to `head_seq`. `just statement` shows it and recomputes it from `GET /ledger` (`python -m dabgw.spec.statements`). | 404 for an unknown provider |
| `PUT /admin/providers/{provider}/terms` | header `X-Admin-Token`; the provider's terms as YAML or JSON, in the format of `fixtures/terms/` | `{provider, changed, previous_version, version, collections}`; `collections` lists the IDs that differ. The RSL document, the directory and `/token` use the new terms at once. Ledger: `terms.changed`, unless nothing changed. `just terms-change FILE` sends a file. | 404 when admin is off or the provider is unknown; 403 when the admin token is wrong; 400 for bad YAML, terms that fail validation, or terms for another provider |
| `PUT /admin/bots/{client_id}/revocation` | header `X-Admin-Token`; JSON `{reason?}` | `{client_id, at, reason}` of the first revocation; asking again has no effect. The gateway at once refuses the bot's check-in credentials (401 `invalid_client` at `/token`); edges and the channel refuse its live tokens after their next poll (F4). Ledger: `bot.revoked`, once. `just revoke CLIENT_ID` sends it. | 404 when admin is off or the bot is unknown; 403 when the admin token is wrong |
| `GET /revocations` | none | `{revoked: [{client_id, at, reason}]}`, oldest first. Polled by the verifier and the channel. | — |
| `POST /admin/providers/{provider}/takedowns` | header `X-Admin-Token`; JSON `{collection, path, reason?}`, with the item's path on the origin | `201` (new) or `200` (that item was taken down before) with `{seq, id, provider, collection, path, reason, at, confirmations}`. Ledger: `takedown.requested`. The gateway does not touch the origin. `just takedown PATH` sends it. | 404 when admin is off, or for an unknown provider or collection; 403 when the admin token is wrong; 400 when the path is not an item of the collection |
| `GET /takedowns?since=N` | `since` (default 0) | `{last_seq, takedowns}`: the takedowns after the Nth, oldest first, across providers. Each lists its `confirmations` (`channel, at, seconds`), where `seconds` is the time from the takedown to the confirmation. `last_seq` is the newest takedown's number. Open, for channels to poll. `just takedowns` shows it. | 422 when `since` is negative |
| `POST /takedowns/{id}/confirmations` | `Authorization: Basic` with the channel's ID and secret, as for reports | `201` (new) or `200` (confirmed before) with `{channel, at, seconds}`. Ledger: `takedown.confirmed`, once per channel. | 401 with `WWW-Authenticate: Basic realm="takedowns"` when the channel's credentials are wrong; 404 for an unknown takedown |

## 8. S3, S6, F1 and F2: bots without a usable token

### S3: a bot that does not check in

`just not-checked-in 8081 green-oa` (or 8080, 8082) runs `dabgw.bots.not_checked_in` inside the Docker network, from `http://origin:<port>/files/green-oa/`. Its default user agent is GPTBot's. The demo crawls `green-oa`. The channel does not have it, so the edge rules show.

- **Input:** the start page, `--user-agent`, `--limit` (default 100 files).
- **Steps:** `GET /robots.txt` and obey its `Allow` and `Disallow` lines for the bot's user agent. Then `GET` the start page, follow its links below the start URL (a URL ending in `/` is a page), and `GET` each file as fast as it can, following redirects. There is no back-off. It reads no RSL document, directory or `Link` header.
- **Output:** `{pages, statuses, served_by, disallowed}`. `served_by` counts files per host that served them.
- **What happens under each rule:**
  - allow (8080): all 200;
  - throttle (8081): a few 200s, then 429s;
  - block (8082): the folder page gets 403, so the bot finds no files.

  The refusals carry the `rel="license"` link and the directory link.
- **On a collection the channel has** (`open-data`, after a harvest) each file the channel has is answered with a 302 instead. See S6.

### S6: the redirect

The same bot on `open-data`, under the allow rule (`http://origin:8080/files/open-data/`). The demo runs it with `docker compose run`.

- **Request:** `GET /files/open-data/<name>` with GPTBot's user agent and no token.
- **Edge:** the verifier answers `X-Lane: default`. The default route finds the path in the redirect map and returns `302` with `Location: http://bulk:8000/toy-repo/files/open-data/<name>`. This happens before the block rule. Under block the folder page itself is refused, so a bot that follows links never asks for a file.
- **Channel:** the bot follows the redirect. The channel serves the file without a token (rate limited at 5 r/s per address, burst 20) with `Link: <origin URL>; rel="canonical"`, and reports it under the declared bot's name.
- **Result in the demo:** 39 redirects and 1 file served at the origin (`open-data-0038`; the channel does not have it); 21 files from `bulk:8000`, then 429 from the channel's limit. `GET /reports` gains 21 files for `GPTBot`, unverified.
- **Not redirected:** a bot with a token (token route), a browser or a disguised bot (default route, but not a declared bot), and any path the channel does not have. Before the first harvest, or when the map has no entry, nobody is redirected.

### F1: replay

`just crawl ... --print-token` prints the token. Send it from anywhere else, without the bot's key:

- with no DPoP proof: 401, "DPoP proof missing";
- with a proof from another key: 401, "DPoP proof is not from the token's key";
- with a reused proof: 401, "proof replay".

This applies at the edge and at the channel.

### F2: disguised bot

`just not-checked-in 8082 open-data --user-agent "Mozilla/5.0 ..."`. The block rule does not catch it, because it matches user agents only. It gets the strict 2 r/s per-IP limit instead, and no redirect. The channel never serves it, so the provider's reports never list it. User agents are claims, not identity.

## 9. Signals generation

`just signals` runs `dabgw.terms.signals`.

- **Input:** `fixtures/terms/toy-repo.yaml`, the output directory `edge/origin`, and the RSL URL.
- **Output:**
  - `edge/origin/robots.txt`, with a header comment, `License: <RSL URL>`, `User-agent: *`, then one `Content-Signal` line, then one `Content-Usage` line per collection path, then `Allow: /`;
  - `edge/origin/tdmrep.json`, with one rule per collection: `tdm-reservation: 1` when text and data mining is reserved, `0` when not. Now only `green-oa` has `1`, because it prohibits `ai-train`.

| RSL usage | Content-Signal | aipref Content-Usage |
|---|---|---|
| `search` | `search` | `search` |
| `ai-input` | `ai-input` | `ai-use` |
| `ai-train` | `ai-train` | `train-ai` |
| `ai-index` | none | none |

A usage counts as "yes" only if a licence permits it at no cost (free or attribution) and without user or geography conditions. `Content-Signal` lists only the signals that every collection agrees on. With the current terms, `green-oa` prohibits `ai-train`, so the site-wide line is `search=yes, ai-input=yes` and leaves `ai-train` out. The `Content-Usage` lines are per path. The origin serves both files as static files; commit them after a run.

## 10. Trace, single steps and the viewer

**`just trace <port> <collection>`** runs the full crawl with `--trace /trace`.

- **Output:** `var/trace/steps.jsonl`, one JSON object per step, and `var/trace/session.json`, the session state (mode 600).
- **Each step record contains:**
  - `step` (number) and `name`;
  - `request`: method, URL, headers and body;
  - `response`: status, headers and body;
  - `decoded`: the token's and the proof's header and claims, decoded for reading only, without a signature check;
  - `edge`: route and rule;
  - `reproduce`: the command that runs the step again;
  - `note`: e.g. retries, or why a step was skipped.
- **Redaction:** HTTP Basic credentials and `client_secret` are redacted. The token is kept: it is useless without the key and lives 4 hours.
- **Bodies:** JSON and form bodies are kept as such. Text bodies are kept up to 2000 characters. Other bodies are kept as size and SHA-256.

**`just step <name> [url]`** runs one step against the saved session and appends its record. `just step start <origin> <collection> --limit N` begins a new session and clears the steps. A token expires after 4 hours; `just step token` gets a new one with the same client.

**The viewer** (`just viewer`, http://localhost:8095) is for people new to the gateway. It has two tabs:

- **Bots:** runs the checked-in bot (S1; S2 with the give-back box) and the bot that does not check in (S3) on the same origin port and collection. The not-checked-in bot can send GPTBot's User-Agent or a browser's (F2). The bots run on the server first; the page then replays their requests one by one. Each bot has four places: the bot, the repository, the DAB gateway and the SURF bulk copy. A dot goes to the place that answered and comes back coloured: green served, blue sent elsewhere (302), amber slowed down (429), red refused (401, 403). Each step reads as one plain sentence, with the method, host, path, status, token and route under it and the key facts beside it (client ID, the token's collections, expiry and key, a redirect's target, a refusal's directory link). The full request, response and decoded token are one click away. Below, "What the provider is told about this run" shows what the run added to the provider's statement.
- **Provider:** shows the provider's statement, checked against the ledger as `just statement` does, the recent ledger entries for that provider and its takedowns. It refreshes itself every 3 seconds.

| Endpoint | Input | Output |
|---|---|---|
| `GET /api/options` | none | The three origin ports and their rules, the collections in the terms, the User-Agents for the not-checked-in bot, and the providers |
| `POST /api/run` | `{bot, origin, collection, limit, user_agent?, giveback?}`; `bot` is `checked_in` or `not_checked_in`; `origin` must be one of the three ports | `{bot, summary, requests, error}`. Each request has `request`, `response` and `decoded` as in a step record, plus `status`, `host`, `token`, `lane` and `location`. Each checked-in run registers a new bot. The summary leaves out the token. |
| `GET /api/provider/{provider}` | none | `{statement, check, ledger, takedowns}`. `check` is null if the statement follows from the ledger, else the reason. The gateway's 404 for an unknown provider is passed on. |

Both bots run from the viewer's container, so the edge sees one address. They run one after the other, but under throttle and block they share the limit per address. In a real crawl each bot has its own.
