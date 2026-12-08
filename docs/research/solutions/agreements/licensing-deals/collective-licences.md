---
summary: A collecting society or similar body licenses many rights holders' content for AI use in one package.
control: needs-bots
effort: sign-contract
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {rights: adds}
outcomes: []
side_effects: low
---
# Collective licences

Family: [Licensing deals](README.md) · Last checked: 2026-10-22
Also in: [RSL payment terms](../paid-access/rsl-payment-terms.md) (the payment vocabulary the RSL Collective uses)

## What it is
A collecting society or similar body licenses many rights holders' content for AI use in one package, so an AI developer does not have to deal with each one. Two are in the sources.

- **CCC AI Systems Training License.** Copyright Clearance Center (CCC) offers a collective licence for AI training. Its annual copyright licence for higher education[^ccc] now includes internal-use AI reuse rights. That licence is live and already reaches UNL and UKB members. See also KM World on CCC[^kmworld-ccc]---Licensing-Accelerates-Responsible-AI--175376.aspx).
- **RSL Collective.** A non-profit that runs the RSL standard and presents itself as both a rights organisation and a tech platform[^rsl-collective-pr]; joining is free. At launch (2025-09-10) it named supporters such as Reddit, People Inc., Yahoo, Internet Brands, Ziff Davis, wikiHow, O'Reilly Media, Medium, The Daily Beast, Raptive and Ranker. No AI company is named, and no licence deal was found between the Collective and an AI company (as of 2026-10-22). Its terms vocabulary is in [RSL terms](../../technical/usage-signals/rsl-terms.md). The Collective acts like a collecting society.

## Problems it addresses
- [Nothing comes back](../../../problems.md#nothing-comes-back).
- [No clean route](../../../problems.md#no-clean-route): one licence instead of many deals.

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | CCC: a published licence. RSL Collective: the RSL spec | CCC release[^ccc], RSL 1.0[^rsl] |
| Built | CCC licence: live. RSL Collective: little tooling (see [RSL payment terms](../paid-access/rsl-payment-terms.md)) | Same |
| Used by hosts | Yes. Reaches UNL and UKB members through the higher-education licence. Whether those institutions chose the AI part: Not found. The CCC page[^ccc] could not be opened on 2026-10-22, so the scope of the AI rights (internal use only, as the title says) rests on the title | CCC release |
| Followed by bots | Not found. CCC: no AI developer named in what could be opened (the CCC page returned 403). RSL Collective: no AI company named | RSL press release[^rsl-collective-pr] |

## Effect

**Untested.** We found no written source on whether it brings something back.

Acts on: polite bots, if their operators choose to follow it. Here that means an AI developer that takes the licence. A collective licence is a package, and the text does not report that it changes what any group of visitors does.

Openness: adds rights. A collective licence is a package of terms that gives an AI developer the right to use the content. The server still answers as before.

## Incentives
- **Hosts:** income without negotiating each deal.
- **Bot operators:** one licence for many works.
- Whether UNL and UKB want the CCC higher-education licence to count as a source of AI terms is an open question for them.

## Limits and side effects
- Gatekeeper drift. A collective can turn from an optional route into a required gate. For open-access content that breaks the promise that no permission is needed.
- Both are built around in-copyright content and payment, not open access.

## Related
- [Publisher AI deals](publisher-ai-deals.md) and [licensing marketplaces](../paid-access/licensing-marketplaces.md).
- [Library positions](../../rules-and-norms/sector-positions/library-positions.md).

[^ccc]: [CCC Expands Annual Copyright License for Higher Education to Include Internal-Use AI Reuse Rights](https://www.copyright.com/media-press-releases/ccc-copyright-clearance-center-expands-annual-copyright-license-for-higher-education-to-include-internal-use-ai-reuse-rights/). Primary. Checked 2026-10-02, not rechecked.
[^kmworld-ccc]: [AI 100 Trailblazer: CCC, Licensing Accelerates Responsible AI (KM World)](https://www.kmworld.com/Articles/Editorial/Features/AI-100-Trailblazer-CCC-(Copyright-Clearance-Center)---Licensing-Accelerates-Responsible-AI--175376.aspx). Secondary. Checked 2026-10-02, not rechecked.
[^rsl-collective-pr]: [New RSL Web Standard and Collective Rights Organization (press release)](https://rslstandard.org/press/rsl-standard). Primary. Checked 2026-10-22.
[^rsl]: [Really Simple Licensing (RSL) 1.0 Specification](https://rslstandard.org/rsl). Primary. Checked 2026-10-02, not rechecked.
