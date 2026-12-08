---
summary: "A content delivery network or web application firewall in front of the site decides which requests get through and blocks known AI crawlers."
control: vendor
effort: run-service
step: used-by-hosts
effect: shown
acts_on: [polite, naive]
openness: {service: restricts}
outcomes: [vendor-rules]
side_effects: high
---
# CDN bot management

Family: [Blocking and throttling](README.md) · Last checked: 2026-10-22
Also in: [Paid access](../../agreements/paid-access/pay-per-crawl.md) (Cloudflare pay-per-crawl), [Bot verification](../bot-verification/web-bot-auth.md) (signature checking)

## What it is

A content delivery network (CDN) or web application firewall sits in front of the site and decides which requests get through. Cloudflare's AI Crawl Control blocks known, declared AI crawlers by default. Fastly and Akamai sell behavioural bot scoring. AWS WAF Bot Control labels and filters bots, and can check signed requests from AI agents. The host sets the rules; the vendor supplies the lists and the scoring.

## Problems it addresses

- [Load](../../../problems.md#load)
- [Cost](../../../problems.md#cost)
- [Caught in the net](../../../problems.md#caught-in-the-net) (as a side effect)

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | No standard. Vendor products. | |
| Built | Yes: Cloudflare, Fastly, Akamai, AWS WAF Bot Control | Cloudflare blog[^cf-crawl-control], AWS blog[^aws-waf-blog] |
| Used by hosts | Yes, by choice and by vendor default, mostly by vendor default. Cloudflare has blocked known AI crawlers by default since July 2025, on a free tier. For Dutch repositories, see [The Netherlands](../../../landscape/netherlands.md). | MIT Technology Review[^mit-default], [Dutch library landscape](../../../landscape/netherlands.md)[^probes] |
| Followed by bots | Not applicable: enforced, not requested | |

## Effect

**Shown.** Read the Docs blocked all traffic from the bots that Cloudflare lists as AI crawlers, and bandwidth for its downloadable files fell by 75%, from about 800 GB to 200 GB a day (July 2024).[^rtd] Counter-example: at BMJ, Cloudflare blocking broke internal APIs, IP-based institutional access and proxies.[^mulvany]

Acts on: polite bots and naive bots. Declared crawlers get blocked unless the host allow-lists them, and undeclared ones are caught by scoring. Residential proxies weaken scoring, so disguised bots are not reliably stopped.

Openness: restricts service. The edge blocks declared AI crawlers and bots caught by scoring, so the server answers fewer clients. Rights and availability stay as they are.

## Incentives

- **Hosts:** little work, and a default that is on already. Fits sites that are behind the CDN anyway.
- **Bot operators:** declared crawlers get blocked unless the host allow-lists them. Undeclared ones are caught only by scoring, and residential proxies weaken scoring (see [README](README.md#analysis)).

## Limits and side effects

- **Read the Docs (2024).** Blocking AI crawlers cut download bandwidth by 75%[^rtd], from about 800 GB to 200 GB a day. For the crawler and its cost, see [Cost](../../../problems.md#cost).
- **BMJ.** Bot traffic passed human traffic[^mulvany]. Cloudflare blocking also broke internal APIs, IP-based institutional access and proxies. Legitimate machine clients need allow-listing.
- **Fastly.** AI Bot Management[^fastly-ai-bots] separates AI crawlers (training) from AI fetchers (real-time answers) and lets a customer allow, throttle, monitor or block each, using behaviour and request signals. Launch date and price: Not found on the product page.
- **Akamai.** Bot Manager[^akamai-bot-manager] scores traffic from 0 (human) to 100 (bot) and responds in tiers: watch, challenge, mitigate. It offers a form to register a bot or AI agent and custom bot categories so partners' agents get through. The page describes no AI-crawler-specific controls.
- **False positives** for Fastly and Akamai are not separately documented: Not found.
- **Behind a CDN only.** The default block works only for hosts that use that CDN.
- **AWS WAF Bot Control** checks Web Bot Auth signatures[^aws-waf] (announced 21 November 2025) and labels requests verified, invalid, expired or unknown. A July 2026 AWS post[^aws-waf-blog] describes authenticating legitimate AI agent traffic. A repository behind it could skip a separate signature check for that lane.

## Related

- [Web Bot Auth](../bot-verification/web-bot-auth.md): the signatures the CDN checks
- [Pay-per-crawl](../../agreements/paid-access/pay-per-crawl.md): Cloudflare's HTTP 402 offer
- [Proof-of-work challenges](proof-of-work-challenges.md), [Rate limits](rate-limits.md), [IP blocking](ip-blocking.md)

## Further reading

- [Verified bots (Cloudflare docs)](https://developers.cloudflare.com/bots/concepts/bot/verified-bots/)
- [AWS WAF Bot Control rule group](https://docs.aws.amazon.com/waf/latest/developerguide/aws-managed-rule-groups-bot.html)


[^cf-crawl-control]: [Introducing AI Crawl Control (Cloudflare)](https://blog.cloudflare.com/introducing-ai-crawl-control/). Primary. Checked 2026-10-02, not rechecked.
[^aws-waf-blog]: [Authenticate legitimate AI agent traffic with AWS WAF Bot Control (AWS)](https://aws.amazon.com/blogs/security/authenticate-legitimate-ai-agent-traffic-with-aws-waf-bot-control/). Primary. Checked 2026-10-02, not rechecked.
[^mit-default]: [Cloudflare will now block AI bots by default (MIT Technology Review)](https://www.technologyreview.com/2025/07/01/1119498/cloudflare-will-now-by-default-block-ai-bots-from-crawling-its-clients-websites/). Secondary. Checked 2026-10-02, not rechecked.
[^rtd]: [AI crawlers need to be more respectful (Read the Docs, 25 July 2024)](https://about.readthedocs.com/blog/2024/07/ai-crawlers-abuse/). Primary. Checked 2026-12-04.
[^mulvany]: [AI Bot traffic: a real problem, right now (Ian Mulvany, BMJ)](https://world.hey.com/ian.mulvany/ai-bot-traffic-a-real-problem-right-now-a6a513a3). Secondary. Checked 2026-10-02, not rechecked.
[^fastly-ai-bots]: [Fastly AI Bot Management](https://www.fastly.com/products/fastly-ai-bot-management). Primary. Checked 2026-10-22.
[^akamai-bot-manager]: [Akamai Bot Manager](https://www.akamai.com/products/bot-manager). Primary. Checked 2026-10-22.
[^aws-waf]: [AWS WAF announces Web Bot Auth support](https://aws.amazon.com/about-aws/whats-new/2025/11/aws-waf-web-bot-auth-support). Primary. Checked 2026-10-06, not rechecked.
[^probes]: Robots.txt, response headers and `/.well-known/tdmrep.json`, a few requests per repository with a neutral user agent, 2026-10-03. Observation. Repositories and results recorded in [the Netherlands](../../../landscape/netherlands.md#the-dutch-landscape).
