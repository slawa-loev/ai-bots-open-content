---
summary: "Tamper-evident logs and receipts that prove later what a data holder allowed, to whom and under which terms."
control: host
effort: run-service
step: built
effect: untested
acts_on: []
openness: {}
outcomes: []
side_effects: low
---
# Access records

Family: [After the download](README.md) · Last checked: 2026-10-22
Also in: [COUNTER agent metrics](../measuring-bot-traffic/counter-agent-metrics.md) (usage reporting)

## What it is
Records that prove later what was allowed, to whom, and under which terms. They are about proof, not prevention. They show what the data holder allowed and told the requester. They do not show what the requester then did.

- **Tamper-evident logs.** Append-only, Merkle-tree logs such as Certificate Transparency[^ct] (RFC 6962[^rfc6962], June 2013, now obsoleted by RFC 9162) and Sigstore Rekor[^rekor] let a party prove later what it authorised and when, without trusting its own database. Sigstore also has a model-transparency[^sigstore-mt] project.
- **Access receipts.** The Kantara Consent Receipt[^kantara] (specification 1.0, 2017) and ISO/IEC TS 27560:2023[^iso-27560] (published August 2023 per search results; the ISO page refused automated fetching and a revision is reported in progress) give a ready format: who, what, for which purpose, under which terms. Both sides get a copy.
- **Usage reporting.** COUNTER 5.1.1 lets platforms report agent use (optional). See [COUNTER agent metrics](../measuring-bot-traffic/counter-agent-metrics.md).
- **Complaint channels.** Signatories of the GPAI Code of Practice must run a contact point and a complaint process for rights holders. The Commission's enforcement powers over GPAI obligations start on 2 August 2026 according to Latham & Watkins[^latham-gpai]. A data holder's logs make such complaints stronger. The code itself is described in [GPAI Code of Practice](../../rules-and-norms/codes-of-conduct/gpai-code-of-practice.md).

## Problems it addresses
- [Getting rules followed](../../../problems.md#getting-rules-followed): evidence for disputes and complaints.
- [Losing sight](../../../problems.md#losing-sight): a record of who fetched what.

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes. Consent Receipt 1.0 (2017); ISO/IEC TS 27560:2023; Rekor; Certificate Transparency. | Kantara[^kantara]; Rekor[^rekor]; RFC 6962[^rfc6962] |
| Built | Yes. Certificate Transparency logs hold "2,563,437,540 certificates" logged since 2013 (figure on its site when read, 2026-10-22). Rekor has a public instance at rekor.sigstore.dev with a stated availability objective of 99.5%. | Certificate Transparency[^ct]; Sigstore docs[^rekor] |
| Used by hosts | Not found for repositories of open content. Both logs serve other fields (web certificates, software signing). | |
| Followed by bots | Not applicable. Records are kept by the data holder. | |

## Effect

**Untested.** We found no written source on whether it gets rules followed in this setting. In principle a record can prove what was allowed, but not what the requester did.

Acts on: no visitor. The data holder keeps the record, and a log proves what the holder allowed and told the requester.

Openness: none. The data holder keeps a record of what it allowed, and the record limits nothing.

## Incentives
- **Hosts:** a record that strengthens later disputes and complaints under the AI Act. Cost: Not found.
- **Bot operators:** a receipt gives them proof of what they were allowed to do. Whether they want one: Not found.

## Limits and side effects
- A log proves what the data holder allowed and told the requester. It does not prove what the requester did.
- A receipt format covers consent and terms. It does not make anyone follow the terms.

## Related
- [Training detection](training-detection.md): evidence from the model side.
- [Usage control](usage-control.md): the IDS clearing house is a log in a dataspace.
- [COUNTER agent metrics](../measuring-bot-traffic/counter-agent-metrics.md): usage reporting.
- [GPAI Code of Practice](../../rules-and-norms/codes-of-conduct/gpai-code-of-practice.md): the complaint process.

## Further reading
- [COUNTER Code of Practice Release 5.1.0.1, 14 January 2025 (PDF)](https://cop5.countermetrics.org/_/downloads/en/5.1.0.1/pdf/)

[^ct]: [Certificate Transparency (certificate.transparency.dev)](https://certificate.transparency.dev/). Primary. Checked 2026-10-22.
[^rfc6962]: [RFC 6962, Certificate Transparency](https://www.rfc-editor.org/rfc/rfc6962). Primary. Checked 2026-10-22.
[^rekor]: [Sigstore docs, logging overview](https://docs.sigstore.dev/logging/overview/). Primary. Checked 2026-10-22.
[^sigstore-mt]: [sigstore/model-transparency (GitHub)](https://github.com/sigstore/model-transparency). Primary. Checked 2026-10-02, not rechecked.
[^kantara]: [Kantara Initiative, Consent Receipt Specification 1.0](https://kantarainitiative.org/kantara-initiative-releases-first-open-global-consent-receipt-specification/). Primary. Checked 2026-10-02, not rechecked.
[^iso-27560]: [ISO/IEC TS 27560:2023](https://www.iso.org/standard/80392.html). Primary. Not opened (refused); status taken from search results. Checked 2026-10-22.
[^latham-gpai]: [EU AI Act: GPAI Model Obligations in Force and Final GPAI Code of Practice in Place (Latham & Watkins)](https://www.lw.com/en/insights/eu-ai-act-gpai-model-obligations-in-force-and-final-gpai-code-of-practice-in-place). Secondary. Checked 2026-10-02, not rechecked.
