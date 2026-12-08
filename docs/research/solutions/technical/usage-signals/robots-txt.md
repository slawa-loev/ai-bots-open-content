---
summary: The robots.txt file of RFC 9309, in which a host lists the crawlers, by user agent name, that may fetch which paths.
control: needs-bots
effort: add-header
step: followed-by-bots
effect: stated
acts_on: [polite]
openness: {rights: restricts}
outcomes: []
side_effects: low
---
# robots.txt and AI crawler names

Family: [Usage signals](README.md) · Last checked: 2026-10-22
Also in: [Blocking and throttling](../blocking-and-throttling/README.md) (the same file as a blocking tool); [Bot verification](../bot-verification/README.md) (a crawler name is a claim)

## What it is

RFC 9309[^rfc9309] (September 2022) turned the 1994 robots.txt practice into a standard. A site lists `Allow` and `Disallow` rules per `User-agent`. The file is voluntary and has no authentication.

AI operators now publish one crawler name per purpose. A site can block training and still allow search.

| Operator | Training | Search or answers | Fetch for one user |
|----------|----------|-------------------|--------------------|
| OpenAI[^openai-bots] | `GPTBot` | `OAI-SearchBot` | `ChatGPT-User` |
| Anthropic[^anthropic-bots] | `ClaudeBot` | `Claude-SearchBot` | `Claude-User` |
| Google[^google-crawlers] | `Google-Extended` (a token for Gemini training; no effect on search or AI Overviews) | `Googlebot` | none |
| Apple[^apple] | `Applebot-Extended` | `Applebot` | none |
| Meta[^meta-crawlers] | `Meta-ExternalAgent` ("training foundation AI models") | none named | `Meta-ExternalFetcher` |
| Perplexity[^perplexity-bots] | none named | `PerplexityBot` (mass crawl) | `Perplexity-User` (the page says PerplexityBot "is not used to crawl content for AI foundation models") |
| Common Crawl | `CCBot` (feeds many third-party training sets) | none | none |

```text
User-agent: GPTBot
Disallow: /

User-agent: ClaudeBot
Allow: /open-access/
Disallow: /

User-agent: Claude-User
Allow: /
```

Google's page[^google-crawlers] calls `Google-Extended` "a standalone product token" that controls whether content "may be used for training future generations of Gemini models". The old `/google-extended` page now returns 404.

## Problems it addresses

