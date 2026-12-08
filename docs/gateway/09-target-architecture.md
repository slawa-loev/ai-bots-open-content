# 09 · Target architecture: DAB as a governance layer for machine access

Date updated: 2026-10-08 (see the [direction tracker](direction.md) for what changed and why)
Stack layers: L3, L4a, L4b, L5, L6 (kit only), L8, L9

## Short version

- **Scope.** Academic output that is already freely available: publications, datasets, digitised library collections. The problem is load and reciprocity. Access control is not at issue. Restricted data, TREs and licensed library content are out of scope.
- **DAB governs the service and not the legal right.** Open licences and copyright law (DSM Art. 3 and 4) already decide who may read and mine this content. What DAB offers is a **cheap, cooperative way in**: check in, accept the terms, be logged, and give back. DAB moves load to a copy and makes cooperating cheap.
- **What DAB does.** Four things:
  - publish the providers' terms in **RSL**, robots.txt and aipref, from one terms file;
  - let bots **check in** with keys and without institutional login;
  - issue **tokens** (OLP-compatible), valid across the network for hours;
  - keep the **ledger** of acceptances, usage, give-back and takedowns.

  DAB never handles the content.
- **How a bot finds DAB.**
  - **robots.txt** carries a `License:` line pointing to the terms and the check-in. Polite bots read it before crawling.
  - The repository's **edge** (nginx or a CDN) decides which requests pass. It checks tokens itself, with keys it has cached. It redirects declared AI bots without a token to the bulk channel's copy of a file. When it throttles or blocks a bot, the response points to DAB.
- **Two states.** A bot is checked in (it has a valid token) or it is not. Rates are set in each edge's nginx config. DAB sets none. Give-back is recorded in the ledger and in statements. It earns nothing technical.
- **Edge rule for bots without a token: the repository's choice.** Allow, throttle or block. Blocking declared bots is allowed, because **registration is always free and self-service** (P1).
- **Four kinds of bots.** Polite mass crawlers, disguised scrapers, cooperative harvesters and user-driven agents need different answers. The full gateway is for the harvesters; the others get the published declarations, the redirect or edge limits ([15](15-bot-groups-and-crawl-scale.md)).
- **Bulk downloads: SURF first.** A national operator such as SURF could run one central bulk channel with the files of clearly open items from participating repositories. That is what takes the load off the origins. The content is the same for every bot. The protocol stays open, so repositories or others could serve bulk downloads later with the same tokens and logs. That is on hold.
- **Give-back is configurable** per provider and collection: free, attribution, contribution, fee or in kind. It is recorded, and it buys no rights and no technical advantage.
- **Exclusive access is dropped.**
- **Part of DAB or not.** This is a **sibling service under the DAB name** (the "DAB gateway") and is not a feature of today's DAB. It reuses DAB's repository connectors, policy discovery, layering and deployment. It does not reuse DAB's login, eligibility checks, review or TRE flow.

## Design principles

| # | Principle | What it rules out |
|---|-----------|-------------------|
| P1 | **Registration is always free and self-service, and a checked-in bot always has the token route.** Checking in is free, automatic and immediate. Each origin then chooses its edge rule for unknown bots: allow, throttle or block. | Paid-only machine access; a check-in that needs approval; "pay or go away" |
| P2 | **Conditions attach to the service and not to the legal right.** DAB attaches conditions to the service it offers and none to the legal right to read or mine. | Charging for the Art. 3 right; contract terms against Art. 3 users |
| P3 | **No exclusivity.** Nothing is offered early or only to paying bots. | Early or exclusive access to open content for paying bots |
| P4 | **Move the load; do not proxy it.** Bulk traffic goes to a channel built for it. DAB's own API handles only small requests: check-in, token, directory. | DAB as a proxy that every byte passes through |
| P5 | **Open protocol.** Start with one bulk channel, run by a national operator such as SURF. Keep the token, receipt and channel formats open from day one, so others can join later without a redesign. | A design that only works with one operator |
| P6 | **Providers own their terms.** The terms come from the provider (or from the licence, labelled as such). DAB publishes and applies them. | DAB setting terms for other people's content |
| P7 | **Keys instead of logins.** Bots prove who they are with keys: tokens bound to the key (DPoP), plus optional checks on the organisation. No institutional IdP. | Requiring SRAM/eduGAIN for crawler operators; state per site in a crawler |
| P8 | **Honest labels.** Each term is marked gated (checked) or declared (recorded) ([after the download](../research/solutions/technical/after-the-download/README.md)). | Claiming DAB enforces "no training" or attribution |
| P9 | **Evidence by default.** Acceptances, tokens, usage and give-back are logged, and the log can be checked. | Decisions or usage that leave no trail |
| P10 | **Standards first.** RSL/OLP, aipref, OAuth, DPoP, and ResourceSync/OAI-PMH for harvesting ([12](12-content-scope-and-channel-network.md)). | A DAB-only protocol that bots will not implement |

