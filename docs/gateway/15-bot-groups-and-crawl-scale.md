# 15 · Four kinds of bots, and what crawling at scale asks of the gateway

Date updated: 2026-10-08
Stack layers: L3, L5, L6, L7, L8
Input for decisions G2 and G7 in [11](11-open-questions-risks-and-decisions.md)

The gateway asks a bot to check in, accept terms and carry a token. That is a negotiation, and mass crawling is built to avoid negotiation: it is massively parallel, and its workers keep almost no state per site. This doc sets out the two problems that follow, state and reward, and checks the PoC against them. It then divides bots into four groups, because the problems weigh differently for each, and lists what to change, with a decision per item (the [direction tracker](direction.md) gives the status of each).

## Short version

- **Negotiation and mass crawling do not fit well, and the PoC shows it.** On the PoC's token path, a crawler fleet must share a client secret, a private key and a token that lasts hours, and every worker must receive the token. A crawler with no state cannot do that cheaply. Nobody will build it for a few dozen Dutch repositories.
- **Bots are not one group.** Four groups behave differently and need different answers:
  - polite mass crawlers;
  - aggressive or disguised scrapers;
  - cooperative harvesters;
  - user-driven agents.
- **For mass crawlers, do not negotiate per URL. Move the crawl.** The repository's edge redirects declared bots without a token to the bulk channel's copy of files that may be copied, so the load falls on the channel even for bots that never check in. The channel does not gate by speed: single files are open, counted but not gated, with an nginx limit per address. Bots that check in get the change feed and the takedown feed.
- **Where identity is needed at crawl time, signed requests would fit better than tokens.** Web Bot Auth (RFC 9421) lets every worker sign its own requests with a key published on the operator's domain. The crawler therefore keeps no state per site. The report recommends it, and it is not built. A signature says who the operator is. It does not say whether the operator behaves.
- **Cooperative harvesters are where the PoC fits best.** They will check in once and keep a little state.
- **User-driven agents are the best fit for interaction.** Their traffic is small, comes in sessions and is already authenticated. An MCP server or a plain API with OAuth fits them. This is out of scope for the PoC and gets one paragraph in the report.
- **Aggressive scrapers ignore all of it.** Only defences at the edge affect them. The PoC's limit for bots without a token counts per IP address. A scraper spread over many addresses evades that limit. The edge kit advises limits per network ([edge/README.md](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/README.md)); the advice is not built. Once polite traffic is redirected or carries tokens, the remaining traffic can be throttled harder without hurting anyone legitimate.
- **Which group causes the load is not known.** A pilot should measure how the load divides between the groups on one real repository before the design is tuned to any one group.

## Why crawling at scale resists negotiation

### State

Today a crawler keeps almost no state per site. A worker fetches robots.txt for a host, and RFC 9309 says not to use a cached copy for more than 24 hours (section 2.4[^rfc9309]). It then sends plain GET requests. Different pages of one host can be fetched by different machines at different times, and those machines never talk to each other. Keeping no state is what makes crawling at this scale cheap.

Any negotiation breaks that. If one worker gets something from a site, such as a token or an accepted terms version, that result has to be stored and passed to every other worker that visits the site.

#### What the PoC asks of a crawler fleet

| State | Today | PoC token path | Shared across workers? |
|-------|-------|----------------|------------------------|
| robots.txt per host | Yes, up to 24 h | Yes, unchanged | No, each worker can fetch its own |
| Client ID and secret (from check-in) | No | Once per operator | Yes, every worker that asks for tokens |
| Private key | No | On every worker that fetches files | Yes, or one key per worker, each listed in the operator's JWKS |
| Token | No | One for the whole network (audience `urn:dabgw:network:surf`, [tokens.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/spec/tokens.py)). It opens only the collections of its own provider and lasts 4 hours by default ([licensing.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/gateway/application/licensing.py)). | Yes, or each worker fetches its own |
| Proof per request | No | A fresh DPoP proof signed for each request, valid 60 seconds | No, local CPU only |

The edge also keeps state:

