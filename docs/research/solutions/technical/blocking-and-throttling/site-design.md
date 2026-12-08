---
summary: "The host changes the site so that each crawl costs less, for example with caching, static exports and fewer crawlable URL combinations."
control: host
effort: change-config
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {availability: adds}
outcomes: [open-at-own-cost]
side_effects: low
---
# Making the site cheaper to crawl

Family: [Blocking and throttling](README.md) · Last checked: 2026-10-06
Also in: [Bulk downloads](../bulk-downloads/README.md) (static exports), [Licence information](../licence-information/signposting.md) (Signposting)

## What it is

Instead of keeping bots out, the host changes the site so that each crawl costs less. The steps:

- **Shrink the crawlable surface.** Do not expose endless filter and search URL combinations to crawlers.
- **Cache the long tail.** Bots cost most where caches miss.
- **Separate machine endpoints from human pages.** Then defences can be strict on HTML and generous but watched on the API.
- **Publish static exports.** Snapshots remove query load for anyone willing to use them (see [data dumps](../bulk-downloads/data-dumps.md)).
- **Add Signposting and good sitemaps.** A well-behaved harvester then needs fewer requests (see [Signposting](../licence-information/signposting.md)). COAR has a discoverability guide[^coar-discoverability].

## Problems it addresses

- [Cost](../../../problems.md#cost)
- [Load](../../../problems.md#load)

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Guidance only | COAR discoverability guide[^coar-discoverability] |
| Built | Yes, platform by platform | Below |
| Used by hosts | Yes. Pure: Cloudflare, robots.txt and TDMRep, plus an update timestamp. DSpace 7/8 and EPrints: no platform-specific guidance found. | Pure Help Center[^pure] |
| Followed by bots | Not found. Searched 2026-10-22. | |

## Effect

**Untested.** No measured result for these design changes found. Searched 2026-10-22. COAR's Dealing with Bots site says there is "no silver bullet".[^coar-dwb] Wikimedia's finding shows where the cost is (see Limits and side effects below).

Acts on: polite bots. A well-behaved harvester needs fewer requests when the site offers cheaper routes. A bot that crawls HTML ignores a static export, so naive and disguised bots are not changed.

Openness: adds availability. It adds cheaper routes to the content, such as a static export that makes the content available in a second place, and limits nothing.

## Incentives

- **Hosts:** cuts cost for all clients, humans too, and does not shut anyone out. It takes engineering effort per platform.
- **Bot operators:** fewer requests per record, but only if they use the cheaper routes.

## Limits and side effects

- **Wikimedia's long-tail finding (April 2025).** Bots are about 35% of pageviews but 65% of the most expensive traffic, because they hit the uncached long tail. Commons media bandwidth is up 50% since early 2024 (Wikimedia Diff[^wikimedia-crawlers]).
- **Faceted search.** Hellman (2025)[^hellman] describes bots that use "as many connections as you have room for", send randomly generated user-agent strings and get lost in faceted search. He can no longer offer more than two facets.
- **Pure Portal.** Elsevier's page "AI Bots and the Pure Portal" says it uses Cloudflare, robots.txt and TDMRep, and is adding an update timestamp so that bots fetch at most once a day. It does not use `Crawl-delay`. Most Dutch universities run Pure (see [The Netherlands](../../../landscape/netherlands.md#publications-cris-portals-and-repositories)), so this is in effect their policy for publication metadata (Pure Help Center[^pure]).
- **Dataverse.** Has tier and per-command rate limits and signed URLs (see [rate limits](rate-limits.md)).
- **Markdown copies for AI agents.** Two measurements show how often agents ask for a Markdown copy of a page in place of the HTML page. Evil Martians tracked agents that fetch pages for a person on its own site in September and October 2026. Agents asked for the Markdown version in 56% of reads. Claude Code made 94% of those Markdown requests, while ChatGPT's fetcher read HTML on 99% of its requests.[^evilmartians-ai-reads] Ora and Vercel studied 1,033 agent runs on 25 sites from June to August 2026, without naming the agents. In that study 65.1% of web fetches asked for Markdown. On the seven sites that published an `openapi.json`, agents fetched it in 21% of runs.[^vercel-agents]
- The design changes help only if the bot takes the cheaper route. A bot that crawls HTML ignores a static export.

## Related

- [Data dumps](../bulk-downloads/data-dumps.md)
- [Harvesting protocols](../bulk-downloads/harvesting-protocols.md)
- [Signposting](../licence-information/signposting.md)
- [CDN bot management](cdn-bot-management.md): caching and strict rules on HTML

## Further reading

- [Google, How to specify a canonical URL](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls): Googlebot reads a `rel="canonical"` HTTP header
- [Open repositories are being profoundly impacted by AI bots and other crawlers: results of a COAR survey](https://coar-repositories.org/news-updates/open-repositories-are-being-profoundly-impacted-by-ai-bots-and-other-crawlers-results-of-a-coar-survey/). Primary. Checked 2026-10-22.

[^coar-discoverability]: [Repository Discoverability Implementation Guide (COAR)](https://coar-repositories.org/repository-discoverability-implementation-guide/). Primary. Checked 2026-10-02, not rechecked.
[^pure]: [AI Bots and the Pure Portal (Pure Help Center)](https://helpcenter.pure.elsevier.com/en_US/what-is-shown-on-the-portal/ai-bots-and-the-pure-portal). Primary. Checked 2026-10-02, not rechecked.
[^coar-dwb]: [Dealing With Bots (COAR)](https://dealing-with-bots.coar-repositories.org/). Primary. Checked 2026-10-22.
[^wikimedia-crawlers]: [How crawlers impact the operations of the Wikimedia projects (Wikimedia Diff)](https://diff.wikimedia.org/2025/04/01/how-crawlers-impact-the-operations-of-the-wikimedia-projects/). Primary. Checked 2026-10-02, not rechecked.
[^hellman]: [AI bots are destroying Open Access (Go To Hellman)](https://go-to-hellman.blogspot.com/2025/03/ai-bots-are-destroying-open-access.html?m=1). Secondary. Checked 2026-10-02, not rechecked.
[^evilmartians-ai-reads]: [Which AI actually reads your site? Two months of AI agent and LLM traffic, measured (Evil Martians, 21 July 2026, updated November 2026)](https://evilmartians.com/chronicles/which-ai-actually-reads-your-site-two-months-of-llm-traffic-measured). Primary. Checked 2026-12-08.
[^vercel-agents]: [Make your site readable by AI agents (Vercel and Ora, 28 August 2026, updated 3 September 2026)](https://vercel.com/kb/guide/make-your-site-readable-by-ai-agents). Study. Checked 2026-12-08.