Blocking is allowed under P1. An earlier draft said "fast lane, not gate": bots without a token always keep the origin's normal service. An origin may want to block recognised bots without a token, and doing so reduces load. That is fair, as long as checking in costs nothing and takes minutes. Then blocking means "register first" and does not mean "pay". FAIR principle A1.2 allows authentication where needed. Humans keep browsing as before. Whether to block stays each repository's choice, and the working group should agree on a default (W1 in [11](11-open-questions-risks-and-decisions.md)).

## Checked in or not

A bot is in one of two states.

| State | How a bot gets there | What it gets |
|-------|----------------------|--------------|
| Not checked in | Nothing | Public pages, the published usage declarations, OAI-PMH, whatever the origin's edge rule gives unknown bots. Declared AI bots are redirected to the channel copy of a file. Single files at the channel, behind an nginx limit. |
| Checked in | Self-service API, **free and immediate**: public key (JWKS) on the operator's domain, operator name, contact, user-agent names, declared purpose. Accepts the terms. | A token: the token route at every edge and the change feeds at the channel. Usage is recorded in the ledger. |

Notes:

- **Rates live in each edge's nginx config and not in DAB.** The PoC's edge keeps one zone for the token route, keyed by bot ID (25 requests a second, bursts of 50). Requests without a token are limited per address (20 a second under allow, 2 a second under throttle and block). Each repository sets its own numbers ([edge kit readme](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/README.md)).
- **Give-back earns nothing technical.** A bot's give-back (payment, compute, attribution) is recorded in the ledger and shows in the statements per provider. It does not change the rate or the feeds a bot gets. The PoC first had tiers and levels; they were collapsed into these two states ([tracker](direction.md)).
- **Research organisations under Art. 3** need no give-back. Their mining right does not depend on it (Art. 7). They can still choose to contribute.
- **A bot that only signs, without checking in, is not checked in.** A state for that would reward throwaway domains. Those cost nothing ([bot verification](../research/solutions/technical/bot-verification/README.md)).

## How a bot meets DAB: robots.txt and the edge

Neither one forwards traffic to DAB. robots.txt tells bots where the terms are. The edge decides each request and gives the same pointer to any bot it refuses.

| Where | When | What it does |
|-------|------|--------------|
| **robots.txt** at the origin | Before crawling, for bots that read it | `License: https://dab.example/terms/<provider>.rsl` and an aipref `Content-Usage` line. The RSL file points to DAB's check-in and licence server. |
| **Edge** (nginx, Caddy, CDN worker) | Every request | (a) Checks a token locally, against DAB's published key. No call to DAB. (b) Sends a request with a valid token by the token route, with its own rate. (c) Redirects a declared AI bot without a token to the channel copy, when the channel has the file. (d) Applies the origin's edge rule to other requests without a token. (e) When it throttles or blocks, answers 429 or 403 with `Link` headers to the RSL file and the channel directory. |

**Edge rule for bots without a token**, chosen by each origin. The redirect comes first, under every rule: a declared AI bot that asks for a file the channel has gets the same 302 under allow, throttle and block. So the rule acts on what is left: pages (robots.txt, listings, landing pages, search), files the channel does not have, and bots that pose as browsers.

