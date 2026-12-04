# Codes of conduct

Category: [Rules and norms](../README.md) · Last checked: 2026-10-22

## What this family does
Codes of conduct are promises by bot operators about how their crawlers behave. One is a public code under EU rules (the GPAI Code of Practice). The other is each operator's own published policy.

## Solutions
| Solution | Problems | Highest step reached | Where it is used |
|----------|----------|----------------------|------------------|
| [GPAI Code of Practice, copyright chapter](gpai-code-of-practice.md) | [Getting rules followed](../../../problems.md#getting-rules-followed), [knowing who is there](../../../problems.md#knowing-who-is-there) | Honoured by bots, by promise (22 signatories on the Commission list;[^gpai-signatories] compliance not measured[^compliance-not-found]) | Providers of general-purpose AI models |
| [Crawler operator policies](crawler-operator-policies.md) | [Setting the rules](../../../problems.md#setting-the-rules), getting rules followed | Honoured by bots, by their own word (robots.txt only) | OpenAI, Anthropic, Google, Apple, Meta, Perplexity, Common Crawl, Microsoft, Amazon, Mistral |

## Analysis
- **Who uses it.** Operators chose to sign or to publish. Hosts did not need to do anything. The Code is voluntary;[^gpai-signatories] the legal duty behind it is in [AI Act](../../../context/ai-act.md).
- **Do bots honour it?** On paper, robots.txt only. The Code adds "other appropriate machine-readable protocols" but names none.[^gpai-1-3] Every operator page read names robots.txt user agents as the main machine-readable control,[^openai-bots][^anthropic-bots][^google-crawlers][^meta-crawlers][^perplexity-bots][^cc-faq][^mistral] with page-level tags at Apple,[^apple] Amazon[^amazonbot] and Bing.[^bing] None names RSL, aipref, Content-Signal or TDMRep (checked 2026-10-22).[^signals-not-found] The one study found shows that AI crawlers follow robots.txt inconsistently.[^arxiv-robots]
- **Does it work?** No evidence yet either way for signatories.[^works-not-found]
- **Incentives.** Operators gain a way to show compliance. Hosts gain a complaint route. Neither side has a check. This is a judgement, not a measurement.
- **Missing.** The Commission's list of opt-out protocols, which would tell hosts what signatories must read.[^list-not-found] Standalone copyright-policy pages from several signatories (Microsoft, Mistral, Aleph Alpha, Amazon, IBM).[^policy-pages-not-found]

## For the gateway
Bots first meet the gateway through the robots.txt `License:` line ([doc 09](../../../../gateway/09-target-architecture.md)). Signatories have promised to read robots.txt, so that is the one place a promise and the gateway meet. Whether an operator signed is a fact the gateway can ask for at check-in; no credential exists for it ([bot verification](../../technical/bot-verification/README.md)).

## Further reading
- [The AI User-Agent Landscape in 2026: A Complete Reference](https://nohacks.co/blog/ai-user-agents-landscape-2026)
- [Known Agents (formerly Dark Visitors)](https://darkvisitors.com/)

[^gpai-signatories]: [The General-Purpose AI Code of Practice (European Commission)](https://digital-strategy.ec.europa.eu/en/policies/contents-code-gpai). Primary. Checked 2026-10-22.
[^gpai-1-3]: [GPAI Code of Practice, copyright chapter, Measure 1.3](https://ec.europa.eu/newsroom/dae/redirection/document/118115). Primary. Checked 2026-10-06, not rechecked.
[^openai-bots]: [OpenAI crawlers](https://developers.openai.com/api/docs/bots). Primary. Checked 2026-10-22.
[^anthropic-bots]: [Does Anthropic crawl data from the web (Anthropic support, 7 Apr 2026)](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler). Primary. Checked 2026-10-22.
[^google-crawlers]: [Google common crawlers (Google, updated 15 Oct 2026)](https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers). Primary. Checked 2026-10-22.
[^apple]: [Applebot-Extended (Apple, 4 Sep 2026)](https://support.apple.com/en-us/119829). Primary. Checked 2026-10-22.
[^meta-crawlers]: [Meta web crawlers](https://developers.facebook.com/docs/sharing/webmasters/web-crawlers). Primary. Checked 2026-10-22.
[^perplexity-bots]: [Perplexity bots](https://docs.perplexity.ai/guides/bots). Primary. Checked 2026-10-22.
[^cc-faq]: [Common Crawl FAQ](https://commoncrawl.org/faq). Primary. Checked 2026-10-22.
[^amazonbot]: [Amazonbot (Amazon)](https://developer.amazon.com/amazonbot). Primary. Checked 2026-10-22.
[^mistral]: [Mistral crawlers](https://docs.mistral.ai/robots). Primary. Checked 2026-10-22.
[^bing]: [New options for webmasters to control usage of their content in Bing Chat (Bing, Sep 2023)](https://blogs.bing.com/webmaster/september-2023/Announcing-new-options-for-webmasters-to-control-usage-of-their-content-in-Bing-Chat). Primary. Not opened; known from a search summary, 2026-10-22.
[^arxiv-robots]: [Scrapers selectively respect robots.txt directives (arXiv:2505.21733)](https://arxiv.org/abs/2505.21733). Study. Checked 2026-10-06, not rechecked.
[^compliance-not-found]: Not found. Searched 2026-10-22. Recorded in [GPAI Code of Practice, copyright chapter](gpai-code-of-practice.md).
[^works-not-found]: Not found. Searched 2026-10-22. Recorded in [GPAI Code of Practice, copyright chapter](gpai-code-of-practice.md).
[^list-not-found]: Not found. Searched 2026-10-22. Recorded in [GPAI Code of Practice, copyright chapter](gpai-code-of-practice.md).
[^policy-pages-not-found]: Not found. Searched 2026-10-22. Recorded in [GPAI Code of Practice, copyright chapter](gpai-code-of-practice.md).
[^signals-not-found]: Not found. Searched 2026-10-22. Recorded in [Crawler operator policies](crawler-operator-policies.md).
