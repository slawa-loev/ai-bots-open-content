---
summary: "Fields on scholarly records, such as DataCite rights and Crossref license_ref, that say under which licence a work or dataset is shared."
control: needs-bots
effort: change-config
step: used-by-hosts
effect: no-effect
acts_on: [polite]
openness: {}
outcomes: []
side_effects: low
---
# Licence fields in scholarly infrastructure

Family: [Licence information](README.md) · Last checked: 2026-10-22
Also in: none

## What it is

Fields on records that say under which licence a work or dataset is shared. A tool that finds a DOI or a landing page can read them. They say little about AI use.

| Source | What it carries |
|--------|-----------------|
| DataCite `rights` and `rightsIdentifier`[^datacite-rights] | An SPDX licence code (for example `CC-BY-4.0`) |
| Crossref `license_ref`[^crossref-license] with `applies_to="tdm"` | A licence for the text-and-data-mining version of a work |
| schema.org `license` | One licence URL |
| DCAT-AP[^dcat-3] `dct:license` and `odrl:hasPolicy` | A licence document, plus a full ODRL policy (DCAT issue #155[^dcat-odrl]). See [side note on ODRL](README.md#side-note-odrl-dpv-and-the-data-spaces-profile). |
| Dataverse | A standard licence, custom terms of use, terms of access for restricted files, and the Guestbook (guides[^dataverse-guides], licences[^dataverse-licences]). The Guestbook can collect account details (username, name, affiliation) and custom questions such as "What do you plan to use this data for?" when someone downloads or requests access (Dataverse guide[^dataverse-guestbooks]). |

## Problems it addresses

- [Setting the rules](../../../problems.md#setting-the-rules) and [no clean route](../../../problems.md#no-clean-route): unclear or conflicting terms.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes, in each schema. | Links above |
| Built | Yes. Registries and repositories carry the fields. | Links above |
| Used by hosts | Yes. The fields exist and repositories carry them, but no count was found of how many DataCite or Crossref records fill them in. Not found. DataCite shows per-repository licence charts and counts a missing licence as "unknown" (DataCite support[^datacite-licence-source], seen only in a search summary). Crossref's TDM licence use is not measured here; its click-through service ended with 2 publishers (below). The Data Provenance Initiative reports licence omission of 70%+ and error rates of 50%+ on popular dataset hosting sites. The mapping from DCAT-AP to schema.org is published. | DCAT-AP to schema.org[^dcat-schema-mapping], Data Provenance Initiative, arXiv:2310.16787[^dpi] |
| Followed by bots | Not found. Searched 2026-10-22. No source says an AI crawler reads these fields. | |

## Effect

**No effect.** GLAM-E Lab[^glame] (June 2025) found no sign that bots behave differently for openly licensed collections. The Data Provenance Initiative[^dpi-nature] found licence metadata deeply inconsistent across more than 1,800 text datasets ([language resource licences](language-resource-licences.md)).

Acts on: polite bots, if their operators choose to read the fields. No source says an AI crawler reads these fields, and the fields give a human reader the answer without stopping anyone.

Openness: none. The fields tell a reader which licence applies and add no limit of their own.

## Incentives

- **Hosts:** the fields are part of normal metadata work and give a human reader the answer.
- **Bot operators:** none found. No source says an AI crawler reads these fields.

## Limits and side effects

- The licence code does not say whether AI training is allowed. Crossref's `applies_to="tdm"` is the one field that names mining.
- schema.org `license` takes one URL, so it loses detail if used alone.
- The Dataverse Guestbook can ask for purpose. The guide describes recording it and describes no check against a policy, and does not say whether the download continues after the form (unverified).
- **Crossref's TDM click-through failed.** Crossref's token service for TDM licences (launched May 2014) kept only 2 publishers, and fewer than 300 tokens were issued; Crossref said on 21 Aug 2020 it would retire the click-through in December 2020 (Crossref blog[^crossref-tdm]). That post does not mention `license_ref` or `applies_to`, which stay in member metadata. It failed for lack of demand, so better technology alone did not drive adoption.

## Related

- [Signposting](signposting.md): finding the licence by a header, not by parsing a page.
- [TDMRep](../usage-signals/tdmrep.md): a mining flag next to the licence.
- [Croissant](croissant.md): licence and responsible-AI fields on ML datasets.

## Further reading

- [w3c/dx-dcat issue #154, Rights, licences, access and policy in DCAT](https://github.com/w3c/dx-dcat/issues/154).

[^datacite-rights]: [DataCite Metadata Schema 4.6: Rights](https://datacite-metadata-schema.readthedocs.io/en/4.6/properties/rights/). Primary. Checked 2026-10-02.
[^crossref-license]: [Crossref: License information](https://www.crossref.org/documentation/schema-library/markup-guide-metadata-segments/license-information/). Primary. Checked 2026-10-02.
[^dcat-3]: [DCAT version 3, W3C](https://www.w3.org/TR/vocab-dcat-3/). Primary. Checked 2026-10-02.
[^dcat-odrl]: [w3c/dx-dcat issue #155, How to use ODRL in DCAT?](https://github.com/w3c/dx-dcat/issues/155). Secondary. Checked 2026-10-02.
[^dataverse-guides]: [Dataverse: Dataset + File Management](https://guides.dataverse.org/en/latest/user/dataset-management.html). Primary. Checked 2026-10-22.
[^dataverse-licences]: [Dataverse: Licenses](https://dataverse.org/book/licenses). Primary. Checked 2026-10-02, not rechecked.
[^dataverse-guestbooks]: [Dataverse: Dataverse Collection Management, guestbooks](https://guides.dataverse.org/en/latest/user/dataverse-management.html). Primary. Checked 2026-10-22.
[^datacite-licence-source]: [Where does the license information come from in DataCite Commons? (DataCite support, updated 7 August 2026)](https://support.datacite.org/docs/where-does-the-license-information-come-from-in-datacite-commons). Primary. Checked 2026-12-02.
[^dcat-schema-mapping]: [DCAT-AP to Schema.org mapping](https://ec-jrc.github.io/dcat-ap-to-schema-org/). Primary. Checked 2026-10-02.
[^dpi]: [The Data Provenance Initiative (Longpre et al., arXiv:2310.16787)](https://arxiv.org/abs/2310.16787). Study. Checked 2026-10-22 (abstract).
[^glame]: [GLAM-E Lab, June 2025](https://www.glamelab.org/files/Are_AI_Bots_Knocking_Cultural_Heritage_Offline.pdf). Study. Checked 2026-10-02.
[^dpi-nature]: [The Data Provenance Initiative, Nature Machine Intelligence](https://www.nature.com/articles/s42256-024-00878-8). Study. Not opened (paywall redirect); figures from the [arXiv abstract](https://arxiv.org/abs/2310.16787), checked 2026-10-22.
[^crossref-tdm]: [Crossref, Evolving our support for text-and-data mining](https://www.crossref.org/blog/evolving-our-support-for-text-and-data-mining/). Primary. Checked 2026-10-22.
