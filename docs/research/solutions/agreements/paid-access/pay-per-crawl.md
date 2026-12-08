---
summary: "A Cloudflare service that lets a site charge AI crawlers per request and answers a crawler that has not paid with HTTP 402."
control: vendor
effort: run-service
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {service: shifts}
outcomes: [vendor-rules]
side_effects: medium
---
# Pay per crawl (Cloudflare)

Family: [Paid access](README.md) · Last checked: 2026-12-01
Also in: [Blocking and throttling](../../technical/blocking-and-throttling/README.md) (Cloudflare's default block of AI crawlers)

## What it is
Cloudflare's service that lets a site charge AI crawlers per request. A crawler that has not paid gets an HTTP 402 ("payment required") answer. Cloudflare introduced it[^cf-ppc] in July 2025 (see also its changelog[^cf-ppc-changelog]). In January 2026 Cloudflare bought Human Native[^cnbc-human-native], a data marketplace, to build a payment model for AI training data[^decoder-human-native]. The service is a closed beta and runs only for sites behind Cloudflare. Cloudflare's docs[^ppc] (updated 28 July 2026) say sites join by form or through an account executive, set a price per zone, and Cloudflare acts as merchant of record. If a WAF or bot-management rule blocks a crawler, that rule overrides the charge. On 1 July 2026 Cloudflare described Pay Per Crawl turning into "Pay Per Use"[^cf-july], tested with AI companies such as Ceramic.ai and You.com (as reported in secondary sources; the post that was opened does not say so), and announced the Monetization Gateway[^cf-monetization] for charging any resource over [x402](x402.md), on a waitlist.

## Problems it addresses
- [Cost](../../../problems.md#cost): the site is paid for each crawl.
- [Nothing comes back](../../../problems.md#nothing-comes-back): money flows to the host.

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Cloudflare's own interface, not an open standard | Cloudflare blog[^cf-ppc] |
| Built | Yes, a closed Cloudflare product with per-use pricing | Changelog, 2025-07-01[^cf-ppc-changelog] |
| Used by hosts | Yes, by choice and by vendor default. Closed beta; Cloudflare gives no count of participating sites. A secondary source reports over 1 billion 402 responses a day (as of 2026), which mixes sites that chose it with default blocking. Stack Overflow is a named participant | Docs[^ppc], leadgen-economy[^leadgen], Stack Overflow[^stackoverflow-ppc] |
| Followed by bots | Not found. No count of AI companies that pay. Cloudflare's 1 July 2026 report says more than 50 publisher-AI agreements have been signed since 2023 (not tied to pay per crawl) | Cloudflare report, 2026-07-01[^cf-report] |

## Effect

**Untested.** Searched 2026-10-22: no published payout totals, no count of paying AI companies and no independent measure of the effect on crawler load or publisher income. Cloudflare itself moved in July 2026 from charging per crawl to a "Pay Per Use" model, which suggests per-crawl pricing was not enough (a reading made for this research, not Cloudflare's statement[^cf-july]).

Acts on: bots that pay. A crawler that has not paid gets a 402 answer, so it pays or loses access to sites behind Cloudflare.

Openness: shifts service. A crawler that has not paid gets a 402 answer, so the server answers only for payment and the bot operator pays for the answers. Rights and availability stay as they are.

## Incentives
- **Hosts:** a price for each crawl, set by the host, and a block for crawlers that do not pay. From 15 September 2026, new domains were to get a default block of Training and Agent crawlers on pages that show ads (Cloudflare, 2026-07-01[^cf-july]). Cloudflare's own pages conflict on this; see Limits.
- **Bot operators:** pay, or lose access to sites behind Cloudflare. Crawlers that mix search and training lose access to ad pages when the site blocks Training.

## Limits and side effects
- Cloudflare also began to block known AI crawlers by default in July 2025 (MIT Technology Review[^mit-default]). From 1 July 2026 Cloudflare sorts AI traffic into Search, Agent and Training, and a site can block each on all pages, on pages with ads, or not at all. From 15 September 2026, for new domains onboarding to Cloudflare, Training and Agent are blocked by default on pages that display ads; Search stays allowed. A crawler that mixes behaviours is treated by the most restrictive rule, so Googlebot, Applebot and Bingbot are blocked for sites that block Training. Customers can opt out in their Security settings until 15 September. The post does not say whether existing domains get the same default (Cloudflare, 2026-07-01[^cf-july]). Cloudflare's block AI bots page[^cf-block-ai] says that new domains allow all three by default and names no date, so the blog and the docs page conflict (checked 2026-12-01). Engadget[^engadget-cf] says free accounts that do not opt out are covered too; Cloudflare does not say so (unverified). No report on what happened after 15 September was found ([U1](../../../claims.md)).
- It shuts out small and non-commercial users, who cannot or will not pay.
- It works only where the site sits behind Cloudflare, and the reader of the 402 must handle payment.
- Payment is enforceable at the gate. What the bot does with the content after payment is not ([after the download](../../technical/after-the-download/README.md)).

## Related
- [x402](x402.md): another use of HTTP 402, with stablecoin payment.
- [RSL payment terms](rsl-payment-terms.md): a standard way to state a crawl price.
- [Licensing marketplaces](licensing-marketplaces.md).

## Further reading
- [Why Stack Overflow and Cloudflare launched a pay-per-crawl model](https://stackoverflow.blog/2026/02/19/stack-overflow-cloudflare-pay-per-crawl/)
- [How Cloudflare Is Making AI Pay for Content (ByteByteGo)](https://blog.bytebytego.com/p/how-cloudflare-is-making-ai-pay-for)

[^cf-ppc]: [Introducing Pay Per Crawl (Cloudflare blog)](https://blog.cloudflare.com/introducing-pay-per-crawl/). Primary. Checked 2026-10-02, not rechecked.
[^cf-ppc-changelog]: [2025-07-01 pay-per-crawl changelog (Cloudflare developers)](https://developers.cloudflare.com/changelog/2025-07-01-pay-per-crawl/). Primary. Checked 2026-10-02, not rechecked.
[^cnbc-human-native]: [Cloudflare acquires AI data marketplace Human Native (CNBC)](https://www.cnbc.com/2026/01/15/cloudflare-ai-human-native-acquisition.html). Secondary. Checked 2026-10-02, not rechecked.
[^decoder-human-native]: [Cloudflare acquires Human Native to build new payment model for AI training data (The Decoder)](https://the-decoder.com/cloudflare-acquires-human-native-to-build-new-payment-model-for-ai-training-data/). Secondary. Checked 2026-10-02, not rechecked.
[^ppc]: [Pay per crawl (Cloudflare docs)](https://developers.cloudflare.com/ai-crawl-control/features/pay-per-crawl/what-is-pay-per-crawl/). Primary. Checked 2026-10-22.
[^cf-july]: [Your site, your rules: new AI traffic options for all customers (Cloudflare, 2026-07-01)](https://blog.cloudflare.com/content-independence-day-ai-options/). Primary. Checked 2026-12-01.
[^cf-monetization]: [Announcing the Monetization Gateway (Cloudflare, 2026-07-01)](https://blog.cloudflare.com/monetization-gateway/). Primary. Checked 2026-10-22.
[^leadgen]: [Cloudflare's 1 Billion 402s a Day (leadgen-economy.com)](https://www.leadgen-economy.com/blog/cloudflare-ai-crawl-control-publisher-economics/). Secondary. Checked 2026-10-02, not rechecked.
[^stackoverflow-ppc]: [Why Stack Overflow and Cloudflare launched a pay-per-crawl model (Stack Overflow blog, 19 February 2026)](https://stackoverflow.blog/2026/02/19/stack-overflow-cloudflare-pay-per-crawl/). Primary. Checked 2026-12-02.
[^cf-report]: [Content Independence Day, one year on (Cloudflare, 2026-07-01)](https://blog.cloudflare.com/agentic-internet-bot-report/). Primary. Checked 2026-10-22.
[^mit-default]: [Cloudflare will now block AI bots from crawling its clients' websites by default (MIT Technology Review)](https://www.technologyreview.com/2025/07/01/1119498/cloudflare-will-now-by-default-block-ai-bots-from-crawling-its-clients-websites/). Secondary. Checked 2026-10-02, not rechecked.
[^cf-block-ai]: [Block AI bots (Cloudflare docs)](https://developers.cloudflare.com/bots/additional-configurations/block-ai-bots). Primary. Checked 2026-12-01.
[^engadget-cf]: [Cloudflare will filter out web crawlers that serve AI companies (Engadget)](https://engadget.com/2207360/cloudflare-will-filter-out-web-crawlers-that-serve-ai-companies). Secondary. Checked 2026-12-01.