| Rule | Effect on load (on what the redirect leaves) | Effect on bots |
|------|----------------|----------------|
| Allow | None | No reason to check in except the token route and change feeds |
| Throttle (suggested default) | Medium | Crawling works but is slow; the 429 says where the fast way is |
| Block declared bots | High, for bots that name themselves | "Register first"; free and immediate under P1. Pages are refused, so a bot that follows links finds no file to be redirected for |

### What blocking does not catch

Blocking catches bots that declare themselves (GPTBot, ClaudeBot, CCBot and the like). Those are the bots most likely to check in anyway. Bots that pose as browsers, often behind residential proxies, are not caught by it. Against them the origin still needs its usual defences: rate limits per IP range, proof-of-work challenges, bot scoring ([blocking and throttling](../research/solutions/technical/blocking-and-throttling/README.md)). DAB makes good behaviour cheap. It does not make bad behaviour impossible. Limits per network (IPv4 /24, IPv6 /48) are advice in the edge kit and are not built.

### The redirect

A declared AI bot without a token that asks the origin for a file the channel has gets a 302 to the channel copy. Browsers, disguised bots and bots with a token are not redirected. The harvest writes one map per provider (`/etc/nginx/redirects/<provider>/<channel>.map`). Each edge reads only its own provider's folder, so another provider's map cannot redirect its files. Provider and collection IDs in the directory must be plain names. The channel answers with `Link: <origin URL>; rel="canonical"`, so search engines and citations keep pointing to the repository, and with 410 once an item is taken down.

