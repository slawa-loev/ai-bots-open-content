---
summary: A set of community conventions with no standards body behind them (ai.txt, llms.txt, noai tags, Bing meta tags, opt-out registries) that state wishes about AI use of the content.
control: needs-bots
effort: add-header
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {rights: restricts}
outcomes: []
side_effects: low
---
# Minor conventions: ai.txt, llms.txt, noai tags and opt-out registries

Family: [Usage signals](README.md) · Last checked: 2026-10-22
Also in: none

## What it is

Community conventions with no standard body behind them.

| Convention | What it is | Note |
|------------|-----------|------|
| `ai.txt` (Spawning) | A robots.txt-style training opt-out per file type | Community convention only (ContextBolt[^contextbolt]) |
| `llms.txt` | A Markdown index that tells an LLM what to read when answering | Not an opt-out. No major lab has committed to reading it (f9xr, Sep 2026[^f9xr]). |
| `noai`, `noimageai`, `X-Robots-Tag: noai` | A meta tag and header from DeviantArt (Nov 2022) | Support varies by crawler (DeviantArt[^deviantart], Hacker News thread[^hn-do-not-train]) |
| Bing `NOARCHIVE` and `NOCACHE` meta tags | Bing's own tags (Sep 2023). `NOARCHIVE`: content is excluded from Bing Chat answers and not used to train Microsoft's generative AI foundation models. `NOCACHE`: only URL, title and snippet may be used. | Bing Webmaster Blog, Sep 2023[^bing-noarchive]. The post does not mention `X-Robots-Tag`. A 2026 rewrite of the guidelines is only known from secondary reports (unverified). |
| ISCC and DECORAIT | Content fingerprints, and a decentralised opt-in/out registry for AI training | Fragmented. No registry at scale was found (DECORAIT, arXiv:2309.14400[^decorait]). |

## Problems it addresses

- [Setting the rules](../../../problems.md#setting-the-rules), for image and creative sites in particular.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | A convention only. DECORAIT is a research paper. | Sources above |
| Built | Files and tags need no tooling. DECORAIT: a prototype in a paper. | arXiv:2309.14400[^decorait] |
| Used by hosts | Yes. DeviantArt applied `noai` to all deviations. Across about 1.4 million hosts in Common Crawl (November and December 2023), 82 carried `noai`, `noimageai` or `noml` meta tags (Dinzinger et al., 2024[^dinzinger]). | DeviantArt[^deviantart] |
| Followed by bots | Not found. `noai`: support varies by crawler. `llms.txt`: no major lab committed. The others: not yet researched. | Sources above |

## Effect

**Untested.** No source shows an effect.

Acts on: polite bots, if their operators choose to follow a convention. Support for `noai` varies by crawler, so some bots that say who they are may follow it. For the other conventions no bot was found that reads them.

Openness: restricts rights. Conventions such as `noai` state a reservation on use of the content. The server still answers as before.

## Incentives

- **Hosts:** cheap to add. Little reason to expect effect.
- **Bot operators:** no obligation. The GPAI Code of Practice names no such convention.

## Limits and side effects

- No conditions, no authentication, no legal weight.
- `llms.txt` is the odd one out: it helps an agent find good content. At most it can point agents to good channels.

## Related

- [robots.txt](robots-txt.md), [aipref](aipref.md): the signals that big operators do name.
- [Embedded signals](embedded-signals.md): IPTC and C2PA.

## Further reading

None.

[^contextbolt]: [ai.txt Is Not llms.txt, ContextBolt](https://contextbolt.com/blog/ai-txt/). Secondary. Checked 2026-10-02.
[^f9xr]: [llms.txt and ai.txt in 2026: Do They Really Work? f9xr](https://f9xr.org/articles/2026/09/08/llms-txt-ai-txt-do-they-work-2026.html). Secondary. Checked 2026-10-02.
[^deviantart]: [All Deviations Are Opted Out of AI Datasets, DeviantArt](https://www.deviantart.com/team/journal/UPDATE-All-Deviations-Are-Opted-Out-of-AI-Datasets-934500371). Primary. Checked 2026-10-02.
[^hn-do-not-train]: ["Do Not Train" Meta Tags: The Robots.txt of AI, Hacker News](https://news.ycombinator.com/item?id=43789634). Secondary. Checked 2026-10-02.
[^bing-noarchive]: [Bing Webmaster Blog, Announcing new options to control usage of content in Bing Chat, Sep 2023](https://blogs.Bing.com/webmaster/september-2023/Announcing-new-options-for-webmasters-to-control-usage-of-their-content-in-Bing-Chat). Primary. Checked 2026-10-22.
[^decorait]: [DECORAIT, arXiv:2309.14400](https://arxiv.org/pdf/2309.14400). Study. Checked 2026-10-02.
[^dinzinger]: [A Survey of Web Content Control for Generative AI (Dinzinger, Heß, Granitzer, arXiv:2404.02309)](https://arxiv.org/html/2404.02309v1). Study. Checked 2026-10-22.
