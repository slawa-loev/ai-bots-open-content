---
summary: "The public pages in which bot operators say which signals their crawlers follow."
control: needs-bots
effort: add-header
step: followed-by-bots
effect: untested
acts_on: [polite]
openness: {}
outcomes: []
side_effects: low
---
# Crawler operator policies

Family: [Codes of conduct](README.md) · Last checked: 2026-12-01

## What it is
The public pages in which bot operators say which signals their crawlers honour. They are the nearest thing to a code of conduct that each operator writes for itself. Desk research on 2026-10-06, rechecked on 2026-10-22 and 2026-12-01, asked: beyond robots.txt, does any major AI crawler operator say that it reads RSL, aipref `Content-Usage`, Cloudflare `Content-Signal` or W3C TDMRep? Only one was found: Anthropic's aipref-based training signal, in the table below ([U13](../../../claims.md)). This is what was found, not proof that no crawler reads them. A crawler could read a signal without saying so.

| Operator | What its page says (checked 2026-10-22; Anthropic 2026-12-01) | Source |
|----------|--------------------|--------|
| OpenAI | Lists OAI-SearchBot, OAI-AdsBot, GPTBot and ChatGPT-User. GPTBot and OAI-SearchBot are set separately through robots.txt. For ChatGPT-User: "Because these actions are initiated by a user, robots.txt rules may not apply." No other signal named. No date on the page | OpenAI bots[^openai-bots] |
| Anthropic | ClaudeBot, Claude-User and Claude-SearchBot, controlled through robots.txt, with crawl-delay supported. Source IPs are published. Reported by Anthropic: since 30 Oct 2026 it recognises a "no AI training" signal that follows an aipref draft, set in robots.txt as a group for `__usage_ai-training` (syntax in draft-kelley-aipref-training-preference-signal-00[^aipref-kelley]). It is the first operator commitment found. Whether it is honoured consistently is untested and can be tested with access logs ([U62](../../../claims.md)). Page dated 7 Apr 2026 | Anthropic support page[^anthropic-bots] |
| Google | `Google-Extended` is "a standalone product token" for training future Gemini models and grounding in Gemini Apps and Vertex AI, controlled through robots.txt. It does not affect Search. No other signal named. Page updated 15 Oct 2026 | Google common crawlers[^google-crawlers] |
| Apple | `Applebot-Extended` through robots.txt opts out of training Apple's foundation models. Also honours `nosnippet`, `X-Robots-Tag: applebot: ...` and the JSON-LD `isAccessibleForFree` flag for paywalled pages. Page published 4 Sep 2026 | Apple[^apple] |
| Meta | Five crawlers, robots.txt preferred over "non-standard formats like NoAI tags". Meta-ExternalAgent crawls to train models or index content. Meta-ExternalFetcher and FacebookExternalHit "may bypass robots.txt". No date | Meta web crawlers[^meta-crawlers] |
| Perplexity | PerplexityBot (search, "not used to crawl content for AI foundation models") and Perplexity-User, which "generally ignores robots.txt rules" because a user requested the fetch. IP ranges published. No date | Perplexity bots[^perplexity-bots], Perplexity blog[^perplexity-reply] |
| Common Crawl | CCBot checks robots.txt first and obeys Crawl-delay. Its FAQ names no other signal. A February 2024 post names TDMRep, ai.txt, C2PA and DONOTTRAIN: "we do not currently have a technical implementation for detecting many of these initiatives [...] it is one of our top priorities". No later update found. Opting out only affects future crawls | Common Crawl FAQ[^cc-faq], blog[^commoncrawl-optout] |
| Microsoft (Bing) | Uses page-level tags rather than robots.txt: `noarchive` and `nocache` (as meta tag or `X-Robots-Tag`) govern whether content is used to train Microsoft's generative models and in Copilot answers. Unverified: Bing's help page could not be opened; this is from search summaries of Bing's September 2023 blog post and its guidelines | Bing blog, Sep 2023[^bing] |
| Amazon | Amazonbot honours robots.txt (cached up to 30 days), `noindex`, `noarchive`, `none`, `nofollow`; no crawl-delay. Its content "may be used to train Amazon AI models". Amzn-SearchBot and Amzn-User do not crawl for training; Amzn-User "may not follow all robots.txt directives". No date | Amazonbot[^amazonbot] |
| Mistral | MistralAI-Training (dataset building, can be disallowed in robots.txt), MistralAI-Index (search, not used for training) and MistralAI-User (user-triggered). The page does not say whether robots.txt applies to the last two. IP lists for two of them. No date | Mistral crawlers[^mistral] |
| ByteDance | Not found: no ByteDance page for Bytespider located. Third-party sites say it follows robots.txt; a 2026 TollBit study, as reported by PPC Land, found Bytespider reached disallowed pages on close to half of the European sites that named it. Unverified | PPC Land[^ppcland-bytespider] |

Others in the same check:

- **Cloudflare** says of its own Content Signals Policy that "some companies might simply ignore them", and recommends WAF rules and bot management alongside it (Content Signals Policy[^cf-signals]).
- **RSL's home page** names CDNs and publishers as partners (Akamai, Cloudflare, Fastly, Creative Commons, Reddit, Yahoo, Ziff Davis and others). No AI company is named as reading RSL or calling a licence server (rechecked 2026-10-22; RSL[^rsl-home]).
- **IETF aipref** is still a draft. Staff of large AI companies help write it. That is not a claim that their crawlers honour it (draft-ietf-aipref-attach-04[^aipref-attach-04]).
- **A study**, arXiv:2505.21733[^arxiv-robots], finds that AI crawlers follow robots.txt inconsistently. No study that measures crawler uptake was found of RSL, aipref, Content-Signal or TDMRep.

