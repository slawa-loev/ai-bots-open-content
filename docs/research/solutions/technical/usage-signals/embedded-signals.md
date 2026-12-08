---
summary: Usage signals written inside a file, in IPTC image metadata or a signed C2PA manifest, so that they travel with every copy.
control: needs-bots
effort: run-service
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {rights: restricts}
outcomes: []
side_effects: low
---
# Signals embedded in the file (IPTC and C2PA/CAWG)

Family: [Usage signals](README.md) · Last checked: 2026-10-22
Also in: [After the download](../after-the-download/README.md) (terms that travel with a copy)

## What it is

Signals written inside the file, not at the server. They travel with a copy.

- **IPTC `plus:DataMining`:** an opt-out in image metadata. IPTC and CAWG guidance says it is not meant to grant permission (IPTC best practices[^iptc-optout], IPTC news[^iptc-optout-news]). Use the CAWG assertion for that.
- **C2PA / CAWG TDM assertion:** the `cawg.training-mining` assertion (earlier `c2pa.training-mining`) has four entries (`cawg.data_mining`, `cawg.ai_inference`, `cawg.ai_generative_training`, `cawg.ai_training`). Each takes `use` = `allowed`, `notAllowed` or `constrained`, with optional `constraint_info` text, inside a signed manifest (C2PA spec 2.2[^c2pa-spec], assertions docs[^cai-assertions]). The signature shows tampering.

## Problems it addresses

- [Setting the rules](../../../problems.md#setting-the-rules): a signal that survives copying.
- [Getting rules followed](../../../problems.md#getting-rules-followed): tamper evidence.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | C2PA 2.2 is the current spec read for this research. IPTC has best-practice guidance. | C2PA 2.2[^c2pa-spec], IPTC[^iptc-optout] |
| Built | The assertion is defined in the CAI docs. They name no tool that writes it, so growth in tooling cannot be shown (unverified). | CAI docs[^cai-assertions] |
| Used by hosts | Yes. IPTC's own tracker reports `plus:DataMining` declared on 15 of 505 sampled publishers (3.0%), 38 sampled images in all. The page gives no sampling date and the method is on a separate page that was not read. No count found for the C2PA assertion. Searched 2026-10-22. | IPTC Metawatch[^iptc-plus] |
| Followed by bots | Not found. Searched 2026-10-22. Common Crawl (13 Feb 2024) says it does not currently detect C2PA among other opt-out initiatives. | Common Crawl, 13 Feb 2024[^commoncrawl-optout] |

## Effect

**Untested.** No source shows an effect.

Acts on: polite bots, if their operators choose to follow them. No bot was found that reads the signals inside a file, and Common Crawl says it does not currently detect C2PA.

Openness: restricts rights. It states inside a file what use of the content is allowed. The server still answers as before.

## Incentives

- **Hosts:** the signal stays with the file after it is copied. Page-level signals (robots.txt, headers) do not.
- **Bot operators:** not yet researched.

## Limits and side effects

- It is read only by a tool that opens the file. A crawler that does not parse metadata will not see it.
- C2PA covers conditions only partly ("constrained"; C2PA 2.2[^c2pa-spec]).
- No legal weight is claimed for either signal in the sources read for this research.

## Related

- [Minor conventions](minor-conventions.md): ISCC and DECORAIT registries, noai tags.
- [TDMRep](tdmrep.md): page-level reservation.
- [After the download](../after-the-download/README.md).

## Further reading

- [C2PA, Guidance for Artificial Intelligence and Machine Learning, spec v2.4](https://spec.c2pa.org/specifications/specifications/2.4/ai-ml/ai_ml.html)

[^iptc-optout]: [IPTC Generative AI Opt-Out Best Practice Recommendations](https://iptc.org/std/guidelines/data-mining-opt-out/IPTC-Generative-AI-Opt-Out-Best-Practices.pdf). Primary. Checked 2026-10-02.
[^iptc-optout-news]: [IPTC publishes best-practice guidance on Generative AI opt-out](https://iptc.org/news/iptc-publishes-best-practice-guidance-on-generative-ai-opt-out-for-publishers/). Primary. Checked 2026-10-02.
[^c2pa-spec]: [C2PA Technical Specification 2.2](https://spec.c2pa.org/specifications/specifications/2.2/specs/_attachments/C2PA_Specification.pdf). Primary. Checked 2026-10-02.
[^cai-assertions]: [Writing assertions and actions, Content Authenticity Initiative docs](https://opensource.contentauthenticity.org/docs/manifest/writing/assertions-actions/). Primary. Checked 2026-10-22.
[^iptc-plus]: [IPTC Metawatch, PLUS:DataMining](https://metawatch.iptc.org/ai-policy/iptc-datamining/). Primary (IPTC's own tracker). Checked 2026-10-22.
[^commoncrawl-optout]: [Common Crawl, Balancing discovery and privacy, 13 Feb 2024](https://commoncrawl.org/blog/balancing-discovery-and-privacy-a-look-into-opt-out-protocols). Primary. Checked 2026-10-22.
