---
summary: "Protocols such as OAI-PMH and ResourceSync let a harvester copy a repository's records or files in an orderly way instead of crawling pages."
control: needs-bots
effort: change-config
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {availability: adds}
outcomes: [shared-defence]
side_effects: low
---
# Harvesting protocols

Family: [Bulk downloads](README.md) · Last checked: 2026-10-22
Also in: [Signposting](../licence-information/signposting.md) (typed links that tell a harvester where files and the licence are)

## What it is

Protocols that let a harvester copy a repository's records or files in an orderly way, instead of crawling pages. Some carry only metadata (OAI-PMH). Some sync the resources themselves (ResourceSync). Others move large files straight from storage (S3, Globus). Packaging formats describe what is in a snapshot (BagIt, RO-Crate, WARC, Croissant).

## Problems it addresses

- [Load](../../../problems.md#load)
- [No clean route](../../../problems.md#no-clean-route)

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes. All have written specs. | Table below |
| Built | Yes | Table below |
| Used by hosts | Yes. OAI-PMH nearly everywhere. ResourceSync and Signposting in DSpace, DSpace-CRIS and OJS. Dataverse, Pure and EPrints: Not found. | OpenAIRE[^openaire-rs] |
| Followed by bots | Not found. OAI-PMH is used by aggregators. Whether AI crawlers use any of these protocols: Not found. | |

## Effect

**Untested.** No evidence on bot load found. Searched 2026-10-22. The only data is on speed: in tests over 357 repositories OAI-PMH harvested 30-520 records/s and ResourceSync about 4 records/s with existing code (CORE, 2018, full paper not found).[^core-dumps]

Acts on: polite bots. OAI-PMH is used by aggregators. Whether AI crawlers use any of these protocols: not found.

Openness: adds availability. These protocols add a route to the content and limit nothing.

## Incentives

- **Hosts:** a well-behaved harvester needs fewer requests; the host serves them at lower cost than a crawl. Support is uneven across platforms, so the cost is the host's engineering time.
- **Bot operators:** one stable feed, less parsing. They need to build a harvester per protocol.

## The protocols

| Protocol | What it does | Support in Dutch-relevant platforms |
|----------|--------------|--------------------------------------|
| ResourceSync[^resourcesync] (ANSI/NISO Z39.99-2017) | Syncs the resources themselves, not just metadata, using sitemaps and change lists | DSpace (4Science, OpenAIRE work), DSpace-CRIS, OJS (OpenAIRE[^openaire-rs]). Dataverse: not found. The only mention is issue 900[^dataverse-issue-900] (2014), which suggested looking at ResourceSync and was closed in 2017 with "let's wait until we have user stories". EPrints: an early community effort in 2019 (a few scripts, per the EPrints mailing list) (source not found); no finished plugin found. Pure: Not found. Little used overall. |
| OAI-PMH (v2.0, 2002) | Metadata harvesting. Points to files but does not carry them. | Nearly every platform (DSpace, EPrints, Pure, Dataverse) (source not found). Zenodo offers it with the same 30 requests/min cap as its search API[^zenodo-limits]. arXiv offers it for its metadata (arXiv bulk data[^arxiv-bulk]); an earlier note that arXiv calls it the preferred way was not confirmed there. |
| [Signposting](../licence-information/signposting.md) | Typed `Link` headers from landing pages to files, licence and metadata | Zenodo, Dataverse, OJS, InvenioRDM, Pangaea, WorkflowHub (adopters[^signposting-adopters]) |
| Dataverse native API, S3 direct download, Globus | Bulk file transfer that bypasses the app server | Dataverse installations that turn it on (S3[^dataverse-bulk], Globus[^dataverse-globus]) |
| BagIt[^ro-crate] (RFC 8493) | Folder with a checksum manifest | Widely used in preservation |
| RO-Crate[^ro-crate] | JSON-LD description of a research object; can sit inside a BagIt bag | Growing (bioinformatics, digital humanities) |
| WARC / WACZ[^warc] (ISO 28500) | Web archive format and its browser-friendly zip | National libraries, Internet Archive |
| Croissant[^croissant-deem] | ML-ready dataset metadata, extends schema.org Dataset | Hugging Face, Kaggle, OpenML |
| S3 "requester pays" | The downloader pays transfer costs | arXiv bulk data (see [data dumps](data-dumps.md)) |
| BitTorrent / IPFS | Peer-to-peer distribution, content addressed by hash | Academic Torrents; IPFS science guide[^ipfs-guide] (see [mirror networks](mirror-networks.md)) |

## Limits and side effects

- Support is uneven. Check each platform before relying on a protocol.
- OAI-PMH carries metadata only.
- Peer-to-peer distribution is weak on usage reporting.

## Related

- [Signposting](../licence-information/signposting.md)
- [Data dumps](data-dumps.md)
- [Making the site cheaper to crawl](../blocking-and-throttling/site-design.md)

## Further reading

- [NISO announces updated ResourceSync specification](https://www.niso.org/press-releases/2017/02/niso-announces-updated-version-resourcesync-framework-specification)
- [DSpace pull request 2318 (ResourceSync)](https://github.com/DSpace/DSpace/pull/2318/files)
- [Dataverse issue 900](https://github.com/IQSS/dataverse/issues/900)
- [Dataverse big data administration](https://guides.dataverse.org/en/latest/admin/big-data-administration.html)
- [Open Archives Initiative Protocol for Metadata Harvesting (Metadata Standards Index)](https://msi.dublincore.org/standards/oai-pmh/)
- [COAR: Supporting the A in FAIR through Signposting](https://www.coar-repositories.org/news-updates/supporting-the-a-in-fair-improving-machine-access-to-repository-resources-through-the-adoption-of-signposting/)
- [Packaging research artefacts with RO-Crate](https://journals.sagepub.com/doi/10.3233/DS-210053)

[^openaire-rs]: [Signposting and ResourceSync are now implemented in DSpace, DSpace-CRIS and OJS (OpenAIRE)](https://www.openaire.eu/signposting-and-resourcesync-are-now-implemented-in-dspace-dspace-cris-and-ojs). Secondary. Checked 2026-10-02, not rechecked.
[^core-dumps]: [Increasing the speed of harvesting with on demand resource dumps (CORE blog, 2018)](https://blog.core.ac.uk/2018/03/17/increasing-the-speed-of-harvesting-with-on-demand-resource-dumps). Primary. Checked 2026-10-22.
[^resourcesync]: [ResourceSync (NISO)](https://www.niso.org/standards-committees/resourcesync). Primary. Checked 2026-10-02, not rechecked.
[^dataverse-issue-900]: [Webhook for applications using the Data Deposit API (IQSS/dataverse issue 900, GitHub, 2 September 2014)](https://github.com/IQSS/dataverse/issues/900). Primary. Checked 2026-12-02.
[^zenodo-limits]: [Zenodo: new rate limits to the search API (Zenodo blog, 25 November 2025)](https://blog.zenodo.org/2025/11/25/2025-11-14-search-api-updates/). Primary. Checked 2026-10-22.
[^arxiv-bulk]: [arXiv bulk data access](https://info.arxiv.org/help/bulk_data.html). Primary. Checked 2026-10-22.
[^signposting-adopters]: [FAIR Signposting adopters](https://signposting.org/adopters/). Primary. Checked 2026-10-02, not rechecked.
[^dataverse-bulk]: [Dataverse big data support](https://guides.dataverse.org/en/latest/developers/big-data-support.html). Primary. Checked 2026-10-02, not rechecked.
[^dataverse-globus]: [Dataverse Globus transfer API](https://guides.dataverse.org/en/latest/developers/globus-api.html). Primary. Checked 2026-10-02, not rechecked.
[^ro-crate]: [RO-Crate 1.2 specification, structure](https://www.researchobject.org/ro-crate/specification/1.2/structure). Primary. Checked 2026-10-02, not rechecked.
[^warc]: [WARC file format (Library of Congress)](https://www.loc.gov/preservation/digital/formats/fdd/fdd000236.shtml). Primary. Checked 2026-10-02, not rechecked.
[^croissant-deem]: [Croissant (ACM DEEM 2024)](https://dl.acm.org/doi/10.1145/3650203.3663326). Study. Checked 2026-10-02, not rechecked.
[^ipfs-guide]: [IPFS scientific data landscape guide](https://docs.ipfs.tech/how-to/scientific-data/landscape-guide/). Primary. Checked 2026-10-02, not rechecked.