- [Setting the rules](../../../problems.md#setting-the-rules): the only signal every operator names.
- [Load](../../../problems.md#load) and [Getting rules followed](../../../problems.md#getting-rules-followed): only for crawlers that read it.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes. RFC 9309. | RFC 9309[^rfc9309]. RFC 9309 section 2.4 says not to use a cached copy for more than 24 hours. |
| Built | Yes. Every crawler and web server handles it. Generators write AI rules. | RunCloud[^runcloud], DataImpulse[^dataimpulse] |
| Used by hosts | Yes, by choice and by vendor default. Widely: chosen by hosts, and written by vendor tools. A Cloudflare network analysis[^technologychecker] (September 2026 update, secondary) is titled "Publishers Now Block Training Bots and Allow Answering Bots". Its numbers were not read. Dutch repositories: [The Netherlands](../../../landscape/netherlands.md). | Consent in Crisis[^consent-crisis] (2023 to 2024): 5%+ of all C4 tokens and 28%+ of the most actively maintained, critical sources became fully restricted. The abstract does not say these two figures come from robots.txt alone, so they are not attributed to it. An older "more than 25%" figure has no source that could be confirmed and is dropped. |
| Followed by bots | Yes, they say so. Partly measured. Every crawler page read for this research (OpenAI, Anthropic, Google, Meta, Apple, Perplexity) names robots.txt user agents as the control. The [GPAI Code of Practice](../../rules-and-norms/codes-of-conduct/gpai-code-of-practice.md) commits signatories to follow RFC 9309. Common Crawl[^cc-about] respects it, but an opt-out only affects future crawls. | arXiv:2505.21733[^arxiv-robots]: AI crawlers follow robots.txt inconsistently. |

## Effect

**Stated.** It stops the crawlers that read it and does not stop the others.

Acts on: polite bots, if their operators choose to follow it. Every crawler page read for this research names robots.txt user agents as the control, so the bots that say who they are and follow the rules are the ones it changes.

Openness: restricts rights. The file states which crawlers the owner allows to use the content. It asks crawlers that read it to stay away from paths, but the server still answers every request. Availability and service stay as they are.

## Incentives

- **Hosts:** it costs nothing, every host can edit it, and the AI names are published. A host does not need to know who the bot is.
- **Bot operators:** the [GPAI Code of Practice](../../rules-and-norms/codes-of-conduct/gpai-code-of-practice.md) commits signatories to follow it, and it is the baseline in talks about the EU opt-out under DSM Art. 4. A crawler that wants the content anyway gains by ignoring it, and nothing in the file stops that.

## Limits and side effects

- Anyone can send any user-agent string. Cloudflare said[^cf-perplexity] in August 2025 that Perplexity used a generic browser string after being blocked. Perplexity disputed this[^perplexity-reply]. A crawler name is a claim until the bot proves who it is: see [bot verification](../bot-verification/README.md).
- It has no conditions. "Train, but only for non-commercial research" cannot be said. [aipref](aipref.md) adds usage categories, but also no conditions.
- New crawlers appear faster than sites update their files.
- Operators disagree on whether fetches for one user fall under robots.txt. OpenAI[^openai-bots] says that because these actions are user-initiated, "robots.txt rules may not apply" to `ChatGPT-User`. Perplexity[^perplexity-bots] says `Perplexity-User` "generally ignores robots.txt rules". Anthropic[^anthropic-bots] says `Claude-User` respects it. Meta[^meta-crawlers] says `Meta-ExternalFetcher` "may bypass robots.txt" for fetches a user asked for.
- A blocking rule hits legitimate crawlers too. News publishers limit the Internet Archive's crawlers over concern that AI companies take their content from the Archive (Nieman Lab, January 2026[^nieman-news]). By May 2026 more than 340 local news outlets did so (Nieman Lab[^nieman-ia]).
- Sites' terms of service and robots.txt often contradict each other, and 45% of C4 is restricted by terms of service (Consent in Crisis[^consent-crisis]).
- The EUIPO Executive Briefing, 2025[^euipo] (pp. 7-8) reports "a prevailing consensus amongst stakeholders that it is not optimal as a TDM opt-out mechanism and serves more as a temporary solution", mainly because of limited granularity and use-specificity, the need for intermediation by website managers, unenforceability and voluntary disclosure of scraper identities.
- No retroactive effect.
- GLAM-E Lab (June 2025) found over 90% of surveyed heritage institutions saw aggressive bot traffic and no sign that licences changed bot behaviour.[^glame]

## Related

- [aipref](aipref.md) and [Content Signals](content-signals.md) put usage categories into the same file.
- [RSL](rsl-terms.md) adds a `License:` line to it.
- [Blocking and throttling](../blocking-and-throttling/README.md): rules at the edge, for bots that do not read the file.
- [Bot verification](../bot-verification/README.md): proving the name.

## Further reading

- [Google-Extended vs Googlebot: The 2026 Difference](https://aicrawlercheck.com/blog/google-extended-vs-googlebot). Secondary.
- [Google allows sites to opt out of training its LLMs](https://coywolf.com/news/seo/google-announces-method-for-sites-to-opt-out-of-llm-training/). Secondary.
- [RFC 9309 status and mechanics, AgentGrade](https://agentgrade.com/standards/rfc-9309). Secondary.
- [Known Agents (formerly Dark Visitors)](https://darkvisitors.com/): one vendor's bot registry with generated robots.txt rules.

[^rfc9309]: [RFC 9309, Robots Exclusion Protocol](https://www.rfc-editor.org/rfc/rfc9309). Primary. Checked 2026-10-02.
[^openai-bots]: [OpenAI crawlers](https://developers.openai.com/api/docs/bots). Primary. Checked 2026-10-22.
[^anthropic-bots]: [Anthropic: does Anthropic crawl data from the web](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler). Primary. Checked 2026-10-06.
[^google-crawlers]: [Google common crawlers](https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers). Primary. Checked 2026-10-06 (page last updated 14 Jul 2026).
[^apple]: [Apple: Applebot](https://support.apple.com/en-us/119829). Primary. Checked 2026-10-06.
[^meta-crawlers]: [Meta web crawlers](https://developers.facebook.com/docs/sharing/webmasters/web-crawlers). Primary. Checked 2026-10-06.
[^perplexity-bots]: [Perplexity bots](https://docs.perplexity.ai/guides/bots). Primary. Checked 2026-10-22.
[^runcloud]: [How to Block AI Crawlers, RunCloud](https://runcloud.io/blog/block-ai-crawlers). Secondary. Checked 2026-10-02.
[^dataimpulse]: [Robots.txt & AI Crawlers in 2026, DataImpulse](https://dataimpulse.com/blog/robots-txt-ai-crawlers/). Secondary. Checked 2026-10-02.
[^technologychecker]: [We Analyzed robots.txt Across Cloudflare's Network (September 2026 update)](https://technologychecker.io/blog/robots-txt-ai-crawlers-blocking-report). Secondary. Checked 2026-10-02.
[^consent-crisis]: [Consent in Crisis, arXiv:2407.14933](https://arxiv.org/abs/2407.14933). Study. Checked 2026-10-22 (abstract).
[^cc-about]: [Common Crawl: About](https://commoncrawl.org/about). Primary. Checked 2026-10-02.
[^arxiv-robots]: [Scrapers selectively respect robots.txt directives, arXiv:2505.21733](https://arxiv.org/abs/2505.21733). Study. Checked 2026-10-02.
[^glame]: [Are AI Bots Knocking Cultural Heritage Offline? GLAM-E Lab, June 2025](https://www.glamelab.org/files/Are_AI_Bots_Knocking_Cultural_Heritage_Offline.pdf). Study. Checked 2026-10-02.
[^cf-perplexity]: [Cloudflare: Perplexity is using stealth, undeclared crawlers](https://blog.cloudflare.com/perplexity-is-using-stealth-undeclared-crawlers-to-evade-website-no-crawl-directives/). Primary (the accuser). Checked 2026-10-02.
[^perplexity-reply]: [Perplexity: Agents or bots?](https://hub-prod.perplexity.ai/hub/blog/agents-or-bots-making-sense-of-ai-on-the-open-web). Primary (the accused). Checked 2026-10-02.
[^nieman-news]: [News publishers limit Internet Archive access, Nieman Lab](https://www.niemanlab.org/2026/01/news-publishers-limit-internet-archive-access-due-to-ai-scraping-concerns/). Secondary. Checked 2026-10-02 (returned 403 on 2026-10-22).
[^nieman-ia]: [More than 340 local news outlets are limiting the Internet Archive's access, Nieman Lab, 20 May 2026](https://www.niemanlab.org/2026/05/more-than-340-local-news-outlets-are-limiting-the-internet-archives-access-to-their-journalism/). Secondary. Checked 2026-10-22.
[^euipo]: [EUIPO, Development of Generative AI from a Copyright Perspective, Executive Briefing, 2025](https://mk.gov.cz/doc/cms_library/2025_genai_from_copyright_perspective_executive_brief_en-20582.pdf). Study. Checked 2026-10-22.
