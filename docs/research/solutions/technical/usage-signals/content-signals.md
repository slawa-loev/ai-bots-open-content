---
summary: A Content-Signal line in robots.txt, introduced by Cloudflare, that states whether a bot may use the content for search, as AI input or for AI training.
control: needs-bots
effort: add-header
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {rights: restricts}
outcomes: [vendor-rules]
side_effects: low
---
# Cloudflare Content Signals

Family: [Usage signals](README.md) · Last checked: 2026-12-01
Also in: [Blocking and throttling](../blocking-and-throttling/README.md) (Cloudflare's other bot controls)

## What it is

A `Content-Signal` line in robots.txt, announced by Cloudflare on 24 September 2025[^cf-signals] (the post was last modified 15 Jul 2026). It has three usages and no conditions.

```text
Content-Signal: search=yes, ai-input=yes, ai-train=no
```

The three usages, as Cloudflare defines them:

- `search`: "building a search index and providing search results", with links and short excerpts, not AI summaries.
- `ai-input`: "inputting content into one or more AI models", for example retrieval or grounding.
- `ai-train`: "training or fine-tuning AI models".

Only the site-wide form is documented. The policy text[^cf-signals] says the signals are express reservations of rights under Art. 4 of Directive 2019/790 (DSM).

## Problems it addresses

- [Setting the rules](../../../problems.md#setting-the-rules).

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes, by Cloudflare. A vendor policy, not a standard body. | Cloudflare, Content Signals Policy[^cf-signals] |
| Built | Yes. A dashboard setting. Plain text in robots.txt. | Cloudflare announcement[^cf-announcement] |
| Used by hosts | Yes, by vendor default. Cloudflare says over 3.8 million domains use its managed robots.txt, for which it serves `Content-Signal: search=yes, ai-train=no` and no `ai-input` value (count given at the announcement; no newer figure found). That is a vendor default, not a choice by each host. No independent measurement of what share of all sites publish the line was found. On the Dutch repositories checked, none sent it ([The Netherlands](../../../landscape/netherlands.md)). | Announcement[^cf-announcement] |
| Followed by bots | Not found. No crawler operator was found that says it reads it. Cloudflare itself says "Some companies might simply ignore them", calls the signals preferences and not technical countermeasures, and recommends WAF rules and bot management next to it. Google's John Mueller said in a reply on Reddit (r/TechSEO), read via Search Engine Roundtable, 6 Jul 2026[^ser-content-signals], not on Reddit itself, that the directive has "no effects whatsoever for any crawler or LLM" (secondary report of an informal reply, not an official Google statement; [U56](../../../claims.md)). Common Crawl says it has no technical implementation for detecting many opt-out initiatives. | Cloudflare policy[^cf-signals], Common Crawl, 13 Feb 2024[^commoncrawl-optout] (it does not name Content Signals, which came later), Search Engine Roundtable[^sert] |

## Effect

**Untested.** No source shows an effect.

Acts on: polite bots, if their operators choose to follow the line. No crawler operator was found that says it reads the line, and Cloudflare itself says "Some companies might simply ignore them".

Openness: restricts rights. It states in a line which uses of the content the owner allows. The server still answers as before.

## Incentives

- **Hosts:** it is on by default if they use Cloudflare's managed robots.txt, and it is a line of text. It tells the host's wishes to a reader who may not exist. Cloudflare gains from hosts seeing it as a step towards its blocking and paid-access products.
- **Bot operators:** no reason found to read it beyond goodwill. The [GPAI Code of Practice](../../rules-and-norms/codes-of-conduct/gpai-code-of-practice.md) names no such protocol.

## Limits and side effects

- Three usages, no conditions.
- A default set by a CDN means the host may not know what the file says in its name.
- Only the site-wide form is documented.

## Related

- [aipref](aipref.md) has overlapping categories (`train-ai`, `ai-use`, `search`). [RSL](rsl-terms.md) has matching usage types (`search`, `ai-input`, `ai-train`).
- [robots.txt](robots-txt.md) is the file it lives in.
- Cloudflare's paid-access and blocking products are in [paid access](../../agreements/paid-access/README.md) and [blocking and throttling](../blocking-and-throttling/README.md).

## Further reading

None.

[^cf-signals]: [Cloudflare, Content Signals Policy, 24 Sep 2025](https://blog.cloudflare.com/content-signals-policy/). Primary. Checked 2026-10-22.
[^cf-announcement]: [Cloudflare gives creators new tool to control use of their content (announcement)](https://www.businesswire.com/news/home/20250924718008/en/Cloudflare-Gives-Creators-New-Tool-to-Control-Use-of-Their-Content). Primary. Checked 2026-10-03, not rechecked.
[^ser-content-signals]: [Search Engine Roundtable, Google on Cloudflare content signals, 6 Jul 2026](https://www.seroundtable.com/google-cloudflare-content-signals-41631.html). Secondary. Checked 2026-12-01.
[^commoncrawl-optout]: [Common Crawl, Balancing discovery and privacy, 13 Feb 2024](https://commoncrawl.org/blog/balancing-discovery-and-privacy-a-look-into-opt-out-protocols). Primary. Checked 2026-10-22.
[^sert]: [Google on Cloudflare content signals (Search Engine Roundtable, 6 Jul 2026)](https://seroundtable.com/google-cloudflare-content-signals-41631.html). Secondary. Checked 2026-10-22.
