---
summary: "A crawl-to-refer ratio is the number of pages a platform's crawlers fetch for each visit the platform sends back."
control: vendor
effort: run-service
step: built
effect: untested
acts_on: []
openness: {}
outcomes: []
side_effects: low
---
# Crawl-to-refer ratios

Family: [Measuring bot traffic](README.md) · Last checked: 2026-10-22

## What it is
A crawl-to-refer ratio is the number of pages a platform's crawlers fetch for each visit the platform sends back. A high ratio means the platform takes a lot and returns little. Cloudflare Radar[^cf-radar-glossary] counts crawl requests for HTML pages by `User-Agent` and referral requests for HTML pages by `Referer`, per platform. The ratio shows the problem from the CDN side. It tells a single host nothing about its own traffic.

Treat the numbers as direction, not fact. Cloudflare says[^cf-radar] its ratios "may overstate" the true ratio because traffic from native apps may carry no `Referer` header, and it does not know by how much.

Cloudflare's monthly table, published 29 August 2025[^cf-radar] (pages crawled per referred visit, as of July 2025):

| Platform | January 2025 | July 2025 |
|----------|--------------|-----------|
| Anthropic | about 286,930 : 1 | about 38,066 : 1 |
| OpenAI | about 1,217 : 1 | about 1,091 : 1 |
| Perplexity | about 55 : 1 | about 195 : 1 |
| Microsoft | about 39 : 1 | about 41 : 1 |
| Google | about 3.8 : 1 | about 5.4 : 1 |

The same post[^cf-radar] gives the purpose of AI crawling over the past 12 months: training 80%, search 18%, user actions 2%. Cloudflare classes purpose from operator disclosures and industry sources. Its referral data comes from news-related customers, not the whole web.

Later 2026 figures circulate on SEO and tech blogs. Their periods and values disagree, and no primary Cloudflare page for them was found. They are not used here. Not found: a Cloudflare page with 2026 platform figures that could be opened.

## Problems it addresses
- [Losing sight](../../../problems.md#losing-sight): fewer visits and citations come back.
- [Nothing comes back](../../../problems.md#nothing-comes-back): a measure of what flows back to hosts.

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Not applicable. It is a published measure, not a standard. | |
| Built | Yes. Radar has published the ratio since 1 July 2025. | Cloudflare changelog[^radar-changelog] |
| Used by hosts | Not found for open-content repositories. Cloudflare also offers a per-site version, Business Insights, which counts referrals through UTM parameters and is a different calculation. | Cloudflare Business Insights docs[^cf-business-insights] |
| Followed by bots | Not applicable. | |

## Effect

**Untested.** It describes the problem; it does not reduce it.

Acts on: no visitors. A ratio is a published measure, and it stops or changes no request.

Openness: none. A ratio only measures, and it limits nothing.

## Incentives
- **Hosts:** a ratio gives a host a number for how little referral traffic AI platforms send back. Not found: evidence of hosts using it in negotiations.
- **Bot operators:** Not found: evidence that a published ratio changes behaviour. Cloudflare's post[^cf-radar] shows Anthropic's ratio fell 86.7% between January and July 2025, but gives no cause.

## Limits and side effects
- Cloudflare sees only its own network, and chooses which platforms to list.
- Crawling for training has no referral to measure, so the ratio mixes purposes.
- Cloudflare notes seasonality and a fixed customer set. One reading proves little.

## Related
- [COUNTER agent metrics](counter-agent-metrics.md): the host-side count of agent use.
- [Bot lists for statistics](bot-lists-for-statistics.md): how a host decides which requests are bots at all.
- [Blocking and throttling](../blocking-and-throttling/): defences that respond to the same traffic.

## Further reading
- [Radar AI Insights](https://radar.cloudflare.com/ai-insights): the live dashboard. It refused automated fetching, so its current figures were not read.

[^cf-radar-glossary]: [Radar glossary, crawl-to-refer ratio (Cloudflare docs)](https://developers.cloudflare.com/radar/glossary/). Primary. Checked 2026-10-22.
[^cf-radar]: [The crawl-to-click gap: Cloudflare data on AI bots, training, and referrals (Cloudflare blog)](https://blog.cloudflare.com/crawlers-click-ai-bots-training/). Primary. Checked 2026-10-22.
[^radar-changelog]: [Bot and Crawler Insights in Cloudflare Radar, changelog 2025-07-01](https://developers.cloudflare.com/changelog/post/2025-07-01-radar-bots-insights/). Primary. Listed in search results, not opened. Checked 2026-10-22, not rechecked.
[^cf-business-insights]: [Business Insights (Cloudflare docs)](https://developers.cloudflare.com/bots/business-insights/). Primary. Listed in search results, not opened. Checked 2026-10-22, not rechecked.
