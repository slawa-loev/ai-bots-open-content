# Paid access

Category: [Agreements](../README.md) · Last checked: 2026-12-01

## What this family does
Paid access puts a price on a bot's request. The host states a price, the bot pays, and the host serves the content. Some schemes work at the gate with an HTTP 402 answer. Others work through a marketplace or through payment terms inside a licence file.

## Solutions
| Solution | Problems | Highest step reached | Where it is used |
|----------|----------|----------------------|------------------|
| [Pay per crawl](pay-per-crawl.md) | [Cost](../../../problems.md#cost), [nothing comes back](../../../problems.md#nothing-comes-back) | Used by hosts (closed beta; Cloudflare gives no site count;[^ppc] Pay Per Use announced July 2026[^cf-july]) | Sites behind Cloudflare |
| [x402](x402.md) | Cost, nothing comes back | Used by hosts (75 million transactions in 30 days, as of 2026-08-25; web content not split out)[^x402-site] | Crypto payment services and agent commerce |
| [IAB Tech Lab CoMP](comp.md) | Cost, nothing comes back | Specified (v1 final, 2026-04-28;[^iab-comp] no live use found[^comp-not-found]) | Ad-funded publishers (aimed at) |
| [RSL payment terms](rsl-payment-terms.md) | Nothing comes back, cost | Specified (v1.0, Dec 2025)[^rsl] | Backers named in [RSL terms](../../technical/usage-signals/rsl-terms.md#adoption) |
| [Licensing marketplaces](licensing-marketplaces.md) | Nothing comes back, cost | Built | News and media publishers |

Side note: HTTP status 402 is the shared building block of pay per crawl,[^cf-ppc] x402[^x402-whitepaper] and the OLP answer in RSL.[^rsl] It is not adopted on its own (source not found). The answer can carry a `Link` header to the terms[^rsl] ([RSL licence server](../../technical/access-passes/rsl-licence-server.md)).

## Analysis
- **Who uses it.** Most use is by choice of publishers who want money (marketplaces, RSL sign-ups) or by a CDN's setting (Cloudflare). A secondary source reports over 1 billion 402 responses a day, a count of answers, not of payments.[^leadgen] No figure for how many were paid was found.[^ppc-not-found] Cloudflare's default block for ad pages on new domains, announced on 1 July 2026 and applied from 15 September 2026, shows the CDN setting is moving from choice to default.[^cf-july]
- **Do bots follow it?** Not found. No AI company is named as reading RSL or as a CoMP adopter (checked 2026-10-22).[^rsl-bots-not-found][^comp-not-found] Microsoft Copilot and Yahoo are named as buyers on the Microsoft marketplace.[^msft-pcm] See [crawler operator policies](../../rules-and-norms/codes-of-conduct/crawler-operator-policies.md).
- **What is the effect?** Coindesk reported in March 2026 that demand for micropayments is weak (x402).[^coindesk] Cloudflare says it has signed more than 50 publisher-AI agreements since 2023, but not through pay per crawl.[^cf-report] No study that shows payment reducing load or raising income was found.[^ppc-not-found]
- **Incentives.** Hosts get money. Bot operators pay only where they cannot get the content another way. Payment at the gate says nothing about use after access. This is a judgement, not a measurement.
- **Risks.** Brookings warns of the same gatekeepers behind new tollbooths.[^brookings] Small and non-commercial users are shut out by a price. Everything here is built around in-copyright content for for-profit AI developers. The last two sentences are a judgement, not a measurement.
- **Missing.** A scheme for open content where the price is "attribution" or "contribution" and the gate stays open. RSL names these types,[^rsl] but no use of them was found (source not found).

## For the gateway
The gateway keeps a free, self-service lane ([principle P1 in doc 09](../../../../gateway/09-target-architecture.md)). Give-back (payment, compute, attribution) is recorded in the ledger and buys no rights and no speed. So the gateway stays out of payments and needs from this family only the `payment` types in RSL, to state what a provider asks, and the 402 answer with a link to the terms.

## Further reading
- [How Cloudflare Is Making AI Pay for Content (ByteByteGo)](https://blog.bytebytego.com/p/how-cloudflare-is-making-ai-pay-for)
- [The emerging AI content licensing market puts news publishers in a double bind (Nieman Lab)](https://www.niemanlab.org/2026/05/the-emerging-ai-content-licensing-market-puts-news-publishers-in-a-double-bind-a-new-report-warns/)

[^ppc]: [Pay per crawl (Cloudflare docs, 28 Jul 2026)](https://developers.cloudflare.com/ai-crawl-control/features/pay-per-crawl/what-is-pay-per-crawl/). Primary. Checked 2026-10-22.
[^cf-july]: [Your site, your rules: new AI traffic options for all customers (Cloudflare, 2026-07-01)](https://blog.cloudflare.com/content-independence-day-ai-options/). Primary. Checked 2026-10-22.
[^cf-ppc]: [Introducing Pay Per Crawl (Cloudflare blog)](https://blog.cloudflare.com/introducing-pay-per-crawl/). Primary. Checked 2026-10-02, not rechecked.
[^cf-report]: [Content Independence Day, one year on (Cloudflare, 2026-07-01)](https://blog.cloudflare.com/agentic-internet-bot-report/). Primary. Checked 2026-10-22.
[^leadgen]: [Cloudflare's 1 Billion 402s a Day (leadgen-economy.com)](https://www.leadgen-economy.com/blog/cloudflare-ai-crawl-control-publisher-economics/). Secondary. Checked 2026-10-02, not rechecked.
[^x402-site]: [x402 (x402.org)](https://www.x402.org/). Primary. Checked 2026-10-22.
[^x402-whitepaper]: [x402: An open standard for internet-native payments (whitepaper)](https://www.x402.org/x402-whitepaper.pdf). Primary. Checked 2026-10-02, not rechecked.
[^coindesk]: [Coinbase-backed AI payments protocol wants to fix micropayment but demand is just not there yet (Coindesk, 11 Mar 2026)](https://www.coindesk.com/markets/2026/03/11/coinbase-backed-ai-payments-protocol-wants-to-fix-micropayment-but-demand-is-just-not-there-yet). Secondary. Checked 2026-10-02, not rechecked.
[^iab-comp]: [CoMP (Content Monetization Protocols) Initiative Specification (IAB Tech Lab)](https://iabtechlab.com/standards/comp-content-monetization-protocols-initiative/). Primary. Checked 2026-10-22.
[^rsl]: [Really Simple Licensing (RSL) 1.0 Specification (RSL Collective)](https://rslstandard.org/rsl). Primary. Checked 2026-10-22.
[^msft-pcm]: [Building Toward a Sustainable Content Economy for the Agentic Web (Microsoft Advertising, Feb 2026)](https://about.ads.microsoft.com/en/blog/post/february-2026/building-toward-a-sustainable-content-economy-for-the-agentic-web). Primary. Checked 2026-10-22.
[^brookings]: [Same gatekeepers, new tollbooths in the AI content licensing market (Brookings)](https://www.brookings.edu/articles/same-gatekeepers-new-tollbooths-in-the-ai-content-licensing-market/). Study. Checked 2026-10-02, not rechecked.
[^ppc-not-found]: Not found. Searched 2026-10-22. Recorded in [Pay per crawl](pay-per-crawl.md).
[^comp-not-found]: Not found. Searched 2026-10-22. Recorded in [IAB Tech Lab CoMP](comp.md).
[^rsl-bots-not-found]: Not found. Searched 2026-10-22. Recorded in [RSL payment terms](rsl-payment-terms.md).
