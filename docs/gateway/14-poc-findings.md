# 14 · What the PoC showed

Date updated: 2026-10-08
Stack layers: L3, L4a, L4b, L5, L6 (toy), L8, L9

This is the PoC's section for the technical report. The plan is [10](10-poc-path.md); how the code works is in [architecture.md](architecture.md) and [flows.md](flows.md). Numbers come from `just demo` and are listed with their conditions in [doc 10, "Measured"](10-poc-path.md#measured). Where this doc and doc 10 differ, the run of 2026-10-08 (`var/demo/results.json`) is the newer one.

## Short version

- **The whole loop works on a laptop.** A bot finds the terms from robots.txt, checks in, gets a token bound to its key, downloads from a bulk channel and leaves a usage record. It needs 5 requests and well under a second. All six scenarios (S1–S6) and all five failure demos (F1–F5) run from one command in about a minute.
- **Load moves off the origin.** The same 40-file crawl cost the origin 40 files (671 kB) without the bulk channel, and none (2 small requests) with it. Keeping the channel's copy current costs one request per refresh, for all bots together.
- **The redirect moves load for bots that never check in.** In S6 a declared bot without a token asked the origin for 20 files. The origin answered 20 times with a redirect and served none; the channel served all 20.
- **The edge rule is the origin's choice, and blocking only stops honest bots.** Under block, a declared AI bot gets nothing and a pointer to DAB. The same bot posing as a browser gets 6 of 20 files before the per-address rate limit stops it. The rate limit is the real defence; "block" in practice means "check in first".
- **Key binding matters.** A copied token is refused at the edge and at the bulk channel without the bot's key. A plain bearer token would have worked. RSL does not have key binding; the PoC adds it as a labelled extension.
- **Checking a token at the edge is cheap.** The offline check takes about 0.25 ms. Revocation takes effect at edges and the channel within the poll interval (up to about 10 s with a 10 s poll), and a takedown within one 5 s poll.
- **RSL carried the licence terms; the service terms needed a second place.** Usages, commercial vs. non-commercial, attribution, reporting and the pointer to the bulk copy fit RSL 1.0. Give-back offers, "may be mirrored", takedowns and revocation did not. The PoC puts them in the gateway's directory and feeds.
- **Adoption cost for an origin is small but not zero.** About 145 lines of nginx config and a verifier of about 135 lines of Python, plus about 280 lines of shared token checks. SURF's channel proxy adds about 30 lines on SURF's side. No CDN was tested.

## What was built

| Part | What it does | Stands in for |
|------|--------------|---------------|
| Origin | nginx serving a toy repository: two fixture collections and four real DataverseNL datasets (CC0 and CC BY), one port per edge rule (allow, throttle, block) | A repository and its edge |
| Verifier | Checks a token and its key proof for every request and picks the route: token (one rate per checked-in bot) or default (the edge rule, per address) | The edge kit a repository would install |
| Gateway | Terms registry with RSL output, check-in, OLP licence server, directory, give-back, ledger, statements, revocation list, takedown feed | The DAB gateway ([09](09-target-architecture.md)) |
| Bulk channel | Harvests mirrorable collections, checks checksums, serves manifests and single files without a token and the change feed under a token, reports usage, applies takedowns. An nginx proxy limits requests without a token. The harvest also writes the redirect map for the origin's edge. | SURF's bulk channel ([12](12-content-scope-and-channel-network.md)) |
| Bots | A crawler that follows the full loop, a scraper without a token, and the failure demos | Bot operators |
| Trace, step runner, viewer | Record every request a bot makes; repeat one step; in a browser, click through the flow | Explaining the flow to people |
| Demo runner | Runs every scene and records the numbers | The demo for the working group |

The PoC is about 5,200 lines of Python and 6,300 lines of tests (blank lines, comments and docstrings not counted), in its own repository (`dab-gateway-poc`). It reuses one DAB part, the Dataverse connector, to import the real datasets. Nothing was merged into DAB.

It was built over two days (2 and 3 October 2026), test first, one idea per branch.

## What it showed, question by question

These are the questions doc 10 set for the PoC.

