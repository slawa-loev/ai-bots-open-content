---
summary: Two IETF drafts that define a Content-Usage rule, for robots.txt or an HTTP header, which states whether AI training, AI input and search may use the content.
control: needs-bots
effort: add-header
step: specified
effect: untested
acts_on: [polite]
openness: {rights: restricts}
outcomes: [legal-rules]
side_effects: low
---
# IETF aipref (Content-Usage)

Family: [Usage signals](README.md) · Last checked: 2026-10-22
Also in: none

## What it is

Two Internet-Drafts from the IETF AI Preferences working group, both Standards Track. The vocab draft[^aipref-vocab] is `-08` (14 September 2026, valid until 18 March 2027). For the attach draft the Datatracker page[^aipref-attach] showed `-05` (19 August 2026, valid until 20 February 2027) while the editor's copy[^aipref-attach-editors] is dated 14 September 2026. A third-party tracker[^lumar-aipref] also dates attach `-05` to 2026-08-18, so `-05` is probably the newest, but this was not confirmed.

- `draft-ietf-aipref-vocab`[^aipref-vocab] defines the categories. Authors: P. Keller (Open Future) and M. Thomson (Mozilla, editor). Its text says its contents do not reflect WG consensus.
- `draft-ietf-aipref-attach`[^aipref-attach-editors] carries them in a `Content-Usage` rule in robots.txt or in an HTTP header. It updates RFC 9309. Authors: G. Illyes (Google) and M. Thomson. The value syntax is an HTTP structured-field dictionary (RFC 9651).

Categories:

- `train-ai`: use the content to change a generative model's learned parameters.
- `ai-use`: use the content as input to a generative model when the user did not supply it (grounding, retrieval).
- `search`: uses that send users back to the source with attribution.

Values are `y` or `n`. Unstated means unknown.

```text
User-Agent: *
Allow: /
Content-Usage: train-ai=n
Content-Usage: /ai-ok/ train-ai=y
```

```http
HTTP/1.1 200 OK
Content-Usage: train-ai=n
```

## Problems it addresses

- [Setting the rules](../../../problems.md#setting-the-rules): a shared vocabulary that splits training from retrieval and search.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Draft, not yet an RFC. The vocab draft says its contents do not reflect WG consensus. The WG milestone for sending the attach draft to the IESG was August 2026. | attach draft[^aipref-attach-editors], vocab draft[^aipref-vocab], WG page[^aipref-wg] |
| Built | No crawler-side parser was found. Generator tools and CDN interest are unverified: the only source (a secondary directory) was not rechecked. | datalicenses.org[^datalicenses-aipref] |
| Used by hosts | Not found. Searched 2026-10-22. No crawl-based count of hosts publishing `Content-Usage` exists in what was found. A third-party tracker rates it "Specification only" (L0): deployments "limited to the authors' own demos", as of 2026-09-02 (not an independent crawl). The same tracker dates attach `-05` to 2026-08-18 and vocab `-08` to 2026-09-14, after attach lapsed at `-04` on 2025-10-28. | Lumar agentic-readiness[^lumar-aipref] |
| Followed by bots | Not found. No evidence was found that any major crawler reads `Content-Usage` differently from a plain `Disallow`. No crawler page read for this research (OpenAI, Anthropic, Google, Meta, Apple, Perplexity) names it. No study measures uptake. Staff of large AI companies help write the draft; that is not a claim that their crawlers honour it. | Datatracker, attach draft[^aipref-attach] |

## Effect

**Untested.** No source shows an effect.

Acts on: polite bots, if their operators choose to follow Content-Usage. No crawler was found that reads `Content-Usage`, so no visitor is stopped or changed by it yet.

Openness: restricts rights. The `Content-Usage` header states what use of the content is allowed. The server still answers as before.

## Incentives

- **Hosts:** it adds a vocabulary to a file they already have. The same line cannot carry conditions.
- **Bot operators:** the [GPAI Code of Practice](../../rules-and-norms/codes-of-conduct/gpai-code-of-practice.md) asks signatories to comply with other machine-readable protocols, and names none. aipref is designed to be what opt-outs point to; it is not mandated.

## Limits and side effects

Stated in the drafts:

- No conditions such as "non-commercial only" (vocab draft[^aipref-vocab], attach draft[^aipref-attach-editors]).
- No authentication of the reader.
- No way to embed the preference in the file.
- Not retroactive.

The vocab draft says its contents do not reflect WG consensus.

## Related

- [robots.txt](robots-txt.md) is the file it extends.
- [Content Signals](content-signals.md) is the other robots.txt extension for AI use. Its three usages are `search`, `ai-input` and `ai-train`.
- [RSL](rsl-terms.md) has matching usage types (`ai-train`, `ai-input`, `search`) and adds conditions.

## Further reading

- [Open Future policy brief, Paul Keller, IETF slides, 16 May 2024](https://www.ietf.org/slides/slides-aicontrolws-considerations-for-opt-out-compliance-policies-by-ai-model-developers-00.pdf).

[^aipref-vocab]: [draft-ietf-aipref-vocab-08](https://ietf-wg-aipref.github.io/drafts/draft-ietf-aipref-vocab.html). Primary. Checked 2026-10-22.
[^aipref-attach]: [draft-ietf-aipref-attach, IETF Datatracker](https://datatracker.ietf.org/doc/draft-ietf-aipref-attach/). Primary. Checked 2026-10-22.
[^aipref-attach-editors]: [draft-ietf-aipref-attach, editor's copy](https://ietf-wg-aipref.github.io/drafts/draft-ietf-aipref-attach.html). Primary. Checked 2026-10-22.
[^lumar-aipref]: [AIPREF Content-Usage: agent readiness (Lumar, last verified 20 October 2026)](https://agentic-readiness.lumar.io/docs/access/ai-pref). Vendor. Checked 2026-12-02.
[^aipref-wg]: [AI Preferences (aipref), IETF WG](https://datatracker.ietf.org/wg/aipref/about/). Primary. Checked 2026-10-22.
[^datalicenses-aipref]: [IETF AI Preferences, datalicenses.org](https://datalicenses.org/initiatives/ai-pref/). Secondary. Checked 2026-10-02, not rechecked.
