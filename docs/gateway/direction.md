# Direction tracker

Date updated: 2026-12-08

This page tracks how the direction of the gateway and its PoC changed, what was built and what was not. It replaces the earlier direction log and code plan.

## The direction in one sentence

DAB governs the service bots get. The licence and the provider's terms set the rights to use the content. DAB publishes those terms in RSL and does not decide whether a bot may read ([09](09-target-architecture.md#design-principles), P2 and P6). It moves load to a copy and makes the cooperative lane cheap.

Three parts:

1. **One terms file** translated into RSL, robots.txt and aipref. Built.
2. **The bulk channel and a redirect** at the repository's edge for items that may be copied.
3. **Check-in with a key, a local edge check and the ledger.** A bot is checked in or not. Give-back is recorded in the ledger. It earns nothing technical.

Decisions: 26 became 17 (W1–W4, W6, a reduced W7, G1–G7, L1–L4). The next step is the Peil pilot that the [report](../report/report.md#5-how-to-test-them) proposes. Its first step covers three repositories: DANS Data Stations, DataverseNL and 4TU.ResearchData. Peil (`just peil`, see [Peil code](../peil/code.md)) reads a host's access logs offline and divides requests by bot class and by file versus page. The measurement also needs search and API apart from other pages, because the redirect covers only files and crawlers may mostly want pages ([09](09-target-architecture.md#how-a-bot-meets-dab-robotstxt-and-the-edge)).

## Items

Status values: **Built** (docs and code), **Report** (recommended in the report, not built), **Advice** (advice in the edge kit or terms, no scene), **On hold**, **Dropped**, **Out of scope**.

A items are the baseline. B items are the revision of 2026-10-06. P items are the code items from [doc 15](15-bot-groups-and-crawl-scale.md#poc).

| # | Item | Status | Reason and commits |
|---|------|--------|--------------------|
| A1 | Scope: govern the service for freely available content, not access | Built | Baseline. DAB `653dd2d0`…`68c877b2`; here `c3baf9d`, `58b21ad`…`0a242ae` |
| A2 | RSL is the format bots read; ODRL stays in DAB | Built | Baseline. `c3baf9d`, `23f79dd`, `f7b97d8`; `25d53d5`, `ef36641`, `c321b9f`, `deed769` |
| A3 | Service terms live in the directory and feeds, not in RSL | Built | Baseline. `7428f22`; `4f18f80`, `2d5d2b4`, `7b23abd`, `3d7b3d9` |
| B1 | Four groups of bots; the full gateway is for one of them | Report | Framing for the report ([15](15-bot-groups-and-crawl-scale.md)) |
| B2 | Signed requests at crawl time; network-wide tokens valid for hours | Built (tokens), Report (signatures) | Tokens are P6. Web Bot Auth is P1: recommended, not built |
| B3 | An anonymous snapshot for open content | Dropped | Nothing left to check in for; takedowns can't reach the copies |
| B4 | The channel gates by speed and obligations | Dropped | No speed gating. Single files are open, counted but not gated, rate limited by nginx (`687f8d6`) |
| B5 | Takedowns reach bots | Report | One line in the terms, for the working group to word (W7), plus the existing takedown feed. No gating, no confirmations |
| B6 | Three levels instead of four tiers | Built | Reduced to checked in or not (`0f856c7`). Partner dropped |
| B7 | Rate classes apart from levels | Built | Reduced: one token-lane zone per bot; rates stay in the edge config (`0f856c7`) |
| B8 | The repository's edge redirects bots to the channel copy | Built | P8, `e2463ff` |
| B9 | A collection is a terms class; each item joins by its own licence | Built (reduced) | A licence per item, not per-item collections. See P9. This branch |
| B10 | The channel holds records for every item | On hold | See P10, P11 |
| B11 | A lane for user-driven agents | Out of scope | See P5 |
| B12 | Bots without token or signature are limited per network | Advice | See P3 |
| P1 | Web Bot Auth lane | Report | Recommended in the report, not built |
| P2 | Fleet scene (N workers × M repositories) | Dropped | The state problem is argued in doc 15; no scene |
| P3 | Limits per network | Advice | In the edge kit (`edge/README.md`); no scene F6 |
| P4 | Takedowns reach bots | Report | See B5 |
| P5 | Agent lane (MCP, OAuth 2.1) | Out of scope | One paragraph in the report |
| P6 | Network-wide token valid for hours | Built | `775e420` |
| P7a | Levels replace tiers | Built | Reduced to checked in or not: one token-lane zone per bot, 25 r/s with bursts of 50 (`0f856c7`) |
| P7b | Rate classes | Built | Reduced; removes W8, W9, W10, G9 and the N-days clock (`0f856c7`) |
| P8 | Redirect to the channel | Built | No speed tiers. `687f8d6`, `e2463ff`, `a254b95` |
| P9 | Collections per item | Built (reduced) | Only the cheap part: each item names its own licence in `Link rel="license"`, and the channel and edge handle only items whose licence allows copying. This branch |
| P10 | Item records on the channel | On hold | Wait for the traffic-split measurement |
| P11 | HTML landing pages | On hold | Wait for the traffic-split measurement |

On hold as well: channel stages 3 and 4, and the change feed per level (W5, W11). Today the change feed is open to any token that covers the collection.

## Build notes

### P6 · Network-wide tokens

- One audience for the network, `urn:dabgw:network:surf` ([tokens.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/spec/tokens.py), `NETWORK_AUDIENCE`).
- The `collections` claim names collections as `provider/collection`. Every edge accepts the token, but it still opens only its own provider's files.
- Lifetime is the setting `DABGW_TOKEN_LIFETIME_SECONDS`, default 4 hours ([config.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/gateway/config.py), [licensing.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/gateway/application/licensing.py)).
- Revocation polling is unchanged, so a longer token does not slow revocation down.

### P8 · Redirect to the channel

- The harvest writes a per-provider nginx map from mirrorable file paths to channel URLs, as `<provider>/<channel>.map` ([harvest.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/bulk/harvest.py), [domain.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/bulk/domain.py)). Each edge includes only its own provider's folder, so another provider's map cannot redirect its files (`a254b95`).
- The edge answers declared AI bots without a token with a 302 to the channel copy, under every edge rule ([edge.conf](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/nginx/conf.d/edge.conf)). The token lane, browsers and disguised bots are not redirected.
- The channel serves single files without a token. It counts them per declared AI bot (see below) but does not gate them. An nginx proxy limits it to 5 r/s with a burst of 20 ([channel.conf](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/channel/channel.conf)). Responses carry `Link: <origin URL>; rel="canonical"`, and removed items return 410.
- Demo scene S6 runs a bot that does not check in and crawls as AI crawlers do today ([not_checked_in.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/bots/not_checked_in.py)). Under allow, the origin served 1 of 40 files (the one the channel does not hold). The channel served 21, then its limit answered 429. Under block the edge refuses the folder page too, so a bot that follows links finds nothing to redirect. The channel's limit is an open question in [doc 10](10-poc-path.md#open-gaps).

### Downloads without a token

- The channel counts each file it serves without a token, per provider, collection and the AI bot the User-Agent declares ([agents.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/spec/agents.py), [usage.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/bulk/application/usage.py)). Browsers and undeclared bots fall in one group with no name.
- A receipt without a token has no `client_id` and no `token_jti`, and carries `declared_agent` ([receipts.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/spec/receipts.py)). Receipts with a token are unchanged.
- The gateway records these receipts in the ledger as `usage.unverified`, with no bot ID ([reporting.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/gateway/application/reporting.py)). `GET /reports` lists them under `without_token`, and statements under `without_token` lines ([statements.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/spec/statements.py)).
- A User-Agent is a claim (F2, F3), so these counts are labelled unverified and never join a checked-in bot's line. They show how much redirected traffic the channel carries, not who it was.

## Dropped ideas

| Idea | Where it came up | Why dropped |
|------|------------------|-------------|
| Anonymous snapshot of open content | `6482963` | Nothing left to check in for; takedowns can't reach the copies (B3) |
| "Signed" level for bots that only sign | discussion, 2026-10-06 | Throwaway domains make it free to fake (B6) |
| Separate "Verified operator" level | doc 09 (`c3baf9d`) | Merged into Partner (B6) |
| Monthly versus full snapshots by tier | doc 09 (`c3baf9d`) | Gate by speed and obligations instead (B4) |
| A slower change feed for verified operators | discussion, 2026-10-06 | Went with the Verified level (B6) |
| Behaviour-scored track record, edge telemetry | discussion, 2026-10-06 | Shared state across edges; not realistic for a pilot (B7) |
| Nonce or `jti` store shared between edges | discussion, 2026-10-06 | Shared state; short expiry and `@path` coverage are enough (B2) |
| Levels and a Partner level | discussion, 2026-10-08 | Give-back is recorded in the ledger and earns nothing technical (B6) |
| Rate classes, Established, exemption list | discussion, 2026-10-08 | Rates stay in the edge config; no N-days clock (B7) |
| Speed-gated channel | discussion, 2026-10-08 | Redirect plus open single files is enough (B4) |
| Takedown duty confirmations and gating | discussion, 2026-10-08 | One line in the terms plus the existing feed (B5) |
| Fleet scene (P2) and per-network scene F6 | discussion, 2026-10-08 | Doc 15 argues the state problem without a scene; per-network limits are advice in the edge kit (B12) |
