# Peil design: measuring bots at Dutch research and heritage hosts

Date updated: 2026-11-04
Stack layers: L8
Works out direction A in [directions](../report/directions.md#a-measure-first)

Which direction in [directions](../report/directions.md) pays off depends on facts that are missing: who causes the load at Dutch hosts, and how those bots behave. This doc describes a light instrument that hosts could run to get those facts, and how to choose pilot partners among data repositories, university libraries, journal platforms and heritage institutions. It is a design, not a report of results. Statements about the instrument are proposals; facts about hosts and tools carry a footnote.

## Short version

- **No load figures for Dutch research repositories were found.**[^nl-absent] Without them, every direction in 16 rests on a guess about which bots cause the load.
- **The questions need two kinds of data.** Access logs show shares and claimed identities. Behaviour (whether a bot follows a redirect, honours robots.txt or backs off on a 429) only shows when the host offers a test and watches what happens.
- **No existing tool was found that tests bot behaviour against policy signals at the host and gives results that can be compared across hosts.** Log analysers count; CDN dashboards report only for sites behind that CDN.
- **What can be measured depends on who controls the edge.** Hosts that run their own web server can run a kit. Where a vendor runs it, as for the Pure Portals of eleven universities,[^probes-pure] the data has to come from the vendor.
- **Some hosts already run a test without knowing it.** DataverseNL, Delpher and SURFsharekit deny most bots in robots.txt.[^probes] Every request from a bot that is not allowed there is a violation, visible in the log without any probe.
- **Proposal:** one report format, filled in two ways: by a small kit on self-run hosts, or by a vendor from its own data. First pilot wave at hosts where SURF runs the infrastructure or the setup gives a contrast: DANS Data Stations, DataverseNL and 4TU.ResearchData. A second wave adds a university repository, a journal platform and Delpher. The Pure request through UKB runs alongside.

## What the data must answer

| Question | From existing logs | Needs a probe |
|---|---|---|
| What share of requests and bytes goes to bots, by bot and by path | Yes | |
| Who they are: does the claimed identity hold | In part. A user agent is a claim. Reverse DNS and the IP ranges that operators publish[^openai-bots] separate verified from spoofed claims. Signed requests carry their own proof[^ietf-httpsig] | |
| Do they honour robots.txt and other signals (TDMRep, content signals, per-bot rules) | Only where robots.txt already denies them (see above) | Yes, for each signal |
| Do they follow redirects | | Yes |
| Do they back off on 429 with `Retry-After` | | Yes |
| Do they use a bulk route (sitemap, OAI-PMH, API, dump) when offered | In part | Yes |
| Does one crawler spread over many addresses | | Yes (see per-visitor tokens below) |

What the data cannot answer: purpose. A request does not say whether it is for training, search, an agent acting for a person, or research. This is a limit of any host-side measurement.

## What exists

| Tool | What it gives | What it lacks for this question |
|---|---|---|
| `just traffic` in this repo (removed; Peil replaced it) | Split of combined access logs into AI, search, other bots and browsers, files and pages. Offline, prints network prefixes only | No identity check, no behaviour |
| Bot lists: ai.robots.txt[^ai-robots-txt], COUNTER-Bots[^counter-bots], Known Agents[^known-agents-rename] (formerly Dark Visitors) | Names to match user agents against | Names only; a disguised bot is outside every list |
| Cloudflare AI Crawl Control[^cf-aicc] | Per-crawler reports at the CDN | Only for the holder of the Cloudflare account |
| Anubis[^anubis] | Its logs show who is challenged and who fails | Says nothing about policy signals; it changes the behaviour it would measure |
| General log analysers (GoAccess, AWStats, Matomo log import) and behaviour engines (CrowdSec) | Shares, crawler detection, rules on request patterns | Not checked for this doc. As far as known, none tests policy compliance or verifies identity |
| Platform statistics (DSpace, Dataverse, OJS) | Usage counts, with bots filtered out (not checked per platform for this doc) | Built to remove bots from counts, not to describe them |

COUNTER 5.1.1 allows agent use to be reported (`Access_Method: Agent`), but no use of it was found.[^no-agent-reporting] The COAR guidance[^coar-dwb] lists defences, not a measurement method.

## Who controls the edge

The survey of Dutch research and heritage hosts on 2026-10-03 found these setups.[^probes]

| Edge | Hosts | What can be measured |
|---|---|---|
| **Run by SURF for the operator** | DANS Data Stations and DataverseNL (nginx 1.24 with Anubis, difficulty 2 and 5), SURFsharekit, Yoda for VU, WUR and EUR | Everything below, if the operator agrees and SURF holds the logs. Whether SURF holds them was not confirmed |
| **Run by the institution** | 4TU.ResearchData (plain nginx, no AI rules); Utrecht (DSpace 7), Radboud (DSpace 6), Leiden (Drupal); OJS journals at TU Delft, UU, RUG, WUR and openjournals.nl; Delpher and DBNL (KB, own Apache) | Everything below, if the team that runs the server takes part |
| **Run by a vendor** | Pure Portals of eleven universities (Elsevier, Cloudflare);[^probes-pure] UvA/AUAS figshare (AWS WAF); kb.nl (Cloudflare); digital collections on CONTENTdm (OCLC) | Only what the vendor reports |

It follows that a kit reaches the data repositories, the self-hosted university repositories, the journal platforms and Delpher. The Pure Portals are reached through one vendor. Elsevier already acts on bots: it adds an update timestamp so that bots fetch a Pure page at most once a day,[^pure] so it is probable that it holds traffic data.

## Choosing pilot partners

A good partner meets most of these:

1. **Log access** without months of negotiation.
2. **Contrast** with the other partners: a different defence (none, Anubis, deny by default) or different content (data, publications, heritage). Contrast shows whether a defence changes what arrives.
3. **Bot load as a felt problem**, so the partner has a reason to take part.
4. **Reach:** a result that holds for many hosts, because the platform or the operator is shared.

| Candidate | Log access | Contrast | Reach | Notes |
|---|---|---|---|---|
| DANS Data Stations and DataverseNL | SURF runs the infrastructure[^probes] | Same platform, two Anubis difficulties[^probes] | DataverseNL is shared by many universities;[^probes] the PoC already uses its data | Anubis stops some bots before they reach the log. Its own logs must be read too. An honest bot user agent passed the challenge in a few requests,[^dans-anubis] so declared bots should reach the probes |
| 4TU.ResearchData | TU Delft Library | No defence, no AI rules:[^probes] a baseline | Four universities | Djehuty is open source, so a fix found here can go upstream |
| SURFsharekit | SURF | robots.txt `Disallow: /`:[^probes] compliance is readable from logs alone | All universities of applied sciences | A cheap first check; little probe work needed |
| Utrecht, DSpace 7 | Utrecht University Library | Self-hosted university repository[^probes] | DSpace is widely used | Probed in the [landscape survey](../research/landscape/netherlands.md) |
| One OJS platform (openjournals.nl, TU Delft OPEN, UU, RUG or WUR) | Platform team | Journals; openjournals.nl is open to every crawler[^probes] | Many journals per install; PKP upstream | |
| Delpher and DBNL (KB) | KB | Deny by default with an allowlist; names `Google-Extended` as blocked[^probes] | Heritage; large public-domain collections | The KB has an AI statement,[^kb-statement] so it has a stated interest in whether bots comply |
| Pure Portals | Elsevier, through UKB | Vendor-run, Cloudflare | Eleven universities[^probes-pure] | Report filled by Elsevier ([landscape](../research/landscape/netherlands.md#ukb-with-elsevier-where-needed), UKB question 5) |

Proposed order. This is a judgement on the criteria above, not a result:

- **First wave:** DANS Data Stations, DataverseNL and 4TU.ResearchData. SURF's role should make log access the quickest, and the three give a contrast between no defence and two Anubis settings on comparable data. SURFsharekit can be added at little cost, because its logs alone answer the compliance question.
- **Second wave:** Utrecht's DSpace 7, one OJS platform and Delpher, to cover publications, journals and heritage.
- **Alongside:** the Pure request through UKB.

## The kit (proposal)

Three parts. Each can be used without the next.

### 1. Log format

One include for nginx and one for Apache that add what the combined format drops: `Signature-Agent`, `Signature-Input`, `From`, `Accept`, `If-None-Match` and `If-Modified-Since`, plus request time. With these, signed bots[^ietf-httpsig] and conditional requests become visible. The log stays on the host.

### 2. Probe rules

Static rules, no running service. Each probe has a token unique to the site, so that crawlers cannot learn to skip them across sites.

- **Signal canaries.** Paths disallowed in robots.txt, one per signal: a global `Disallow`, one per named bot (GPTBot, ClaudeBot and so on), one per TDMRep and content-signal setting. A fetch of a canary path by a given class means that signal was ignored.
- **Redirect.** `/r/<token>` answers 301 to `/t/<token>`. A request for the target shows a bot that follows redirects.
- **Back-off.** One path answers 429 with `Retry-After: 60`. The gap until the next request from the same client shows whether it waits.
- **Bulk route.** robots.txt points to the sitemap and the OAI-PMH endpoint. Their use is read from the log.
- **Discovery.** One hidden link per page (`rel="nofollow"`, `aria-hidden="true"`, out of the tab order) leads crawlers to the probes. People do not see it.
- **Per-visitor tokens (optional).** If the hidden link carries a token derived from the requester (a hash of network prefix and user agent), a link seen from one network and fetched from another shows a crawler spread over many addresses. This is the case that is hardest to see otherwise. It needs a small server-side rule, so it comes last.

The probes observe only. They never block, because blocking would change the behaviour they measure. Where a challenge such as Anubis sits in front, the probe paths should sit behind it like any other page, and the challenge's own log is read alongside.

### 3. Analyser

An extension of the first traffic split (`dabgw.measure.traffic`, now removed), built in part as [Peil](README.md). Probe scoring is not built yet.

- verifies claimed identities against published IP ranges and reverse DNS;
- scores each class on each probe, and on robots.txt rules the host already has;
- writes an aggregated JSON report next to the current text output.

The JSON report is the shared format: the same fields whether a host fills it with the kit or a vendor fills it from its own data. Reports from several hosts can then be pooled. Pooling shows what no single host sees, such as one network crawling many repositories.

## Privacy

IP addresses in access logs are personal data.[^edpb] The design keeps the analysis on the host, prints only network prefixes (IPv4 /24, IPv6 /48) and hashes, and stores nothing new. Each partner's data protection officer will still need to see the design before the probes go live; the hidden link and the tokens are new processing, even if small. Where SURF runs the infrastructure, the operator (for example DANS) and SURF both have a say. Logs often sit with central IT or a shared reverse proxy, so access is part of the pilot plan, not an afterthought.

## Steps and exit points

1. **Logs only.** Run the analyser on existing logs with the extra fields, and read compliance where robots.txt already denies bots. Exit if bots are a small share of load: then direction A has answered, and the case for any bot-facing service is weak.
2. **Probes.** Add the probe rules for four to eight weeks. The result is a table of bot class against behaviour, per host.
3. **Decide.** Read the result against the premises in [directions](../report/directions.md): if declared crawlers that honour signals cause most load, policy and platform defaults (directions E and C) carry furthest; if disguised crawlers dominate, signals and tokens will not reach them, and defaults and rate limits matter more; if research tools are caught in defences, the research lane (B) gains weight.

The three readings in step 3 are judgements about what the data would imply, not results.

## Risks

- **Hidden links.** Done carelessly, they reach screen readers or look like link spam to search engines. The attributes above are meant to prevent both; this has to be checked on each pilot site.
- **Probes that leak.** If tokens are shared across sites, crawlers can learn to skip them.
- **Defences hide the population.** Behind Anubis or a CDN challenge, the probes see only what passes. The share that is stopped has to come from the defence's own log.
- **Few hosts.** The first wave is data repositories run on SURF infrastructure. It may not stand for publications or heritage; the second wave and the Pure track are meant to cover those.
- **Purpose stays unknown.** The data shows behaviour, not why a bot fetched.

## Not decided

- Whether the analyser stays in this repository or moves to its own, so that hosts can run it without the PoC.
- Who receives pooled reports, and under which agreement.
- Whether to ask vendors for raw counts or only for the aggregated report.

[^nl-absent]: Not found. Searched 2026-10-22. Recorded in [blocking and throttling](../research/solutions/technical/blocking-and-throttling/README.md#analysis).
[^probes]: Robots.txt, response headers and `/.well-known/tdmrep.json`, a few requests per host with a neutral user agent, 2026-10-03. Observation. Hosts and results recorded in [the Netherlands](../research/landscape/netherlands.md#the-dutch-landscape).
[^probes-pure]: `x-product` and `tdm-reservation` headers on the eleven Pure Portals, 2026-10-03. Observation. Recorded in [the Netherlands](../research/landscape/netherlands.md#publications-cris-portals-and-repositories).
[^dans-anubis]: Response pages of DANS Data Stations and DataverseNL, a few requests, not a test, 2026-10-03. Observation. Recorded in [proof-of-work challenges](../research/solutions/technical/blocking-and-throttling/proof-of-work-challenges.md#limits-and-side-effects).
[^pure]: [AI bots and the Pure Portal (Pure Help Center)](https://helpcenter.pure.elsevier.com/en_US/what-is-shown-on-the-portal/ai-bots-and-the-pure-portal). Primary. Checked 2026-10-22.
[^kb-statement]: [KB statement on commercial generative AI](https://www.kb.nl/en/ai-statement). Primary. Checked 2026-10-03, not rechecked.
[^openai-bots]: [OpenAI crawlers](https://developers.openai.com/api/docs/bots). Primary. Checked 2026-10-22.
[^ietf-httpsig]: [draft-ietf-webbotauth-httpsig-protocol-00](https://datatracker.ietf.org/doc/draft-ietf-webbotauth-httpsig-protocol/00/). Primary. Checked 2026-10-22.
[^no-agent-reporting]: Not found. Searched 2026-10-22. Recorded in [COUNTER agent metrics](../research/solutions/technical/measuring-bot-traffic/counter-agent-metrics.md).
[^edpb]: [EDPB Opinion 28/2024 on AI models (17 December 2024)](https://www.edpb.europa.eu/system/files/2024-12/edpb_opinion_202428_ai-models_en.pdf). Primary. Checked 2026-10-22.
[^ai-robots-txt]: [ai.robots.txt (GitHub)](https://github.com/ai-robots-txt/ai.robots.txt). Primary. Checked 2026-10-22.
[^counter-bots]: [COUNTER-Bots GitHub repository](https://github.com/COUNTERMetrics/COUNTER-Bots). Primary. Checked 2026-10-02, not rechecked.
[^known-agents-rename]: [Dark Visitors is now Known Agents, 3 Feb 2026](https://knownagents.com/posts/dark-visitors-is-now-known-agents). Primary. Checked 2026-10-22.
[^cf-aicc]: [AI Crawl Control (Cloudflare docs)](https://developers.cloudflare.com/ai-crawl-control/). Primary. Checked 2026-10-22.
[^anubis]: [Anubis (TecharoHQ)](https://github.com/TecharoHQ/anubis). Primary. Checked 2026-10-22.
[^coar-dwb]: [COAR, Dealing with Bots](https://dealing-with-bots.coar-repositories.org/). Primary. Checked 2026-10-22.