## Problems it addresses
- [Setting the rules](../../../problems.md#setting-the-rules): shows which of a host's signals a bot says it reads.
- [Getting rules followed](../../../problems.md#getting-rules-followed).

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Each operator documents its own crawlers | Table above |
| Built | Not applicable | |
| Used by hosts | Yes, by choice. Hosts block or allow operators by robots.txt name. Not measured here | |
| Followed by bots | Yes, they say so. Operators say robots.txt (and, for Apple, Amazon and Bing, some page-level tags). Anthropic reports that it recognises an aipref-based "no AI training" signal (since 30 Oct 2026; untested, [U62](../../../claims.md)). None says it reads RSL, Content-Signal or TDMRep. Common Crawl says it cannot yet detect TDMRep and similar. Measured behaviour: inconsistent | arXiv:2505.21733[^arxiv-robots] |

## Effect

**Untested.** Not found beyond the study, which finds that AI crawlers follow robots.txt inconsistently.[^arxiv-robots]

Acts on: polite bots. An operator that publishes a policy says who its crawlers are and which rules they follow.

Openness: none. A policy says who an operator's crawlers are and which rules they follow, and it limits nothing itself.

## Incentives
- **Hosts:** a clear name per purpose lets them block training and allow search.
- **Bot operators:** a published policy answers hosts and the [GPAI Code](gpai-code-of-practice.md) requires one from signatories.

## Limits and side effects
- Operators disagree on whether fetches for one user fall under robots.txt.
- Gap: no standalone copyright-policy pages were found for Microsoft, Mistral, Aleph Alpha, Amazon or IBM (the Mistral and Amazon crawler pages above are not copyright policies), which Measure 1.3(4) asks signatories to publish (Measure 1.3[^gpai-1-3]). The only direct evidence of reading a signal would come from logs: a host with an RSL file and a `License:` line, watching which crawlers fetch the file or call `/token`.

## Related
- [GPAI Code of Practice](gpai-code-of-practice.md).
- [Usage signals](../../technical/usage-signals/README.md) and [bot verification](../../technical/bot-verification/README.md): the crawler names and how a site can check them.

[^openai-bots]: [OpenAI crawlers](https://developers.openai.com/api/docs/bots). Primary. Checked 2026-10-22.
[^aipref-kelley]: [draft-kelley-aipref-training-preference-signal-00](https://www.ietf.org/archive/id/draft-kelley-aipref-training-preference-signal-00.html). Primary. Checked 2026-12-01.
[^anthropic-bots]: [Does Anthropic crawl data from the web (Anthropic support)](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler). Primary. Checked 2026-12-01.
[^google-crawlers]: [Google common crawlers](https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers). Primary. Checked 2026-10-22.
[^apple]: [Applebot-Extended (Apple)](https://support.apple.com/en-us/119829). Primary. Checked 2026-10-22.
[^meta-crawlers]: [Meta web crawlers](https://developers.facebook.com/docs/sharing/webmasters/web-crawlers). Primary. Checked 2026-10-22.
[^perplexity-bots]: [Perplexity bots](https://docs.perplexity.ai/guides/bots). Primary. Checked 2026-10-22.
[^perplexity-reply]: [Agents or bots? (Perplexity blog)](https://hub-prod.perplexity.ai/hub/blog/agents-or-bots-making-sense-of-ai-on-the-open-web). Primary. Checked 2026-10-02, not rechecked.
[^cc-faq]: [Common Crawl FAQ](https://commoncrawl.org/faq). Primary. Checked 2026-10-22.
[^commoncrawl-optout]: [Balancing discovery and privacy: opt-out protocols (Common Crawl, 13 Feb 2024)](https://commoncrawl.org/blog/balancing-discovery-and-privacy-a-look-into-opt-out-protocols). Primary. Checked 2026-10-06, not rechecked.
[^bing]: [New options for webmasters to control usage of their content in Bing Chat (Bing, Sep 2023)](https://blogs.bing.com/webmaster/september-2023/Announcing-new-options-for-webmasters-to-control-usage-of-their-content-in-Bing-Chat). Primary. Not opened; known from a search summary, 2026-10-22.
[^amazonbot]: [Amazonbot (Amazon)](https://developer.amazon.com/amazonbot). Primary. Checked 2026-10-22.
[^mistral]: [Mistral crawlers](https://docs.mistral.ai/robots). Primary. Checked 2026-10-22.
[^ppcland-bytespider]: [Bytespider (PPC Land)](https://ppc.land/bytespider/). Secondary. Known from a search summary, 2026-10-22.
[^cf-signals]: [Content Signals Policy (Cloudflare, 24 Sep 2025)](https://blog.cloudflare.com/content-signals-policy/). Primary. Checked 2026-10-06, not rechecked.
[^rsl-home]: [RSL home page](https://rslstandard.org/). Primary. Checked 2026-10-06, not rechecked.
[^aipref-attach-04]: [draft-ietf-aipref-attach-04](https://datatracker.ietf.org/doc/html/draft-ietf-aipref-attach-04). Primary. Checked 2026-10-06, not rechecked.
[^arxiv-robots]: [Scrapers selectively respect robots.txt directives (arXiv:2505.21733)](https://arxiv.org/abs/2505.21733). Study. Checked 2026-10-06, not rechecked.
[^gpai-1-3]: [GPAI Code of Practice, copyright chapter, Measure 1.3](https://ec.europa.eu/newsroom/dae/redirection/document/118115). Primary. Checked 2026-10-06.