| Question | What happened | Scene |
|----------|---------------|-------|
| Can a bot find the terms without help? | Yes. robots.txt has a `License:` line to the RSL document. Every answer from the edge has a `Link` header to the RSL document, and every 401, 403 and 429 also links to the directory. A bot that ignores robots.txt still learns where the terms are from its first refusal. | S1, S3 |
| Is check-in cheap for a bot operator? | Yes for the bot: 5 requests (robots.txt, RSL, metadata, check-in, token), about 0.02 s, a token at once. The operator's one-off cost is publishing a key set on its own domain. | S1 |
| Does load move off the origin? | Yes. 40 files: 42 requests and 671 kB at the origin without the channel; 2 requests (robots.txt and the metadata index) and no files with it. Bots that never check in are sent to the channel by the redirect (S6: 20 redirects, 0 files at the origin). | S1 |
| What do the three edge rules do? | For the same scraper without a token: in the 2026-10-08 run (10 requests) allow served 10 of 10 files, throttle 6, block none. A bot with a token gets the token route under every rule. | S3, S4, S6 |
| Can give-back be set per collection? | Yes. One collection asks a contribution, one asks for derived data back, the rest ask nothing. The commitment is recorded and shows in the statement. It earns nothing technical: any checked-in bot whose token covers the collection can read the change feed. | S2 |
| What does blocking miss? | A bot with a browser's user agent. It passes the block rule and gets 6 of 20 files before the per-IP rate limit stops it. A famous bot name without a token gets what a browser gets, never more. | F2, F3 |
| What does the record look like? | A hash-chained ledger: check-ins, terms accepted, tokens, usage, give-back, terms changes, revocations, takedowns. A statement per provider is built from the ledger alone, and anyone with the ledger can recompute it. | S1, S2 |

## What the failure demos teach

| Demo | Result | Lesson |
|------|--------|--------|
| F1 Replay | A copied token without the bot's key gets 401, at the edge and at the channel | Bind tokens to keys. Bearer tokens leak. |
| F2 Disguised bot | 6 of 20 files under block, then 429 | Blocking by user agent catches only honest bots. Rate limits and other defences ([blocking and throttling](../research/solutions/technical/blocking-and-throttling/README.md)) stay needed. |
| F3 Spoofed name | "GPTBot" without a token: treated as a browser under allow, 403 under block | A user agent is only a claim about identity. Never give a name more than a browser. |
| F4 Revocation | The live token was refused 1.6–9.9 s after the revocation (poll every 10 s) | The poll interval sets the maximum delay. The token's lifetime has no effect on it. Tokens now live 4 hours, and a polled list still refuses them within one poll. |
| F5 Takedown | The bulk channel removed the file and confirmed after 0.1–4.9 s across runs (poll every 5 s); the ledger has the confirmation | With one bulk operator, a takedown is one feed and one confirmation. Copies bots already downloaded are not reached; the plan is one line in the terms plus this feed, with no gating and no confirmations ([direction tracker](direction.md), B5). |

## Terms in RSL: what fit and what did not

Doc 10 asked which terms could not be said in RSL. This is input for the RSL vs. ODRL question in the section "RSL against ODRL" of [RSL terms](../research/solutions/technical/usage-signals/rsl-terms.md).

**What fit RSL 1.0:**

- Usages permitted and prohibited per collection, including AI training, AI input and indexing.
- A licence for commercial users and another for non-commercial users (the S5 terms change). The bot declares which applies; nothing checks it.
- Attribution, as a payment type with the CC licence as its standard.
- Where to send usage reports (`<reporting>`).
- The bulk copy, as an `<alternate>` that inherits the licence.
- Terms changes: the gateway serves the new terms at once, and a short `max-age` (1 day, against RSL's default of 30) tells bots to read them again soon.

**What did not fit, and where the PoC put it:**

| Term | Why not RSL | Where in the PoC |
|------|-------------|------------------|
| Give-back offers | `<payment>` states a payment type and has no place for what the bot gets in return | Terms file and directory |
| Rates for checked-in bots | RSL has no service levels | The edge config (nginx); DAB hands out no rates |
| The content's own licence, and whether it may be mirrored | RSL describes the licence offered to the bot. It does not describe the licence the content carries. An `<alternate>` only implies the copy is allowed. | Terms file and directory |
| Takedowns and what a copy must do with them | No element | Gateway takedown feed |
| Revocation | No element | Gateway revocation list |
| Key binding | OLP uses plain `License` tokens | DPoP proof next to the token, labelled as an extension |
| Registration | OLP leaves it out (section 5.1) | The PoC's own `/register` |

The second list concerns the service and not the licence. That supports the division in [09](09-target-architecture.md): RSL for the terms, the gateway's directory for the service. ODRL could express several of these rows, but no AI crawler is known to read it, so it would not help here.

One gap runs the other way. RSL's `ai-index` has no counterpart in the simpler declarations that many sites already publish (aipref `Content-Usage`, Cloudflare's `Content-Signal`). The PoC writes those declarations from the same terms file, so they cannot drift from the RSL document, but they say less. Publishing a declaration is not the same as a crawler following it. Beyond robots.txt itself, no public evidence was found that a major AI crawler acts on any of these declarations, or on RSL ([usage signals](../research/solutions/technical/usage-signals/README.md), [crawler operator policies](../research/solutions/rules-and-norms/codes-of-conduct/crawler-operator-policies.md); U13 in [11](11-open-questions-risks-and-decisions.md)).

## What the PoC does not show