The redirect moves the cost of a download. It does not move the request: the repository still answers one request per file, but with a few hundred bytes from a map in memory instead of the file. In the PoC's nginx the redirect runs before the rate limit, so the repository's limit does not count redirects. A redirected bot is held only by the channel's own nginx limit. That limit protects SURF's budget. A declared bot without a token therefore gets the channel's limit and not the repository's rule. The channel's limit sets the gap that makes checking in worth it. Whether redirects should count against the repository's limit is open until the traffic-split measurement ([10](10-poc-path.md#open-gaps)).

### One token for the network

A checked-in bot gets a token with one audience for the whole network (`urn:dabgw:network:surf`). The token is valid for hours (4 by default). Every edge and the channel accept it, but it opens only the collections of its own provider, because the `collections` claim lists them as `provider/collection`. Revocation polling is unchanged (every 10 seconds), so a longer token does not slow revocation. The bot keeps no state per site ([15](15-bot-groups-and-crawl-scale.md)).

### Signed requests (Web Bot Auth)

The report recommends signed requests: a bot signs each request with its key (RFC 9421, as profiled by the Web Bot Auth draft), so the edge knows the bot without a token round trip. They are not built in the PoC. Cloudflare and AWS WAF already check them.

### What the redirect does not cover

Search result pages and facets have no channel copy. Disallow them for bots in robots.txt and offer a full item list or sitemap instead, so a crawler has no reason to walk them. Files the channel does not have, such as green open access content, stay at the origin.

### Pages may be most of the load

Reports so far describe crawlers that walk the pages people read and get lost in faceted search. Gutenberg's bulk files did not stop the scraping ([site design](../research/solutions/technical/blocking-and-throttling/site-design.md), [data dumps](../research/solutions/technical/bulk-downloads/data-dumps.md)). If that is true for Dutch repositories, the redirect matters less. The edge rule, robots.txt with a sitemap, and landing pages on the channel (on hold, P11 in the [tracker](direction.md)) then matter more. This is a hypothesis: the traffic-split measurement has to show how load divides by kind of request (page, search, file, API) as well as by bot.

## Bulk downloads: SURF first

Here, SURF stands for the role of a national operator. It is a design assumption. The design describes no agreement.

The edge makes traffic orderly. The **bulk channel** is what removes load. A bot downloads snapshots and change lists, or is redirected there file by file, instead of crawling the origin. The origin is read once per change instead of once per bot.

### Stages

| Stage | Who serves bulk downloads | What it covers | Status |
|-------|---------------------------|----------------|--------|
| **1. Terms and tokens only** | Nobody; bots crawl the origin with tokens | All items | Built |
| **2. SURF central bulk channel** | A national operator such as SURF could harvest from participating repositories. It would serve single files and manifests without a token and change feeds to token holders | Content only for mirrorable items: CC BY, CC0, public domain | Built |
| **3. More operators, same protocol** | Repositories serve their own bulk downloads, or SURF hosts free-to-read items on a repository's behalf, after a legal check | Their own content; possibly green open access and Taverne copies | On hold: nobody has asked for it yet, and it needs a legal check first |
| **4. Open mirror network** | Anyone who passes a node conformance test | Mirrorable items | On hold: all the trust problems in [12](12-content-scope-and-channel-network.md) with no demand to justify them |

### What the channel serves

- **Manifests and single files are open without a token.** An nginx proxy in front of the channel limits requests without an `Authorization` header to 5 a second per address, with a burst of 20, then answers 429 `slow_down`. Downloads without a token are counted per declared AI bot, apart from checked-in bots.
- **Change feeds need a token.** The token must be DPoP-bound and cover the collection. Any checked-in bot qualifies. There is no gate by speed or by obligations.
- **Every file carries** `Link: <origin URL>; rel="canonical"`.
- **Items removed per the change log return 410.** Paths the channel never held return 404.

An earlier draft gated the channel by speed and obligations, and offered records for every item. Both were dropped. The redirect plus open single files is enough, and a gate would only push bots back to the origin ([direction tracker](direction.md), B4). Item records on the channel are on hold until a traffic-split measurement shows they are needed (P10).

### SURF as an independent mirror or as a host on a repository's behalf

This decides what SURF may carry.

- **Independent mirror.** SURF copies and serves content under its own name. That is only lawful for items whose licence allows redistribution: CC BY, CC0 and public domain. This is the stage 2 default.
- **Host on the repository's behalf.** SURF serves the repository's content under an agreement with the repository, like a hosting provider. Whether that also covers free-to-read items without a reuse licence (Taverne copies, many green open access copies) is a legal question. Do not assume it until that is checked (stage 3, on hold).

### What SURF's bulk channel needs

- **Harvesting from each platform:** Dataverse API and direct S3 download, OAI-PMH plus file links, ResourceSync where it exists (DSpace, OJS). Platform support varies, so this is the main build cost ([12](12-content-scope-and-channel-network.md)).
- **Per-item terms** from the content index. Only items whose licence allows copying are "mirrorable"; the default is "no". Real repositories set licences per item, and file URLs do not show them. Collections as a class of terms, with each item joining by its own licence, are on hold (P9 in the [tracker](direction.md)). Per-item `Link rel=license` headers are worth a mention in the report.
- **Redirect target:** stable URLs per file that the origin's edge can map to, a `rel="canonical"` `Link` header back to the origin, and 410 after a takedown.
- **Checksums** checked against the origin's metadata.
- **Token check, usage receipts and a takedown feed** from the origin, built to the same open spec that later operators would use.
- **Costs** fall on the operator: storage and bandwidth. Give-back can cover them through a fund or by having the largest downloaders pay transfer costs (as arXiv does).

## Components

```text
                ┌───────────────────────────── DAB gateway ─────────────────────────────┐
 Providers ────▶│ Terms registry                     Check-in API                         │
 (repositories, │ per provider / collection:         bot registration, key, domain proof, │
  libraries)    │ usages, give-back, takedown line,  terms version                        │
                │ licence-derived defaults                                                │
 Repository ───▶│ Content index (reuses DAB          Licence server (OLP-compatible)      │
 metadata       │ connectors): items, licence,       /token, /introspect, /key; tokens    │
 (Dataverse,    │ mirrorable flag, checksums         bound to the bot's key               │
 OAI-PMH, …)    │ Channel directory                  Ledger                               │
                │ where each collection is served    acceptances, usage receipts,         │
                │ in bulk                            give-back, takedowns; append-only    │
                │ Publishing: RSL files, robots.txt and aipref lines, ODRL/Croissant export│
                └──────────────┬───────────────────────────────┬────────────────────────┘
                               │ public key, directory          │ usage receipts
                ┌──────────────▼──────────────┐   ┌────────────┴─────────────────────────┐
                │ Origin edge                 │   │ SURF bulk channel (stage 2)          │
                │ repository's nginx / CDN    │   │ harvest, check checksums, serve      │
                │ + DAB edge kit: token check,│   │ single files and manifests (open,    │
                │ edge rule, redirect, pointer│   │ rate limited), change feeds to token │
                │ to DAB                      │   │ holders, report usage, apply         │
                │                             │   │ takedowns.                           │
                └──────────────┬──────────────┘   └──────────────────────────────────────┘
                               ▼
                Origin repositories, unchanged (Dataverse, DSpace, Pure, library platforms)
```

| Component | Role | Reuses from DAB | Notes |
|-----------|------|-----------------|-------|
| Terms registry | Stores each provider's terms per collection; produces RSL, robots.txt and aipref | Policy discovery (reads existing ODRL files); vocabulary approach | Defaults from the licence, labelled "derived from licence"; the provider confirms |
| Content index | Knows the items, their licence, whether they may be mirrored, their checksums | PID resolution, `DataverseConnector`, `RepositoryPort` | Add OAI-PMH, ResourceSync and Signposting readers for non-Dataverse sources |
| Check-in API | Bot registration and revocation | Nothing (new) | Self-service and immediate. A bot is checked in or not. |
| Licence server | Issues and checks tokens | `pyjwt[crypto]` is already a dependency | OLP endpoints first; plain OAuth `client_credentials` as an alias |
| Channel directory | Says where each collection is served in bulk; lists the keys of checked-in bots for edges to poll | Nothing (new) | One entry per collection (SURF or "origin only"). Provider and collection IDs are plain names. |
| Ledger | Records acceptances, usage, give-back, takedowns | The idea behind the unused `workflow_logs` table | Hash-chained from the pilot on |
| Edge kit | Reference config for origins | nginx setup in `compose.yml` | Token check, the token-route zone, the redirect and the three edge rules; per-network limit advice. nginx first, CDN worker later |
| Bulk channel | SURF's file and change-feed service | Nothing (new) | Built to an open spec so later operators could reuse it |

## Flows

### Flow 1: discover

```text
Polite bot fetches robots.txt at the origin
  → License: https://dab.example/terms/<provider>.rsl   (and an aipref Content-Usage line)
Bot that skipped robots.txt hits the edge rule
  → 429 or 403 with  Link: <…rsl…>; rel="license"   Link: <…/directory…>; rel="alternate"
Bot reads the RSL: which usages are allowed (ai-train, ai-input, …), what give-back is asked,
  and where to check in.
```

### Flow 2: check in (immediate)

```text
POST /register  {operator, contact, user_agents, purpose, key: JWKS URL}
DAB fetches the key from the operator's domain (domain proof), stores the bot as checked in,
  records acceptance of the current terms version (including the takedown line),
  and returns a client ID and secret (OLP client authentication uses them).
There is no level and no rate class in the answer. The bot is checked in, nothing more.
```

### Flow 3: crawl without a token, or with one

```text
Declared AI bot without a token:  GET /files/123 at the origin
  → the channel holds the file: 302 to the channel copy
  → the channel does not hold it: the origin's edge rule applies (allow, throttle, block)
Browser or disguised bot: not redirected; the edge rule and the usual defences apply.
Bot with a token: the token lane. One zone per bot ID, no redirect.
```

### Flow 4: get a token and a channel

```text
POST /token  (OLP: HTTP Basic with client ID and secret, as RSL 1.0 requires,
              plus a DPoP proof (RFC 9449) signed with one of the registered keys)
  license: the <license> element the bot accepts; resource: the collection's url
DAB checks: accepted terms version, usage permitted for these collections
  → token: issuer, bot ID, terms version hash, expiry (hours), key binding;
           audience: the whole network, so one token works at every edge and channel;
           collections: provider-qualified, so a token opens only its own provider's collections
  → directory entry per collection: SURF bulk channel, or origin only
```

### Flow 5: fetch and report

```text
Mirrorable file: the bot gets it from the channel, redirected from the origin or directly,
  without a token and within the channel's nginx limit.
Change feed: the bot presents its DPoP-bound token; the channel serves the feed for the
  collections the token covers. The channel reports usage to the ledger.
Other items: the bot fetches them at the origin, in the token lane if it holds a token.
```

### Flow 6: give back

```text
The provider's terms for collection X say what give-back is asked (configurable).
The bot fulfils it: payment, compute, or attribution evidence (e.g. a public data-sources page).
The ledger records it. Nothing changes for the bot's rate or feeds.
At set intervals: usage × give-back → statement per provider (and for SURF's channel costs).
```

### Flow 7: terms change or takedown

```text
The provider changes terms, or removes an item.
DAB publishes the new RSL version. The terms carry one takedown line (wording is for the
  working group, W7): checked-in bots are asked to honour takedowns.
The origin's deletion reaches SURF's channel through the existing takedown feed.
  The channel answers 410 for the item from then on.
Bots read the same feed. There is no gating and no confirmation step.
Tokens are renewed only after the bot accepts the new terms. Live tokens stay valid until they
  expire; revocation still lands at the next poll of the revocation list.
```

### Flow 8: an agent acting for a person (out of scope)

Access for assistants that act for one person (MCP clients, OAuth 2.1, Client ID Metadata Documents) is out of scope for the PoC. The report covers it in one paragraph. Platforms that sign their agent requests can be recognised by their signature ([15](15-bot-groups-and-crawl-scale.md)).

## Decision logic by content type

| Content | SURF bulk channel? | Origin with token? | Default terms (provider can change) |
|---------|--------------------|--------------------|-------------------------------------|
| Gold open access articles (CC BY) | Yes | Yes | All usages; attribution declared |
| Green open access / Taverne copies (free to read) | No. Maybe later as hosting on the repository's behalf, after a legal check (stage 3, on hold) | Yes | Per provider; redistribution not assumed |
| Datasets, CC0 / CC BY | Yes | Yes | All usages; attribution declared for CC BY |
| Datasets, CC BY-NC or custom | Only if the terms allow | Yes | Commercial use per provider terms |
| Public-domain digitised heritage | Yes, if the holding institution agrees | Yes | Per institution; some restrict commercial AI training by policy |
| Metadata, landing pages, item records | Not at the channel for now (on hold) | Yes | As for the item |
| Search result pages, facets | No | Disallowed for bots; item list or sitemap instead | — |
| Personal data in "open" datasets | No | Per provider | GDPR flag; provider decides ([personal data](../research/context/personal-data.md)) |
| Licensed content (e-journals, e-books, public library lending) | No | No | Out of scope; governed by contract |

## Where DAB fits in the stack

| Layer | DAB gateway's role |
|-------|---------------------|
| L0 Law | Records the claimed legal basis (Art. 3 research organisation or Art. 4). Never charges for the Art. 3 right itself. |
| L1 Norms | Uses CC Signals and sector agreements as give-back options |
| L2 Operator governance | Asks for the operator's crawler policy and contact at check-in |
| L3 Identity | **Owns** bot check-in, based on keys; publishes the keys of checked-in bots to edges; connects to ROR |
| L4a Terms | **Publishes** providers' terms as RSL, robots.txt and aipref; reads existing ODRL, TDMRep and licence fields |
| L4b Agreement | **Owns** acceptance and tokens (OLP-compatible) |
| L5 Channels | **Directs** bots to the bulk channel; a national operator such as SURF could run it; the spec lets others run channels later |
| L6 Enforcement | **Supplies** the edge kit; the origin runs its own edge, sets its own rates and picks its edge rule |
| L7 Origin | None, except that load drops |
| L8 Monitoring | **Collects** usage from the bulk channel and, where origins share it, from edges; reports per provider, bot and purpose (COUNTER agent style) |
| L9 Post-access | **Owns** the ledger of acceptances and give-back; declared terms are recalled at renewal |

## Inside DAB or separate?

The advice is to build the DAB gateway as a sibling service. Lift the repository connectors and policy discovery into a shared package both can use. A national operator such as SURF could run the gateway and the first bulk channel. Publish the token, receipt, directory and channel formats as an open spec from the start, so later operators need no redesign.

## Standards: use, watch, avoid

| Use now | Watch | Avoid for now |
|---------|-------|---------------|
| RSL 1.0 and OLP; robots.txt `License:` line; OLP client authentication (HTTP Basic) with DPoP key binding (RFC 9449); JWKS; JWT access tokens; ResourceSync and OAI-PMH for harvesting; checksums from repository metadata; FAIR Signposting; `rel="canonical"` `Link` headers | Web Bot Auth (RFC 9421 signatures; still a draft, but Cloudflare and AWS WAF check it): recommended in the report and not built; per-item `Link rel=license`: mention in the report, on hold with P9–P11; aipref (draft); CC Signals (pilot); COUNTER 5.1.1 agent reporting; the Commission's opt-out protocol list; MCP authorization (OAuth 2.1) for agents, out of scope | ODRL as the bot-facing format (keep it for import/export); dataspace connectors; payment rails inside DAB; exclusive-access schemes; an open mirror network |

## Risks

| Risk | Effect | Mitigation |
|------|--------|------------|
| Blocking becomes a toll | Small actors locked out | P1: checking in is free and immediate; give-back is recorded and buys no rights |
| Throwaway identities | A blocked bot checks in again under a new domain | Rates are set per bot ID at each edge; revocation takes effect at edges at the next poll; volume belongs at the channel |
| The takedown line is only a promise | Copies stay after a takedown | Honest label (P8); the takedown feed and the 410 make removal visible; revoke bots that ignore it |
| Blocking only affects honest bots | Load from disguised bots stays | Expected; origins keep their usual defences; the traffic-split measurement shows what share of load is declared bots |
| Bots do not check in | Little effect on load | Redirect declared bots to the channel anyway; open single files there; pointers to DAB in every 429/403 |
| SURF carries what it may not | Licence breach | The channel only takes items flagged mirrorable; hosting on behalf only after a legal check |
| SURF becomes a single point of failure and power | Outage or lock-in | Directory falls back to "origin"; open spec so others could run channels (on hold) |
| SURF's channel costs grow with demand | Unfunded service | Give-back to cover costs; requester-pays for the largest downloads |
| Give-back seen as a toll on open content | Loss of trust in the sector | Check-in is free; give-back is recorded and not required for access; terms are public |
| Commercial actors get the most value | Power concentration | Contribution scaled by volume; research organisations need not give back |

## Sources

Builds on:

- [Usage signals](../research/solutions/technical/usage-signals/) and [licence information](../research/solutions/technical/licence-information/): RSL, aipref, CC Signals, licence fields
- [Bot verification](../research/solutions/technical/bot-verification/): keys, Web Bot Auth
- [15](15-bot-groups-and-crawl-scale.md): bot groups, crawling at scale
- [Access passes](../research/solutions/technical/access-passes/) and [bulk downloads](../research/solutions/technical/bulk-downloads/): OLP, bulk channels
- [Give-back schemes](../research/solutions/agreements/give-back-schemes/): GPT-NL
- [Blocking and throttling](../research/solutions/technical/blocking-and-throttling/): load, edge defences
- [After the download](../research/solutions/technical/after-the-download/): gated vs. declared
- [Context (law)](../research/context/): Art. 3, 4 and 7
- [12](12-content-scope-and-channel-network.md): bulk protocols, mirror networks
- the [direction tracker](direction.md)

References are in the [research folder](../research/README.md); each file lists its own. Directions that could act on the gaps in the research, this design among them, and what none may claim, are in [directions](../report/directions.md).
