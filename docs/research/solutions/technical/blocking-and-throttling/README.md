# Blocking and throttling

Category: [Technical](../README.md) · Last checked: 2026-10-22

## What this family does

These are the defences a host runs at its edge or in front of its site to limit what bots take: rate limits, challenges, tarpits, CDN bot management and IP blocking. Making the site itself cheaper to crawl belongs here too. They act on traffic whether or not the bot has said who it is or agreed to any terms.

## Solutions

| Solution | Problems | Highest step reached | Where it is used |
|----------|----------|----------------------|------------------|
| [Rate limits](rate-limits.md) | [Load](../../../problems.md#load) | Used by hosts (Zenodo: not enough alone)[^zenodo-jan] | Dataverse,[^dataverse-rate] Zenodo[^zenodo-limits] |
| [Proof-of-work challenges](proof-of-work-challenges.md) | [Load](../../../problems.md#load), [Caught in the net](../../../problems.md#caught-in-the-net) | Used by hosts, by choice | GNOME, kernel.org lists, FFmpeg, Duke archives,[^lwn-anubis] UNESCO (unverified, aggregator lists only), DANS Data Stations, DataverseNL[^dutch-landscape] |
| [Tarpits](tarpits.md) | [Load](../../../problems.md#load) | Used by hosts | Individual site owners[^kowatek] |
| [CDN bot management](cdn-bot-management.md) | [Load](../../../problems.md#load), [Cost](../../../problems.md#cost), [Caught in the net](../../../problems.md#caught-in-the-net) | Used by hosts (Read the Docs reports a 75% cut),[^rtd] with collateral damage (BMJ)[^mulvany] | Cloudflare customers by vendor default;[^mit-default] AWS WAF;[^aws-waf-blog] Elsevier Pure portals[^dutch-landscape] |
| [IP blocking](ip-blocking.md) | [Load](../../../problems.md#load), [Caught in the net](../../../problems.md#caught-in-the-net) | Used by hosts, by choice | SourceHut[^sourcehut-register] |
| [Making the site cheaper to crawl](site-design.md) | [Cost](../../../problems.md#cost) | Used by hosts | Pure Portal,[^pure] Wikimedia[^wikimedia-crawlers] |

## Analysis

**Residential proxies are the main evasion.** Scrapers route through ordinary home connections. That makes IP blocking and IP allow-lists useless. LWN (10 July 2026) describes coordinated requests from millions of addresses, each used only two or three times, so blocking an address is "just a waste of time".[^lwn-2026] Who uses them is in [Knowing who is there](../../../problems.md#knowing-who-is-there). It pushes defences towards behaviour scoring, proof-of-work and signed requests. This is a reading of the sources, not a measurement. Cloudflare reported a crawler using undeclared agents to avoid no-crawl rules;[^cf-perplexity] Perplexity replied that much of that traffic came from a hosted browser service.[^perplexity-reply] Signature checking is in [Web Bot Auth](../bot-verification/web-bot-auth.md).

**Every defence has collateral damage.** The table shows the overview; each file has the detail.

| Defence | Who gets caught |
|---------|-----------------|
| CDN bot blocking | BMJ's own institutional integrations, internal APIs, IP-based access and proxies[^mulvany] |
| Proof-of-work and CAPTCHAs | Low-power devices, RSS readers, assistive tools, users with disabilities (source not found) |
| Tarpits | Google Scholar or OpenAIRE harvesters (unverified, source not found) |
| IP range blocking | Research tools and CI on the same clouds (unverified, source not found) |
| Rate limits | A researcher's batch script (a judgement, not a measurement) |
| Blocking AI crawlers by name | The Internet Archive: more than 340 local news outlets limit its crawlers over concern that AI companies take their content from the Archive (Nieman Lab, May 2026, cited in the Archive's own FAQ)[^nieman-ia][^ia-faq] |

**What is the effect?** Read the Docs reports a cut in bandwidth (see [CDN bot management](cdn-bot-management.md)). COAR's guidance site says there is "no silver bullet".[^coar-dwb] Whether bots follow the defences is not the question here, because a defence does not ask them to. Bots dodge the weaker ones (Zenodo reports bots that dodge limits).[^zenodo-jan]

**By choice or by default.** Cloudflare's block of known AI crawlers is a vendor default.[^mit-default] Dutch university Pure portals sit behind Cloudflare, and [the edge belongs to Elsevier, not the library](../../../landscape/netherlands.md).[^dutch-landscape] Anubis at DANS is a repository team's own choice.[^dutch-landscape]

**Incentives.** Hosts want the load gone and can act alone, so these are the most adopted solutions. Bot operators have no reason to cooperate; they route around what they can. This is a judgement, not a measurement.

**What is missing.** A defence that tells a declared, well-behaved bot from a scraper without hurting machine users. No Dutch public load figures for research repositories were found (see [problems](../../../problems.md#load)) (source not found).

## For the gateway

- A signed, short-lived token is a better basis for a faster lane than an IP list, because IP lists fail against residential proxies. Without a token, the edge rule is the repository's choice (allow, throttle or block declared bots), see [doc 09](../../../../gateway/09-target-architecture.md).
- Rates stay in the edge config. nginx `limit_req` counts per server, so a repository on several servers needs a shared counter store or its CDN's rate limiting.
- A repository behind a CDN that already checks signatures could skip a separate verifier for that lane.
- Dumps do not replace these defences. See [bulk downloads](../bulk-downloads/README.md).

## Further reading

- [Mitigating the impact of AI bots (COAR)](https://coar-repositories.org/news-updates/mitigating-the-impact-of-ai-bots/)
- [Bots are scraping open data: how should researchers respond? (Nature)](https://www.nature.com/articles/d41586-026-01689-0)
- [FOSS infrastructure is under attack by AI companies (LibreNews)](https://thelibre.news/foss-infrastructure-is-under-attack-by-ai-companies/)
- [AI bots are overwhelming some journals (C&EN)](https://cen.acs.org/policy/publishing/AI-bots-overwhelming-journals/103/web/2025/04)
- [Report of the COAR Survey on AI Bots, June 2025](https://coar-repositories.org/wp-content/uploads/2025/06/Report-of-the-COAR-Survey-on-AI-Bots-June-2025-1.pdf)
- [Known Agents (formerly Dark Visitors)](https://darkvisitors.com/)

[^lwn-2026]: [An update on the scraper situation (LWN, 10 July 2026)](https://lwn.net/Articles/1081915/). Secondary. Checked 2026-10-22.
[^cf-perplexity]: [Perplexity is using stealth, undeclared crawlers (Cloudflare)](https://blog.cloudflare.com/perplexity-is-using-stealth-undeclared-crawlers-to-evade-website-no-crawl-directives/). Primary. Checked 2026-10-02, not rechecked.
[^perplexity-reply]: [Agents or bots? (Perplexity)](https://hub-prod.perplexity.ai/hub/blog/agents-or-bots-making-sense-of-ai-on-the-open-web). Primary. Checked 2026-10-02, not rechecked.
[^nieman-ia]: [More than 340 local news outlets are limiting the Internet Archive's access (Nieman Lab, 20 May 2026)](https://www.niemanlab.org/2026/05/more-than-340-local-news-outlets-are-limiting-the-internet-archives-access-to-their-journalism/). Secondary. Checked 2026-10-22.
[^ia-faq]: [FAQ: publishers blocking the Wayback Machine (Internet Archive)](https://help.archive.org/help/faq-publishers-blocking-the-wayback-machine/). Primary. Checked 2026-10-22.
[^dutch-landscape]: [Dutch library landscape](../../../landscape/netherlands.md). Observation (probes for this research, 2026-10-03).
[^coar-dwb]: [Dealing With Bots (COAR)](https://dealing-with-bots.coar-repositories.org/). Primary. Checked 2026-10-22.
[^zenodo-jan]: [Zenodo: planned improvements and support expectations (28 January 2026)](https://blog.zenodo.org/2026/01/28/2026-01-28-improvements-and-support-expectations/). Primary. Checked 2026-10-22.
[^zenodo-limits]: [Zenodo: new rate-limits to Search API (25 November 2025)](https://blog.zenodo.org/2025/11/25/2025-11-14-search-api-updates/). Primary. Checked 2026-10-22.
[^dataverse-rate]: [Rate Limiting (Dataverse guides)](https://guides.dataverse.org/en/latest/admin/rate-limiting.html). Primary. Checked 2026-10-02, not rechecked.
[^lwn-anubis]: [Anubis sends AI scraperbots to a well-deserved fate (LWN.net, 10 July 2025)](https://lwn.net/Articles/1028558/). Secondary. Checked 2026-10-22.
[^kowatek]: [AI haters build tarpits to trap and trick AI scrapers (Kowatek)](https://blog.kowatek.com/2025/01/28/ai-haters-build-tarpits-to-trap-and-trick-ai-scrapers-that-ignore-robots-txt/). Secondary. Checked 2026-10-02, not rechecked.
[^rtd]: [AI crawlers need to be more respectful (Read the Docs)](https://about.readthedocs.com/blog/2024/07/ai-crawlers-abuse/). Primary. Checked 2026-10-02, not rechecked.
[^mulvany]: [AI Bot traffic: a real problem, right now (Ian Mulvany, BMJ)](https://world.hey.com/ian.mulvany/ai-bot-traffic-a-real-problem-right-now-a6a513a3). Secondary. Checked 2026-10-02, not rechecked.
[^mit-default]: [Cloudflare will now block AI bots by default (MIT Technology Review)](https://www.technologyreview.com/2025/07/01/1119498/cloudflare-will-now-by-default-block-ai-bots-from-crawling-its-clients-websites/). Secondary. Checked 2026-10-02, not rechecked.
[^aws-waf-blog]: [Authenticate legitimate AI agent traffic with AWS WAF Bot Control (AWS)](https://aws.amazon.com/blogs/security/authenticate-legitimate-ai-agent-traffic-with-aws-waf-bot-control/). Primary. Checked 2026-10-02, not rechecked.
[^sourcehut-register]: [AI crawlers haven't learned to play nice with websites (The Register)](https://www.theregister.com/2025/03/18/ai_crawlers_sourcehut/). Secondary. Checked 2026-10-02, not rechecked.
[^pure]: [AI Bots and the Pure Portal (Pure Help Center)](https://helpcenter.pure.elsevier.com/en_US/what-is-shown-on-the-portal/ai-bots-and-the-pure-portal). Primary. Checked 2026-10-02, not rechecked.
[^wikimedia-crawlers]: [How crawlers impact the operations of the Wikimedia projects (Wikimedia Diff)](https://diff.wikimedia.org/2025/04/01/how-crawlers-impact-the-operations-of-the-wikimedia-projects/). Primary. Checked 2026-10-02, not rechecked.
