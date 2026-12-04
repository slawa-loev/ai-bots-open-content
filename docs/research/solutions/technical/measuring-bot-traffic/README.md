# Measuring bot traffic

Category: [Technical](../README.md) · Last checked: 2026-10-22

## What this family does
It helps a host see how much of its traffic is bots, and what comes back for it. Without this, usage statistics count bots as readers, and a host cannot tell how much of its load is agents. Before COUNTER 5.1.1 (guidance of April 2026) the only option in the usage standard was to exclude robots.[^counter-ai][^counter-78]

## Solutions
| Solution | Problems | Highest step reached | Where it is used |
|----------|----------|----------------------|------------------|
| [COUNTER agent metrics](counter-agent-metrics.md) | [Losing sight](../../../problems.md#losing-sight) | Specified (COUNTER 5.1.1).[^counter-ai] IRUS only excludes robots.[^irus] | No use of `Access_Method: Agent` found anywhere.[^no-agent-reporting] |
| [Crawl-to-refer ratios](crawl-to-refer-ratios.md) | [Losing sight](../../../problems.md#losing-sight), [Nothing comes back](../../../problems.md#nothing-comes-back) | Built (published by Cloudflare Radar)[^radar-changelog] | CDN-wide view. No host-level use found.[^no-host-ratio] |
| [Bot lists for statistics](bot-lists-for-statistics.md) | [Losing sight](../../../problems.md#losing-sight), [Knowing who is there](../../../problems.md#knowing-who-is-there) | Built | COUNTER-Bots;[^counter-bots] some repositories use shared white-lists (COAR survey, April 2025)[^coar-survey-tagteam] |

## Analysis
- **What is the effect?** Not found.[^no-agent-reporting] There is a standard for reporting agent use, but no evidence of platforms or repositories using it yet.[^no-agent-reporting] A host sees user agents and IP addresses today. Per-client, per-purpose numbers need a way to name the client.
- **Who uses it?** IRUS (Jisc) excludes robots under COUNTER's rules; its robot policy, last updated January 2022, says nothing about agent reporting.[^irus] No COUNTER-style reporting of agent use was found.[^no-agent-reporting] No public load figures for Dutch research repositories were found either (source not found).
- **Do bots follow it?** Not applicable. This family is host-side counting. Bots take no part.
- **Incentives:** hosts get numbers for funders and for choosing defences. Bot operators have no incentive here, and no part in it. This is a judgement, not a measurement.
- **What is missing:** a count that separates declared agents from disguised ones. Lists catch names; disguised bots are outside them. This is a judgement, not a measurement.

## For the gateway
The gateway collects usage from the bulk channel and, where origins share it, from edges. It reports per provider, bot and purpose in COUNTER agent style ([doc 09](../../../../gateway/09-target-architecture.md), layer L8). Token-holders and receipts name the client; usage receipts map to COUNTER 5.1.1 later ([doc 12](../../../../gateway/12-content-scope-and-channel-network.md)). Before any design change, the pilot splits one repository's traffic into signed, token holders, declared crawlers without a token, likely disguised bots and people ([doc 15](../../../../gateway/15-bot-groups-and-crawl-scale.md)); [Peil](../../../../peil/README.md) reads access logs offline for this. Directions across families are compared in [directions](../../../../report/directions.md).

## Further reading
- [Dealing With Bots: A COAR Resource for Repository Managers](https://dealing-with-bots.coar-repositories.org/)

[^counter-ai]: [Best Practice on AI usage (COUNTER Metrics)](https://www.countermetrics.org/code-of-practice/best-practice/bp-ai/). Primary. Checked 2026-10-22.
[^counter-78]: [7.8 Internet Robots and Crawlers (COUNTER CoP R5 5.1.1)](https://cop5.countermetrics.org/en/5.1.1/07-processing/08-internet-robots-and-crawlers.html). Primary. Checked 2026-10-22.
[^irus]: [How IRUS excludes robots and rogue usage (Jisc)](https://irus.jisc.ac.uk/r5/us/about/policies/robots/). Primary. Checked 2026-10-22.
[^radar-changelog]: [Bot and Crawler Insights in Cloudflare Radar, changelog 2025-07-01](https://developers.cloudflare.com/changelog/post/2025-07-01-radar-bots-insights/). Primary. Listed in search results, not opened. Checked 2026-10-22, not rechecked.
[^counter-bots]: [COUNTER-Bots GitHub repository](https://github.com/COUNTERMetrics/COUNTER-Bots). Primary. Checked 2026-10-02, not rechecked.
[^coar-survey-tagteam]: [Open repositories are being profoundly impacted by AI bots: results of a COAR survey (COAR, via TagTeam)](https://tagteam.harvard.edu/hub_feeds/119/feed_items/13712567). Secondary copy of a primary report. Checked 2026-10-22.
[^no-agent-reporting]: Not found. Searched 2026-10-22. Recorded in [COUNTER agent metrics](counter-agent-metrics.md).
[^no-host-ratio]: Not found. Searched 2026-10-22. Recorded in [Crawl-to-refer ratios](crawl-to-refer-ratios.md).
