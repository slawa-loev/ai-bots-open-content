# Usage signals

Category: [Technical](../README.md) · Last checked: 2026-10-22

## What this family does

A usage signal is a machine-readable statement from a host about what bots may do with its content: train, answer, search. The signal sits at the server (robots.txt, headers, a well-known file) or inside the file. None of them stops anyone on its own. They only say what the host wants.

Licence fields on records (DataCite, Crossref, Dataverse and similar) are in [licence information](../licence-information/README.md). Proving who a bot is, and gating access, are in [bot verification](../bot-verification/README.md) and [access passes](../access-passes/README.md).

## Solutions

| Solution | Problems | Highest step reached | Where it is used |
|----------|----------|----------------------|------------------|
| [robots.txt and AI crawler names](robots-txt.md) | [Setting the rules](../../../problems.md#setting-the-rules), [load](../../../problems.md#load) | Honoured by bots, partly (operators say so;[^openai-bots][^anthropic-bots][^google-crawlers][^meta-crawlers][^perplexity-bots] one study finds it inconsistent)[^arxiv-robots] | Everywhere |
| [IETF aipref](aipref.md) | [Setting the rules](../../../problems.md#setting-the-rules) | Specified (draft)[^aipref-attach-editors][^aipref-vocab] | Not found[^aipref-use] |
| [Cloudflare Content Signals](content-signals.md) | [Setting the rules](../../../problems.md#setting-the-rules) | Used by hosts, by vendor default | Over 3.8 million Cloudflare domains with managed robots.txt (Cloudflare's count at launch)[^cf-announcement] |
| [TDMRep](tdmrep.md) | [Setting the rules](../../../problems.md#setting-the-rules) | Used by hosts | EU publishing (adopters list);[^tdmrep-adopters] Elsevier Pure Portal default;[^nl-landscape] 28 of 7,282 hosts in one broad sample[^tdmrep-sample] |
| [RSL as a terms vocabulary](rsl-terms.md) | [Setting the rules](../../../problems.md#setting-the-rules), [nothing comes back](../../../problems.md#nothing-comes-back) | Built (little tooling) | 12 supporters named on the home page;[^rsl-home] little proven use |
| [CC Signals (the signal)](cc-signals.md) | [Setting the rules](../../../problems.md#setting-the-rules) | Specified (draft, shifting to a legal tool)[^cc-sands] | Not found[^cc-use] |
| [Embedded signals](embedded-signals.md) | [Setting the rules](../../../problems.md#setting-the-rules) | Specified and built | Not found[^embedded-use] |
| [Minor conventions](minor-conventions.md) | [Setting the rules](../../../problems.md#setting-the-rules) | Used by hosts, in places | DeviantArt;[^deviantart] 82 of about 1.4 million hosts (late 2023)[^dinzinger] |

## Analysis

**Do they work?** There is no evidence that any of them changes what bots do. GLAM-E Lab (June 2025) found over 90% of surveyed heritage institutions saw aggressive bot traffic and no sign that bots behave differently for openly licensed collections than for merely online ones.[^glame] The EUIPO Executive Briefing (2025, p. 8) says "no single opt-out mechanism has emerged as the sole standard used by rights holders" and that "none of them support the actual enforcement of TDM reservation expressed".[^euipo] On the Robots Exclusion Protocol it reports "a prevailing consensus amongst stakeholders that it is not optimal as a TDM opt-out mechanism and serves more as a temporary solution", citing limited granularity, unenforceability and voluntary disclosure of scraper identities (pp. 7-8).[^euipo] Earlier quotes ("no standard mechanism, legal or technical", "lacks enforceability and sufficient granularity", federated registries) are not in this briefing. They may come from the full study, which was not opened, so they are dropped.

**Who publishes them?** The widest use comes from defaults. Cloudflare says over 3.8 million domains use its managed robots.txt, which serves `Content-Signal: search=yes, ai-train=no`.[^cf-announcement] Elsevier Pure sends `tdm-reservation: 0` for its portals.[^nl-landscape] robots.txt AI rules are written by hosts, often with vendor tools. Where publishers chose a signal, it is TDMRep in EU publishing.[^tdmrep-adopters] In one independent sample of broad host lists, TDMRep appeared on 28 of 7,282 hosts, a lower bound.[^tdmrep-sample] On Dutch libraries and repositories no RSL, Content Signal or aipref line was found ([The Netherlands](../../../landscape/netherlands.md)).[^nl-landscape]

**Do bots honour them?** Only robots.txt. On 2026-10-06 and again for some on 2026-10-22, what the main AI crawler operators say in their own documentation was checked. Beyond robots.txt, none says it reads RSL, aipref `Content-Usage`, Cloudflare `Content-Signal` or TDMRep.[^operator-docs] Cloudflare itself says of its signals that "some companies might simply ignore them",[^cf-signals] and Google's John Mueller is reported as saying no crawler uses them.[^sert] Even robots.txt is followed inconsistently.[^arxiv-robots] The [GPAI Code of Practice](../../rules-and-norms/codes-of-conduct/gpai-code-of-practice.md) names robots.txt and leaves other protocols open. The per-operator check is in [crawler operator policies](../../rules-and-norms/codes-of-conduct/crawler-operator-policies.md). This is what operators say, not proof that no crawler reads a signal. Only server logs of a host that publishes one would show that.

**Incentives.** A host gains a cheap way to say what it wants. A bot operator gains nothing from reading a signal unless something depends on it. The one pull is the EU opt-out under DSM Art. 4, which the [GPAI Code of Practice](../../rules-and-norms/codes-of-conduct/gpai-code-of-practice.md) points to, and robots.txt is the only signal the operators name.[^openai-bots][^anthropic-bots][^google-crawlers][^meta-crawlers][^apple][^perplexity-bots]

**What is missing.**

- Conditions. aipref, Content Signals and robots.txt cannot say "yes, for non-commercial research". TDMRep and RSL can, through a policy or a licence.[^tdmrep-report][^rsl] The drafts for aipref state that they have no such conditions.[^aipref-attach-editors][^aipref-vocab] Cloudflare's policy defines three usages and no conditions.[^cf-signals]
- Identity. No signal is tied to who the reader is. See [bot verification](../bot-verification/README.md).
- A rule for which signal wins when they conflict. Sites' terms of service and robots.txt often contradict each other.[^consent-crisis]
- Reach after copying. Only embedded signals travel with the file. This is a judgement from the survey, not a measurement.
- Retroactivity. Nothing is retroactive. This is a judgement from the survey; Common Crawl says a robots.txt opt-out only affects future crawls.[^cc-about]
- Pay. Open Future (Keller, 30 Jun 2025) argues that economic sustainability "requires redistribution beyond copyright", not more focus on individual rights and infringement.[^open-future] It does not name transparency as the gap.

## For the gateway

The gateway publishes a provider's terms as RSL, a robots.txt `License:` line and an aipref `Content-Usage` line, from one terms file ([doc 09](../../../../gateway/09-target-architecture.md)). The PoC also writes a `Content-Signal` line and `/.well-known/tdmrep.json` from the same terms (`just signals`), so the short forms cannot drift from the full one ([doc 10](../../../../gateway/10-poc-path.md)). It reads existing ODRL, TDMRep and licence fields, and keeps the split between training (`train-ai`) and retrieval (`ai-use`). Signals are advice: the evidence above says bots do not read them unless access depends on them. When a provider's terms cannot be said in RSL, the gateway publishes the closest stricter RSL licence and links the ODRL document. When signals conflict, the gateway shows the conflict and does not pick one silently.

## Further reading

- [Common Crawl, Balancing discovery and privacy](https://commoncrawl.org/blog/balancing-discovery-and-privacy-a-look-into-opt-out-protocols). Cited in the solution files, not here.
- [Web Crawler Restrictions, AI Training Datasets & Political Biases, arXiv:2510.09031](https://arxiv.org/pdf/2510.09031). Study.
- [Paul Keller, Open Future author page](https://openfuture.eu/author/paul/).
- [European Parliament study: Generative AI and Copyright, 2025](https://www.europarl.europa.eu/RegData/etudes/STUD/2025/774095/IUST_STU(2025)774095_EN.pdf). Study.
- [EUIPO study, Taylor Wessing summary](https://www.taylorwessing.com/en/insights-and-events/insights/2025/05/euipo-study-on-generative-ai-and-copyright). Secondary.
- [European Parliament study, Jones Day summary](https://www.jonesday.com/en/insights/2025/08/european-parliaments-new-study-on-generative-ai-and-copyright-calls-for-overhaul-of-optout-regime). Secondary.
- [IETF aipref: Open Future slides, 16 May 2024](https://www.ietf.org/slides/slides-aicontrolws-considerations-for-opt-out-compliance-policies-by-ai-model-developers-00.pdf).

[^glame]: [Are AI Bots Knocking Cultural Heritage Offline? (GLAM-E Lab, June 2025)](https://www.glamelab.org/files/Are_AI_Bots_Knocking_Cultural_Heritage_Offline.pdf). Study. Checked 2026-10-02.
[^euipo]: [Development of Generative AI from a Copyright Perspective, Executive Briefing (EUIPO, 2025)](https://mk.gov.cz/doc/cms_library/2025_genai_from_copyright_perspective_executive_brief_en-20582.pdf). Study (12 pages; copy hosted by the Czech Ministry of Culture). Checked 2026-10-22. The EUIPO landing page refused the fetch (HTTP 403) and the full study was not opened.
[^cf-signals]: [Content Signals Policy (Cloudflare, 24 Sep 2025)](https://blog.cloudflare.com/content-signals-policy/). Primary. Checked 2026-10-22.
[^cf-announcement]: [Cloudflare gives creators new tool to control use of their content (Cloudflare announcement, 24 Sep 2025)](https://www.businesswire.com/news/home/20250924718008/en/Cloudflare-Gives-Creators-New-Tool-to-Control-Use-of-Their-Content). Primary. Checked 2026-10-03, not rechecked.
[^sert]: [Google on Cloudflare content signals (Search Engine Roundtable, 6 Jul 2026)](https://seroundtable.com/google-cloudflare-content-signals-41631.html). Secondary. Checked 2026-10-22.
[^rsl-home]: [RSL standard and validator (rslstandard.org)](https://rslstandard.org/). Primary. Checked 2026-10-22.
[^rsl]: [Really Simple Licensing (RSL) 1.0 Specification](https://rslstandard.org/rsl). Primary. Checked 2026-10-22.
[^arxiv-robots]: [Scrapers selectively respect robots.txt directives (arXiv:2505.21733)](https://arxiv.org/abs/2505.21733). Study. Checked 2026-10-02.
[^consent-crisis]: [Consent in Crisis (arXiv:2407.14933)](https://arxiv.org/abs/2407.14933). Study. Checked 2026-10-22.
[^open-future]: [Beyond AI and Copyright (Open Future, 30 Jun 2025)](https://openfuture.eu/publication/beyond-ai-and-copyright/). Primary. Checked 2026-10-22.
[^openai-bots]: [OpenAI crawlers](https://developers.openai.com/api/docs/bots). Primary. Checked 2026-10-22.
[^anthropic-bots]: [Does Anthropic crawl data from the web (Anthropic)](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler). Primary. Checked 2026-10-06.
[^google-crawlers]: [Google common crawlers](https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers). Primary. Checked 2026-10-06 (page last updated 14 Jul 2026).
[^meta-crawlers]: [Meta web crawlers](https://developers.facebook.com/docs/sharing/webmasters/web-crawlers). Primary. Checked 2026-10-06.
[^apple]: [Applebot (Apple)](https://support.apple.com/en-us/119829). Primary. Checked 2026-10-06.
[^perplexity-bots]: [Perplexity bots](https://docs.perplexity.ai/guides/bots). Primary. Checked 2026-10-22.
[^cc-about]: [About (Common Crawl)](https://commoncrawl.org/about). Primary. Checked 2026-10-02.
[^aipref-attach-editors]: [draft-ietf-aipref-attach, editor's copy](https://ietf-wg-aipref.github.io/drafts/draft-ietf-aipref-attach.html). Primary. Checked 2026-10-22.
[^aipref-vocab]: [draft-ietf-aipref-vocab-08](https://ietf-wg-aipref.github.io/drafts/draft-ietf-aipref-vocab.html). Primary. Checked 2026-10-22.
[^aipref-use]: Not found. Searched 2026-10-22. Recorded in [IETF aipref](aipref.md).
[^tdmrep-report]: [TDM Reservation Protocol, W3C CG Final Report, 2024-05-10](https://www.w3.org/community/reports/tdmrep/CG-FINAL-tdmrep-20240510/). Primary. Checked 2026-10-02.
[^tdmrep-adopters]: [tdm-reservation-protocol adopters.md](https://github.com/w3c/tdm-reservation-protocol/blob/main/docs/adopters.md). Primary. Checked 2026-10-22.
[^tdmrep-sample]: [TDMRep adoption survey, issue #62](https://github.com/w3c-cg/tdm-reservation-protocol/issues/62). Study (independent measurement, not an official W3C survey). Checked 2026-10-22.
[^nl-landscape]: [The Netherlands: who hosts what, and which signals they send](../../../landscape/netherlands.md). Observation. Survey done 2026-10-03.
[^cc-sands]: [A Principled Approach as the Sands Shift (Creative Commons, 21 Sep 2026)](https://creativecommons.org/2026/09/21/a-principled-approach-as-the-sands-shift/). Primary. Checked 2026-10-22.
[^cc-use]: Not found. Searched 2026-10-22. Recorded in [CC Signals (the signal)](cc-signals.md).
[^embedded-use]: Not found. Searched 2026-10-22. Recorded in [Embedded signals](embedded-signals.md).
[^deviantart]: [All Deviations Are Opted Out of AI Datasets (DeviantArt)](https://www.deviantart.com/team/journal/UPDATE-All-Deviations-Are-Opted-Out-of-AI-Datasets-934500371). Primary. Checked 2026-10-02.
[^dinzinger]: [A Survey of Web Content Control for Generative AI (Dinzinger, Heß, Granitzer, arXiv:2404.02309)](https://arxiv.org/html/2404.02309v1). Study. Checked 2026-10-22.
[^operator-docs]: Not found. Searched 2026-10-22. Recorded in [crawler operator policies](../../rules-and-norms/codes-of-conduct/crawler-operator-policies.md).