- **Real bots.** No evidence was found that any major crawler reads RSL or calls an OLP `/token` endpoint yet. The bots are the PoC's own.
- **A real edge.** An edge cannot be put in front of DataverseNL. Real data was copied into the toy origin. No CDN was tested.
- **Real distances.** Everything ran on one laptop. Introspection took about 1 ms here; over a network it costs a round trip per request. The edge therefore checks tokens offline.
- **Scale and uptime.** All stores are in memory, and a restart forgets them. Rates are demo values.
- **Money.** A `fee` give-back is recorded like the others. No payment moves.
- **Who is behind a bot.** Check-in proves that the same key is used each time. It does not prove who the operator is.
- **User-driven agents.** An assistant fetching one paper for one person was not tested.
- **More than one bulk operator.** None of the stretch goals were built: a second channel, Web Bot Auth (a report item), ResourceSync, COUNTER reports.
- **Production security.** Known gaps include the ledger, reports and lists being open to anyone. The check-in fetch of a bot's JWKS is mitigated: it only fetches from an allowlist of hosts, refuses IP addresses, credentials and non-http(s) schemes, and follows no redirects. What remains: the allowlist checks the listed hosts and not the addresses they resolve to (DNS rebinding of a listed host), and the PoC allows HTTP ([10](10-poc-path.md), "SSRF guard on check-in").
- **Fixed: reports with a token skipped the directory check.** The gateway checked that a channel is listed for the provider and collection only on receipts without a token. A channel could report usage with a real token for a collection it does not serve. Every receipt now gets that check first; a report with such a receipt is refused whole (400 `invalid_request`) and nothing is stored.

## What the PoC answers

| Question | What the PoC adds |
|----|-------------------|
| Can bots learn the terms first? | Yes, through robots.txt, RSL and the `Link` headers on refusals. Whether real bots read them is still open. |
| How are rates limited? | The edge enforces rates from its own nginx config; the gateway only issues tokens. Token route: 25 r/s with bursts of 50 per bot. Default route: per address, 20 r/s under allow, 2 r/s under throttle and block. Channel: 5 r/s with bursts of 20 per address without a token. In nginx this needs two internal routes, because the rate limit runs before the token check ([10](10-poc-path.md), "Edge config"). |
| What is enforced, and what only recorded? | Gated: checked in or not, terms version, rate, expiry, key. Declared and recorded only: commercial or not, give-back fulfilment, what happens after download. |
| Can access be refused? | Yes for declared bots (403 with a pointer to DAB). A bot that lies about being a bot is only rate-limited. Under any rule, declared bots without a token are redirected to the channel copy of files the channel has. |
| Does a broker reduce load? | Yes, when it routes bots to a bulk channel: 40 files moved off the origin in S1, and the redirect does it for bots that never check in (S6). A gate without the channel only refuses. |
| How does give-back work? | Give-back can be offered per collection, committed, recorded and reported in a statement. The gateway trusts the commitment; the provider checks fulfilment. It earns no technical advantage. |
| Can providers see who used what? | The provider statement shows tokens, usage and give-back per bot, and can be checked against the ledger. Usage at the origin is in the edge's access log and not in the statement. |
| What must be added for bots? | All of it was built once: check-in, OLP tokens with key binding, RSL output, directory, ledger, give-back, revocation, takedowns. DAB's PID and connector code was reused only to import data. |
| What is the smallest useful PoC? | This one. What papers could not show: the load numbers, the disguised bot, the replay refusal, and the delays. |

## Before a pilot

From the known gaps in [10](10-poc-path.md), what a pilot with one real repository would need first:

1. **Keep state.** Ledger, issued tokens, terms versions, revocations and takedowns in Postgres. Publish the ledger's head hash somewhere the gateway does not control.
2. **Close the security gaps.** Resolve and check the address of the check-in fetch as well as the name (the host allowlist is in place), and use HTTPS. Limit the ledger, reports and lists to the parties they concern.
3. **One place for rates. Done.** Rates live in the nginx config only, and DAB hands out none (see [edge/README.md](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/README.md)).
4. **Finer revocation.** Revoke one token as well as a whole bot, and allow an un-revoke, recorded in the ledger.
5. **Takedowns in the terms.** One line in the terms, for the working group to word (W7 in [11](11-open-questions-risks-and-decisions.md)), plus the takedown feed that already exists. No gating and no confirmations. The line cannot undo training, and the legal basis for validly CC BY items is open (L4 in [11](11-open-questions-risks-and-decisions.md)).
6. **One real edge and one real bot operator.** Put the verifier, or a CDN rule that does the same, in front of one repository, and ask one operator to check in. Doc 13 lists who to ask.
7. **Measure which bots cause the load.** Divide a month of the repository's traffic into token holders, declared crawlers without a token, likely disguised bots and people ([15](15-bot-groups-and-crawl-scale.md#what-to-measure-in-a-pilot)). That decides whether the redirect, the edge kit or check-in matters most. It comes before a pilot.

## See it yourself

```bash
just up        # start the stack
just demo      # every scene, about a minute; numbers in var/demo/results.json
just demo --only S1,F1 --pause   # chosen scenes, Enter before each
just viewer    # click through a bot's steps at http://localhost:8095
```
