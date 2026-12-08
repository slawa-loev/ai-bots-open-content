---
summary: "Licence schemes and helpers, such as the CLARIN categories, ELRA licences and DALICC, that label language data and text corpora with terms of use."
control: host
effort: sign-contract
step: used-by-hosts
effect: untested
acts_on: [people]
openness: {rights: restricts}
outcomes: []
side_effects: low
---
# Language resource licences

Family: [Licence information](README.md) · Last checked: 2026-10-22
Also in: none

## What it is

Licence schemes and helpers used for language data and text corpora.

- **CLARIN PUB / ACA / RES:** public, academic-only and restricted. ACA means academic use only. The CLARIN Category Calculator is a question-based helper; its result is a label, not a machine-readable policy (Kielipankki[^kielipankki], CLARIN licensing framework[^clarin]). Per Kielipankki, ACA is limited to research use without a separate permission request, and RES "require[s] permission from the rights holder": users authenticate and send an application, which may include a research plan. The page does not mention a signed agreement.
- **ELRA / ELDA and META-SHARE:** their own licences and a License Wizard (ACL Anthology L16-1718[^elra-wizard]).
- **European Language Grid (ELG):** federates discovery but does not normalise licences (overview, arXiv:2003.13551[^elg-overview]).
- **DALICC:** a library of licences, modelled as ODRL policies. Its README now counts 581 records, of which 290 are ports, translations or editions, so 291 distinct licences (the earlier "344" is out of date). The 2018 paper describes a wizard that checks licence compatibility; it was not confirmed that it emits ODRL. The licence records themselves are ODRL. The API and website are developed privately and dalicc.net redirects to the API documentation. It is the closest existing tool that turns answers into ODRL (paper[^dalicc], code[^dalicc-repo]).
- **Data Provenance Explorer** (the Data Provenance Initiative): audited more than 1,800 text datasets and reports licence omission of 70%+ and error rates of 50%+ on popular hosting sites (arXiv:2310.16787[^dpi]).

"Licentia" appeared in project notes. It could not be verified.

## Problems it addresses

- [Setting the rules](../../../problems.md#setting-the-rules) and [no clean route](../../../problems.md#no-clean-route).

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes. CLARIN categories, ELRA licences, DALICC library. | Links above |
| Built | Yes. Wizards and a calculator exist. | Links above |
| Used by hosts | Yes. Sector norm in language-data infrastructures (CLARIN centres such as Kielipankki). Human-facing. No count found. | Kielipankki[^kielipankki] |
| Followed by bots | Not found. | |

## Effect

**Untested.** No source measures what these licences change. The audit above found the metadata inconsistent on popular dataset hosting sites.[^dpi]

Acts on: people. The categories are human-facing and give users a one-glance answer. For restricted (RES) resources, users authenticate and send an application.

Openness: restricts rights. The licence categories set what users may do with a resource, and restricted ones need an application. The server still answers as before.

## Incentives

- **Hosts:** the categories give users a one-glance answer.
- **Bot operators:** none found. No source says a crawler reads these categories.

## Limits and side effects

- The sector lags publishing: no CLARIN or ELRA entry was found on the TDMRep adopters list (unverified absence: one list checked, no site scan).
- The terms are in licence text; no tool checks them.
- ACA maps onto an ODRL permission constrained to `dpv:AcademicResearch`; see the [ODRL side note](README.md#side-note-odrl-dpv-and-the-data-spaces-profile).

## Related

- [Licence fields](licence-fields.md), [AI-specific licences](ai-specific-licences.md).

## Further reading

- [ELRA Catalogue search (licence facets)](https://catalog.elda.org/en-us/repository/search/).
- [CLARIAH-NL, Onderzoeksfaciliteiten](https://www.onderzoeksfaciliteiten.nl/en/facilities/clariah-nl).

[^kielipankki]: [CLARIN License Categories, Kielipankki](https://www.kielipankki.fi/support/clarin-lc/). Primary. Checked 2026-10-22.
[^clarin]: [CLARIN Licensing Framework](https://www.clarin.eu/content/clarin-licensing-framework). Primary. Checked 2026-10-02.
[^elra-wizard]: [The ELRA License Wizard, ACL Anthology L16-1718](https://aclanthology.org/L16-1718/). Study. Checked 2026-10-02.
[^elg-overview]: [European Language Grid: An Overview, arXiv:2003.13551](https://arxiv.org/pdf/2003.13551). Study. Checked 2026-10-02.
[^dalicc]: [DALICC: A Framework for Publishing and Consuming Data Assets Legally](https://ceur-ws.org/Vol-2198/paper_114.pdf). Study. Checked 2026-10-02.
[^dalicc-repo]: [dalicc/dalicc](https://github.com/dalicc/dalicc). Primary (code). Checked 2026-10-22.
[^dpi]: [The Data Provenance Initiative, arXiv:2310.16787](https://arxiv.org/abs/2310.16787). Study. Checked 2026-10-22 (abstract).
