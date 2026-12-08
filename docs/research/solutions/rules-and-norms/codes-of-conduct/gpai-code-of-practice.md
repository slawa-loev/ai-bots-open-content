---
summary: "A voluntary code for providers of general-purpose AI models whose copyright chapter asks signatories to identify their crawlers and follow opt-outs."
control: needs-bots
effort: sign-contract
step: followed-by-bots
effect: untested
acts_on: [polite]
openness: {rights: restricts}
outcomes: [legal-rules]
side_effects: low
---
# GPAI Code of Practice, copyright chapter

Family: [Codes of conduct](README.md) · Last checked: 2026-10-22

## What it is
A voluntary code of conduct for providers of general-purpose AI (GPAI) models, final on 10 July 2025 (Commission[^gpai-signatories]). The copyright chapter asks signatories to:

- use crawlers that identify themselves;
- follow robots.txt (RFC 9309) and "to identify and comply with other appropriate machine-readable protocols" that are standardised, or state of the art and widely adopted (Measure 1.3[^gpai-1-3]);
- not circumvent protection measures, and exclude piracy domains;
- keep a copyright policy and publish information about it (Measure 1.3(4)[^gpai-1-3]);
- run a contact point and a complaint process for rights holders.

The code names no such "other protocol". Measure 1.3(1)(b) points to a list of "generally agreed" machine-readable protocols that the Commission would keep, reviewed at least every two years. That list is still missing as of 2026-10-22: a consultation ran from 1 December 2025 to 23 January 2026, and no published list was found. A response count (153) and a workshop on 2 June 2026 from earlier notes are unverified. The Commission's code page says nothing about opt-out protocols. Bitkom said no candidate is mature enough (Bitkom[^bitkom-optout]). The legal duty behind the code, AI Act Art. 53(1)(c), is in [AI Act](../../../context/ai-act.md).

## Problems it addresses
- [Getting rules followed](../../../problems.md#getting-rules-followed): signatories promise to read and respect opt-outs.
- [Knowing who is there](../../../problems.md#knowing-who-is-there): signatories promise to identify their crawlers.

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes, final 10 July 2025 | Commission page[^gpai-signatories], code[^gpai-code-site] |
| Built | Not applicable: it is a code | |
| Used by hosts | Not applicable: it binds bot operators | |
| Followed by bots | Yes, they say so. 22 signatories commit (list below). Whether they comply is not measured: no study found. No standalone copyright-policy pages were found for Microsoft, Mistral, Aleph Alpha, Amazon or IBM | [Crawler operator policies](crawler-operator-policies.md) |

## Effect

**Untested.** No evidence yet.

Acts on: polite bots. Signatories promise to identify their crawlers and to read and respect opt-outs.

Openness: restricts rights. Signatories promise to read and respect opt-outs, which are reservations of rights. The server still answers as before.

Signatories: the Commission's page[^gpai-signatories] lists 22 (as of 2026-10-22; it says the list is updated as signatures are confirmed): AI Studio Delta, Aleph Alpha, Almawave, Amazon, Anthropic, Black Forest Labs, Bria AI, Cohere, Domyn, Dweve, Fastweb, Google, IBM, LINAGORA, Microsoft, Mistral AI, Open Hippo, OpenAI, Pleias, Reflection AI, ServiceNow and WRITER. xAI signed only the Safety and Security chapter and must show compliance with the copyright duties by other adequate means. The page does not name providers that refused; that Meta did not sign is widely reported but unverified here. Earlier notes said "about 26"; the Commission list is the source used.

Enforcement: the AI Office can enforce the AI Act's duties for general-purpose models from 2 August 2026 (see [AI Act](../../../context/ai-act.md)). Whether signatories get a grace period is unverified. A Commission signatory taskforce[^gpai-taskforce] meets.

## Incentives
- **Hosts:** a promise they can point to in a complaint. The contact point and complaint process give a route to the operator.
- **Bot operators:** signing gives a way to show compliance with the AI Act's copyright duty.

## Limits and side effects
- It names robots.txt and no other protocol. The signals other than robots.txt are not named as honoured (see [crawler operator policies](crawler-operator-policies.md)).
- Whether the code reaches crawlers that are not run by signatories is outside it.
- A provider that ignored both robots.txt and an offered token route would be exposed twice (a reading made for this research, not a source).

## Related
- [Crawler operator policies](crawler-operator-policies.md).
- [AI Act](../../../context/ai-act.md) and [EU copyright and TDM](../../../context/eu-copyright-tdm.md).
- [Usage signals](../../technical/usage-signals/README.md): the protocols that a future Commission list may name.

## Further reading
- [Mining the copyright chapter of the GPAI Code (Slaughter and May)](https://thelens.slaughterandmay.com/post/102ktcs/mining-the-copyright-chapter-of-the-gpai-code)
- [Copyright compliance under the EU AI Act for GPAI model providers (Clifford Chance)](https://www.cliffordchance.com/insights/resources/blogs/ip-insights/2025/10/copyright-compliance-under-the-eu-ai-act-for-gpai-model-providers.html)
- [The final GPAI Code of Practice (Taylor Wessing)](https://www.taylorwessing.com/en/insights-and-events/insights/2025/07/update-ai-act)
- [The GPAI Code of Practice: Delayed, Yet Full of Promise (Verfassungsblog)](https://verfassungsblog.de/the-gpai-code-of-practice/)
- [EU AI Act: GPAI Model Obligations in Force (Latham & Watkins)](https://www.lw.com/en/insights/eu-ai-act-gpai-model-obligations-in-force-and-final-gpai-code-of-practice-in-place)
- [An Introduction to the Code of Practice for General-Purpose AI](https://artificialintelligenceact.eu/introduction-to-code-of-practice/)

[^gpai-signatories]: [The General-Purpose AI Code of Practice (European Commission)](https://digital-strategy.ec.europa.eu/en/policies/contents-code-gpai). Primary. Checked 2026-10-22.
[^gpai-1-3]: [GPAI Code of Practice, copyright chapter, Measure 1.3](https://ec.europa.eu/newsroom/dae/redirection/document/118115). Primary. Checked 2026-10-06, not rechecked.
[^bitkom-optout]: [Technical TDM Opt-Out Solutions (Bitkom)](https://www.bitkom.org/EN/List-and-detailpages/Publications/Technical-TDM-Opt-Out-Solutions). Secondary. Checked 2026-10-02, not rechecked.
[^gpai-code-site]: [EU AI Act: General-Purpose AI Code of Practice, Final Version](https://code-of-practice.ai/). Secondary. Checked 2026-10-02, not rechecked.
[^gpai-taskforce]: [Fourth GPAI Signatory Taskforce meeting (European Commission)](https://digital-strategy.ec.europa.eu/en/news/fourth-gpai-signatory-taskforce-meeting). Primary. Checked 2026-10-02, not rechecked.