- **Replay cache:** a list of recently seen proof IDs. It lives in memory, one per verifier, so several verifier instances would need a shared store ([dpop.py:34](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/crypto/dpop.py#L34)).
- **Rate counters:** nginx counts each bot's requests in shared memory, separately on each nginx server.
- **Revocation list:** polled from the gateway every 10 seconds. Longer tokens do not slow revocation down.

The following is an illustration. It is arithmetic and not a measurement. Say a crawler runs 1,000 workers and visits 50 repositories that use the gateway.

- **Each worker gets its own token:** 1,000 tokens every 4 hours, about 0.07 token requests per second at the gateway. The network-wide token means 50 repositories add nothing.
- **The fleet shares one token:** one token every 4 hours, handed to 1,000 workers. The token is bound to one key (`cnf.jkt`), so the workers also share that key, or each worker has its own key and its own token.

Each step is cheap; signing a proof takes microseconds. The cost is coordination across the fleet.

### Reward

Even a crawler that could keep the state needs a reason to. Dutch academic repositories are a tiny share of a web-scale crawl. An operator will only handle them specially if one of two things is true:

- the mechanism is one it already supports for many sites, such as Web Bot Auth at Cloudflare and AWS WAF ([Web Bot Auth](../research/solutions/technical/bot-verification/web-bot-auth.md)), or RSL if it spreads;
- the reward is large, such as getting a whole collection in one download instead of crawling it.

## The four groups

The [report](../report/report.md#types-of-bots) sorts bots in a different way, and the other docs use its terms. It sorts them by type (crawlers, harvesters, scrapers, agents) and, as a separate question, by behaviour (polite, naive, disguised). The groups below combine type and behaviour: group B, for example, covers every scraper that is aggressive or disguised. The letters A to D of the groups are not the letters of the directions in the report.

### A. Polite mass crawlers

- **Who:** training and indexing crawlers that name themselves and say they follow robots.txt: `GPTBot`, `ClaudeBot`, `CCBot`, `Applebot`, `Amazonbot`.
- **Shape:** billions of URLs, many workers, no state per site. They follow robots.txt, though not always consistently (arXiv:2505.21733[^arxiv-robots]).
- **Will keep:** robots.txt per host, plus at most one fleet-wide credential such as a signing key. Nothing per site.
- **Wants:** complete, fresh content at the lowest cost per document.
- **Hurts the repository by:** hitting the uncached long tail. At Wikimedia, bots were about 35% of pageviews but 65% of the most expensive traffic ([site design](../research/solutions/technical/blocking-and-throttling/site-design.md)).
- **What applies to them:**
  - robots.txt and the declarations written from the terms file;
  - a capped load at the repository: the edge rule for bots without a token (allow, throttle or block), counted per address;
  - the redirect of files that may be copied to the channel copy;
  - open single files at the channel, and the change feed if they check in (OpenAlex, arXiv and Common Crawl show such routes get used);
  - Web Bot Auth, if they already sign requests for CDNs (report only; not built).
  Per-site tokens do not apply to them.
- **What the gateway does not give them or the repository:** a record of what they took. There is one only if edges log the signing key's ID, and only for bots that sign.
- **In the PoC:** declarations yes, redirect to the channel yes (S6), open files at the channel yes, signatures no.

### B. Aggressive or disguised scrapers

- **Who:** anyone who rotates user agents, uses residential proxies or hosted browsers, or ignores robots.txt. The best-known example is Cloudflare's 2025 report on Perplexity. Perplexity answered that much of that traffic came from Browserbase, a hosted browser service ([user-driven agents](../research/solutions/technical/bot-verification/user-driven-agents.md)).
- **Shape:** many IP addresses, browser-like requests. They get lost in faceted search and use every connection they can get ([site design](../research/solutions/technical/blocking-and-throttling/site-design.md)).
- **Will keep:** nothing that identifies them. They will not cooperate.
- **Wants:** the content, whatever the terms.
- **Hurts the repository by:** most of the reported outages, probably. More than 90% of repositories in COAR's 2025 survey see aggressive bots, often weekly ([repository community](../research/solutions/rules-and-norms/sector-positions/repository-community.md)). Their share of the load at a Dutch repository is not known.
- **What applies to them:** only defences at the edge:
  - rate limits per network as well as per IP address;
  - challenges;
  - a CDN's bot scoring.
  None of the gateway's cooperative parts apply to them.
- **In the PoC:** demo F2 showed a disguised bot gets 6 of 20 files before the limit stops it. That was from one IP address. The default route counts requests per address ([edge.conf](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/nginx/conf.d/edge.conf)), so a scraper using 100 addresses gets 100 allowances.

### C. Cooperative harvesters

- **Who:** GPT-NL (it works only from data supplied with permission); research groups mining under DSM Art. 3; aggregators such as CORE, BASE and OpenAlex; archives. Common Crawl belongs here as an organisation, even though its crawler, CCBot, behaves like group A.
- **Shape:** moderate volume, few operators, long-running harvests.
- **Will keep:** a check-in, a key, tokens. They want a record that shows they behaved.
- **Wants:** completeness, freshness, provenance and proof of compliance.
- **Hurts the repository by:** little, if they get a bulk route. They crawl the origin when there is no other way.
- **What applies to them:** all of the gateway: check-in, tokens, the bulk channel, the takedown and change feeds, give-back and statements.
- **In the PoC:** yes. This is the group the PoC was built around.

### D. User-driven agents

- **Who:** assistants that fetch a page because a person just asked (`ChatGPT-User`, `Claude-User`, `Perplexity-User`), browsers run by agents, and research assistants.
- **Shape:**
  - few requests per task, and the user is waiting, so speed matters;
  - each task is a short chain: search, one record, one file;
  - often outside robots.txt. OpenAI says robots.txt "may not apply" to its user fetches, and Meta's fetcher for user requests "may bypass robots.txt" ([user-driven agents](../research/solutions/technical/bot-verification/user-driven-agents.md), [crawler operator policies](../research/solutions/rules-and-norms/codes-of-conduct/crawler-operator-policies.md)).
- **Will keep:** state for one session. That is normal for them.
- **Wants:** to find the right item and cite it: structured metadata, a persistent identifier (PID), the licence, the file.
- **Hurts the repository by:** little per task, but it adds up. It falls on dynamic pages such as search.
- **What applies to them:**
  - an API or MCP server that answers better than scraping the HTML does;
  - OAuth, the basis of MCP authorization (spec of 2026-07-28: OAuth 2.1 with Client ID Metadata Documents, [access passes](../research/solutions/technical/access-passes/README.md));
  - Web Bot Auth for platforms. Cloudflare calls requests signed this way "signed agents" ([Web Bot Auth](../research/solutions/technical/bot-verification/web-bot-auth.md)).
- **In the PoC:** no. It was left out on purpose.

### Side by side

| | A. Polite mass crawlers | B. Aggressive scrapers | C. Cooperative harvesters | D. User-driven agents |
|-|-------------------------|------------------------|---------------------------|-----------------------|
| Volume | Huge | Large, spread out | Moderate | Small per task |
| State they keep per site | None | None | Some | Per session |
| Reads robots.txt | Mostly | No | Yes | Often not |
| Will check in | No | No | Yes | Through their platform |
| Best answer | Bulk route, declarations, signed requests | Edge defences | Full gateway | API or MCP server with OAuth |
| PoC covers | Partly | Only by rate limit per IP | Yes | No |

## What a signature would tell the edge

This part is a recommendation for the report. The PoC does not check signatures.

A valid Web Bot Auth signature says one thing for sure: the request came from whoever controls a key published under the operator's domain. From that the edge can:

- **count per operator,** across all its workers and addresses, instead of per IP address;
- **look the operator up** in the directory snapshot, to see that it is checked in, if the key is the one it checked in with;
- **log the key ID,** which is the only way the gateway can give a record of what a non-cooperating crawler took;
- **revoke the key** and see it refused at the next poll.

It cannot tell:

- **whether the operator behaves.** A new domain and key cost nothing, so a signature alone earns no trust. That is why a signature alone does not make a bot checked in ([09](09-target-architecture.md#checked-in-or-not));
- **who the legal entity is.** That needs an organisation check, and the PoC does not do one;
- **whether a person is behind the request, or what they allowed.** The draft says it "does not authenticate human users" and "does not define authorization or delegation" ([Web Bot Auth](../research/solutions/technical/bot-verification/web-bot-auth.md)).

The edge should require `@authority`, `@method` and `@path` in the signature and a short expiry. The draft asks only for `@authority` (or `@target-uri`) and recommends an expiry of at most 24 hours. Covering the method and path and keeping expiry to minutes limits replays without a nonce cache. Such a cache would be state shared between edges.

## How the big crawlers fit the design

Checked on 2026-10-06 ([crawler operator policies](../research/solutions/rules-and-norms/codes-of-conduct/crawler-operator-policies.md)).

| Bot | Signs? | How the edge knows it | In the PoC's design |
|-----|--------|-----------------------|---------------------|
| GPTBot, OAI-SearchBot (OpenAI) | Not documented | User agent, and the IP lists OpenAI publishes for its bots (not rechecked on 2026-10-06) | Not checked in: edge rule, redirect |
| ChatGPT agent | Yes, as `https://chatgpt.com` (secondary sources only; OpenAI's page refuses automated fetches) | Signature | Agent path (out of scope) |
| Googlebot | No | Reverse DNS and Google's IP ranges | Not checked in. Each repository sets its own rule for search engines. |
| Google-Extended | Not a crawler: a robots.txt token that governs Gemini training | — | Only declarations apply to it |
| Google-Agent | A subset of its requests, as `https://agent.bot.goog` | Signature | Agent path (out of scope) |
| ClaudeBot, CCBot, Applebot, Amazonbot | Not checked | User agent; IP ranges where published | Not checked in: edge rule, redirect |

None of the large AI crawlers would check in today. The bots that might are in group C.

## What to change

Most of the design stays: the terms file, the ledger, give-back, the bulk channel and the rule that the edge enforces. Each item below has a decision. The status values are those of the [direction tracker](direction.md): Build, Built, Report, On hold, Dropped. [09](09-target-architecture.md) gives the full picture.

### PoC

The items P1–P11. The [direction tracker](direction.md) is the live table; this one gives the reasons.

| Item | Change | Decision |
|------|--------|----------|
| P1 | Web Bot Auth as the crawl-time route (groups A and C) | **Report.** Recommended and not built. See "What a signature would tell the edge". |
| P2 | A fleet scene (N workers by M repositories) | **Dropped.** The state problem is argued above, with arithmetic, and needs no scene. |
| P3 | Limits per network instead of per address (group B) | **Advice** in the edge kit ([edge/README.md](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/README.md)): IPv4 /24 and IPv6 /48. Not built; no scene. |
| P4 | Bots receive takedowns | **Report.** One line in the terms for the working group to word (W7), plus the existing takedown feed. No gating, no confirmations. It cannot undo training. It is a declared term and is not gated ([after the download](../research/solutions/technical/after-the-download/README.md)). |
| P5 | An agent path (group D): an MCP server or API with OAuth | **Out of scope.** One paragraph in the report. |
| P6 | One network-wide token valid for hours | **Built.** One audience, `provider/collection` claims, 4 hours by default. Revocation is not slower, because edges poll the list (F4 in [14](14-poc-findings.md)). |
| P7a, P7b | Levels and rate classes | **Built, reduced** to checked in or not. One token-route zone per bot (25 r/s, bursts of 50); the default route counts per address (20 r/s under allow, 2 r/s under throttle and block). Rates stay in the edge config. |
| P8 | Redirect to the channel | **Built.** `just harvest` writes a per-provider map; the edge sends declared bots without a token to the channel copy (scene S6). Single files at the channel are open, limited to 5 r/s per address with bursts of 20. They carry `Link: <origin URL>; rel="canonical"` and return 410 after a takedown. |
| P9 | Collections per item | **On hold.** Mention per-item `Link rel=license` in the report. |
| P10, P11 | Item records on the channel; HTML landing pages | **On hold** until the traffic-split measurement. |

Notes on what the table leaves out:

- **The snapshot for anyone** (B3) and **a channel that gates by speed** (B4) were dropped. Single files are open, counted but not gated. A bulk file alone did not stop scraping at Gutenberg ([data dumps](../research/solutions/technical/bulk-downloads/data-dumps.md)), so the redirect and the edge rule work together.
- **The redirect does not help with search pages and facets.** Disallow them for bots in robots.txt and publish a full item list or sitemap instead.
- **List the channel where crawler operators look:** the RSL `<alternate>` element, `Link` headers on every 429 and 403, and public dataset registries.
- **Where several nginx servers run an edge,** the counters are per server. A repository needs a shared store or its CDN's rate limiting to hold a limit across servers.

### Technology

- **Web Bot Auth (report only; not built):**
  - **Library:** `http-message-signatures` (Python). G7 already lists this library.
  - **Keys:** Ed25519. The `cryptography` package that the PoC already uses supports it.
  - **CDNs:** Cloudflare and AWS WAF check these signatures themselves, so a repository behind either could skip the verifier for this route.
- **Rate limits:** nginx `limit_req` keeps counters per server. For an edge on several servers, use a shared counter store or the CDN's own rate limiting. Use a key per IP prefix for the default route (advice in the edge kit).
- **Agent path (out of scope; for the report):**
  - the MCP Python SDK;
  - OAuth 2.1 at the licence server: the authorization code flow with PKCE when a person is involved, client credentials for platforms;
  - Client ID Metadata Documents as the client ID, as the MCP spec now prefers.
- **Bulk:** object storage with requester-pays or a CDN in front, and signed BagIt manifests (G5 in [11](11-open-questions-risks-and-decisions.md)).
- **Redirect:** an nginx `map` from origin paths to channel URLs, written per provider by the harvest; the channel sets the `rel="canonical"` `Link` header; Google accepts that header for non-HTML files ([site design](../research/solutions/technical/blocking-and-throttling/site-design.md)).

## What to measure in a pilot

Which group causes the load decides which change matters most. On one real repository, divide a month of traffic into:

- signed (Web Bot Auth);
- token holders;
- declared crawlers without a token;
- likely disguised bots;
- people.

COUNTER 5.1.1's `Access_Method: Agent` is a start for the agent share ([COUNTER agent metrics](../research/solutions/technical/measuring-bot-traffic/counter-agent-metrics.md)). If most of the load comes from group B, the edge kit matters more than check-in. If it comes from group A, the bulk route does.

[^rfc9309]: [RFC 9309, Robots Exclusion Protocol](https://www.rfc-editor.org/rfc/rfc9309). Primary. Checked 2026-10-02.
[^arxiv-robots]: [Scrapers selectively respect robots.txt directives (arXiv:2505.21733)](https://arxiv.org/abs/2505.21733). Study. Checked 2026-10-02.
