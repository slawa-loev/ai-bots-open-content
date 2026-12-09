---
summary: "Companies that sit between publishers and AI developers, meter the developers' use of content and pay the publishers."
control: needs-bots
effort: sign-contract
step: followed-by-bots
effect: stated
acts_on: [polite]
openness: {rights: adds}
outcomes: []
side_effects: low
---
# Licensing marketplaces

Family: [Paid access](README.md) · Last checked: 2026-10-22

## What it is
Companies that sit between publishers and AI developers, meter use and pay publishers. This file covers TollBit, ProRata (with its Gist answer engine), Created by Humans and the Microsoft Publisher Content Marketplace. In January 2026 Cloudflare also [bought Human Native](pay-per-crawl.md), a similar marketplace. Counts of publishers and AI buyers are mostly not published.

## Problems it addresses
- [Nothing comes back](../../../problems.md#nothing-comes-back).
- [Cost](../../../problems.md#cost).

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Each runs its own terms. No shared standard | |
| Built | Yes. ProRata closed a $40 million Series B and launched Gist Answers[^prorata-b] in September 2025 (press release; the page returned 403 on 2026-10-22). TollBit reports H1 2026 figures from its network: 22 billion AI bot scrapes detected and 2.6 billion bots sent to its bot paywall. Microsoft announced its Publisher Content Marketplace in February 2026, for grounding and display, not training | TollBit[^tollbit], Microsoft Advertising[^msft-pcm] |
| Used by hosts | Yes, by choice. Microsoft PCM was co-designed with AP, Business Insider, Condé Nast, Hearst, People Inc, USA TODAY Co. and Vox Media. TollBit and ProRata publish no current count of publishers (TollBit's page shows a broken counter) | Same; ProRata[^prorata] |
| Followed by bots | Yes, they say so. Microsoft Copilot is the first buyer on PCM, and Yahoo is onboarding as a demand partner. For TollBit and ProRata: Not found | Microsoft Advertising[^msft-pcm] |

## Effect

**Stated.** TollBit counts what its network caught in the first half of 2026: 22 billion AI bot scrapes detected and 2.6 billion bots sent to its bot paywall.[^tollbit] That shows the paywall is active, not how much load it took away. No figures on payments made were found.

Acts on: bots that pay. Microsoft Copilot is the first buyer on PCM, and ProRata pays publishers by their share of contribution to answers.

Openness: adds rights. A marketplace licenses publishers' content to AI developers, so a buyer gets the right to use content and pays for it. The server still answers as before.

## Incentives
- **Hosts:** a way to be paid without a deal of their own.
- **Bot operators:** one place to license from many publishers. ProRata pays by each publisher's share of contribution to answers, and its site says commercial agreements set the terms. Microsoft PCM lets publishers set their own terms and reports usage.

## Limits and side effects
- Brookings argues that the market has the same gatekeepers and new tollbooths[^brookings]: big labs can afford direct deals, and intermediaries add a new layer.
- These services sell in-copyright content to for-profit AI developers. None is built around open access, non-commercial use or attribution.
- A broker or collective can turn from an optional route into a required gate.

## Related
- [Collective licences](../licensing-deals/collective-licences.md) and [publisher AI deals](../licensing-deals/publisher-ai-deals.md).
- [Pay per crawl](pay-per-crawl.md), [x402](x402.md), [CoMP](comp.md).

## Further reading
- [The emerging AI content licensing market puts news publishers in a double bind (Nieman Lab)](https://www.niemanlab.org/2026/05/the-emerging-ai-content-licensing-market-puts-news-publishers-in-a-double-bind-a-new-report-warns/)
- [Announcing the Dataset Providers Alliance (Calliope Networks)](https://calliopenetworks.ai/f/announcing-the-dataset-providers-alliance)

[^prorata-b]: [ProRata Closes $40 Million Series B Financing and Launches Gist Answers (BusinessWire)](https://www.businesswire.com/news/home/20250905771340/en/ProRata-Closes-%252440-Million-Series-B-Financing-and-Launches-Gist-Answers-Creating-New-Revenue-Opportunities-for-Publishers-in-the-AI-Era). Primary (press release). Checked 2026-10-02, not rechecked.
[^tollbit]: [TollBit](https://tollbit.com/) and [ProRata](https://www.prorata.ai/). Primary. Checked 2026-10-22.
[^msft-pcm]: [Building Toward a Sustainable Content Economy for the Agentic Web (Microsoft Advertising, Feb 2026)](https://about.ads.microsoft.com/en/blog/post/february-2026/building-toward-a-sustainable-content-economy-for-the-agentic-web). Primary. Checked 2026-10-22.
[^prorata]: [ProRata](https://www.prorata.ai/). Primary. Checked 2026-10-22.
[^brookings]: [Same gatekeepers, new tollbooths in the AI content licensing market (Brookings)](https://www.brookings.edu/articles/same-gatekeepers-new-tollbooths-in-the-ai-content-licensing-market/). Study. Checked 2026-10-02, not rechecked.
