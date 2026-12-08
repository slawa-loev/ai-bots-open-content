---
summary: "FAIR Signposting adds typed HTTP Link headers to a landing page so that a harvester finds the licence, the metadata and the files without parsing HTML."
control: needs-bots
effort: change-config
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {}
outcomes: []
side_effects: low
---
# FAIR Signposting

Family: [Licence information](README.md) · Last checked: 2026-10-22
Also in: [Bulk downloads](../bulk-downloads/README.md) (how a harvester finds files without parsing HTML)

## What it is

Typed HTTP `Link` headers on a landing page: `license`, `describedby`, `cite-as`, `item`. A harvester reads them without parsing HTML, and finds the licence, the metadata and the files (FAIR Signposting profile[^signposting]).

## Problems it addresses

- [Setting the rules](../../../problems.md#setting-the-rules): the licence per item in a place a machine looks first.
- [Load](../../../problems.md#load): a harvester that finds files directly needs fewer requests.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes, a profile. | signposting.org/FAIR[^signposting] |
| Built | Yes. The adopters page[^signposting-adopters] names Zenodo, Dataverse, Open Journal Systems, InvenioRDM, Pangaea, WorkflowHub, DSpace 7, DSpace-CRIS, Dryad, figshare, HAL Open Science and Digital Repository Ireland. | signposting.org adopters[^signposting-adopters] |
| Used by hosts | Yes, by choice and by vendor default. Growing. Chosen by repository platforms (see above). Fairdata Etsin has delivered it in production since June 2026 (post of 10 Sep 2026), enabled automatically for all datasets. It deviates from the profile: licence links point to Fairdata code-list URIs, not SPDX, some datasets have more than one licence link, and there are no `item` links. In the KonsortSWD report, the GESIS FAIR score rose from 43% to 88% (LIfBi from 41% to 100%) after adoption, measured with F-UJI on FsF metrics v0.8. The page gives no measurement date and does not say whether these are overall or per-metric scores. | Fairdata Etsin[^etsin], KonsortSWD report[^konsortswd] |
| Followed by bots | Not found. It is built for harvesters, not for AI crawlers. | |

## Effect

**Untested.** For the licence terms nothing in writing shows an effect: it points to a licence and metadata and does not say what use is allowed. For findability, the KonsortSWD report gives a rise of the GESIS FAIR score from 43% to 88%.[^konsortswd]

Acts on: polite bots. It is built for harvesters, which read the headers to find the licence, the metadata and the files. No source says an AI crawler reads it.

Openness: none. It points to the licence, the metadata and the files in headers, and it sets no terms and no limits.

## Incentives

- **Hosts:** better findability and fewer requests from harvesters.
- **Bot operators:** none found. It is built for harvesters, and no source says an AI crawler reads it.

## Limits and side effects

- It points to a licence. It does not say what use the licence allows.
- Some sites link their own code lists, not SPDX, so the licence has to be normalised before comparing. Fairdata Etsin is one example (Fairdata.fi[^etsin]).

## Related

- [Licence fields](licence-fields.md): what the `license` link points to.
- [Bulk downloads](../bulk-downloads/README.md).

## Further reading

None.

[^signposting]: [FAIR Signposting Profile](https://signposting.org/FAIR/). Primary. Checked 2026-10-22.
[^signposting-adopters]: [Signposting adopters](https://signposting.org/adopters/). Primary. Checked 2026-10-22.
[^etsin]: [Etsin now supports Signposting, Fairdata.fi](https://www.fairdata.fi/en/etsin-now-supports-signposting/). Primary. Checked 2026-10-22.
[^konsortswd]: [Improving Research Data findability with FAIR Signposting, KonsortSWD data centers (Zenodo)](https://zenodo.org/records/17151838). Study. Checked 2026-10-22.
