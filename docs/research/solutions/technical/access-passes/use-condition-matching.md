---
summary: "A way for software to match a dataset's use conditions against signed claims about the requester, with no person in the loop."
control: needs-bots
effort: run-service
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {rights: restricts, service: restricts}
outcomes: []
side_effects: medium
---
# Use-condition matching (GA4GH DUO, Passports and DURI)

Family: [Access passes](README.md) · Last checked: 2026-10-22
Also in: none yet

## What it is

A way to match a dataset's use conditions against facts about the requester by software, with no person in the loop. The GA4GH (Global Alliance for Genomics and Health) pieces:

- **DUO (Data Use Ontology)** puts short codes on a **dataset**: `GRU` (general research use), `HMB` (health, medical or biomedical research), `NCU` (non-commercial use) and modifiers. Codes combine, and software can check them. See the DUO paper[^duo].
- **Passports** carry **Visas** for a **researcher**. A Visa is a signed claim from an issuer, for example "affiliated with this institute" or "approved for dataset X". See the Passport standard paper[^ga4gh-passport]00037-9).
- **Matching is automatic:** dataset codes against requester Visas.
- The **DURI** work stream exists so that each biobank does not reinvent this. See the DURI page[^ga4gh-duri].

The DUO paper[^duo] (2021) says DUO is used to annotate over 200,000 datasets worldwide (as of April 2021, per CINECA). That counts annotations and is not a current figure. No 2025 or 2026 count was found.

## Problems it addresses

- [Getting rules followed](../../../problems.md#getting-rules-followed): conditions are checked before access, by code.
- [Setting the rules](../../../problems.md#setting-the-rules): a small shared vocabulary for conditions.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes | DUO and Passports are published GA4GH standards (papers above). |
| Built | Yes | The DUO ontology repository[^duo-repo] is public on GitHub (found in search results 2026-10-22, licence not checked). |
| Used by hosts | Yes, by choice, in genomics. EGA is a driver project. | Over 200,000 datasets annotated as of April 2021 (see above). No use for AI terms found. |
| Followed by bots | Not found. It matches people and projects, not crawlers, and no bot operator that carries Visas was found. | |

## Effect

**Untested.** No source shows an effect. A Broad Institute study structured 118 of 123 data use letters (96%) with DUO terms (DUO paper[^duo]). That is a count of how much of the vocabulary fits real letters. It gives no figure for how often conditions are broken or checked. No measure of automatic matching in production.

Acts on: polite bots, if their operators choose to follow it. It matches a dataset's conditions against Visas held by researchers and projects. A bot operator that carried Visas would be matched the same way, but no such use was found.

Openness: restricts rights and service. Rights: the conditions on a dataset limit what each approved researcher or project may do with the data. Service: the match decides who gets access. Availability stays as it is.

## Incentives

- **Hosts:** a biobank gets automatic checks without writing its own matcher.
- **Bot operators:** none stated. The codes describe health research. Whether an AI developer would carry Visas: not found.

## Limits and side effects

- The structure is domain-neutral. The codes come from genomics and are governed there. Adopting them wholesale hands term-setting to another sector.
- No codes exist for common AI terms such as no AI training, training allowed or retrieval only.
- Requester facts need an issuer. For organisations, that is the gap described in [organisation credentials](../bot-verification/organisation-credentials.md).
- The dataspace world has the same matching problem: see [dataspace-connectors.md](dataspace-connectors.md).

## Related

- ODRL, the policy language that dataspaces and several signal profiles use: [usage signals](../usage-signals/README.md).
- Request-and-review flows that do this by hand: [gated-requests.md](gated-requests.md).
- Who issues the claims: [bot verification](../bot-verification/README.md).

## Further reading

- [Guide for using DPV with ODRL](https://w3c.github.io/dpv/guides/dpv-odrl).
- [Evaluation and Comparison Semantics for ODRL, arXiv 2509.05139](https://arxiv.org/pdf/2509.05139).

[^duo]: [The Data Use Ontology to streamline responsible access to human biomedical datasets, PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8591903/). Study. Checked 2026-10-02, not rechecked.
[^ga4gh-passport]: [GA4GH Passport standard for digital identity and access permissions, Cell Genomics](https://www.cell.com/cell-genomics/fulltext/S2666-979X(21)00037-9). Study. Checked 2026-10-02, not rechecked.
[^ga4gh-duri]: [GA4GH Data Use and Researcher ID work stream](https://ga4gh-duri.github.io/). Primary. Checked 2026-10-02, not rechecked.
[^duo-repo]: [EBISPOT/DUO (GitHub)](https://github.com/EBISPOT/DUO). Primary. Checked 2026-12-02.
