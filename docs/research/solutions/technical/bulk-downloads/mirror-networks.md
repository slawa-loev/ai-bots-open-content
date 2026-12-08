---
summary: "Several independent operators hold copies of the same content and serve it."
control: needs-bots
effort: sign-contract
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {availability: adds}
outcomes: [shared-defence]
side_effects: low
---
# Mirror networks

Family: [Bulk downloads](README.md) · Last checked: 2026-10-22

## What it is

Several independent operators hold copies of the same content and serve it. Existing networks were built for preservation or for sharing open dumps. None was built to serve bots at speed. This file records what they do, the trust problems a network faces, and who could run a bulk channel.

## Problems it addresses

- [Load](../../../problems.md#load)
- [No clean route](../../../problems.md#no-clean-route)

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Charters and polling protocols, not a shared standard | Below |
| Built | Yes: LOCKSS, Software Heritage, Wikimedia mirrors, Academic Torrents | Below |
| Used by hosts | Yes, by choice. For preservation and open dumps | Below |
| Followed by bots | Not found. Searched 2026-10-22. | |

## Effect

**Untested.** No evidence that a mirror cut bot load on the origin. Searched 2026-10-22. Software Heritage's operator docs list scraping of a mirror by AI bots as a concern for mirror hosts (seen in a search summary, page not opened).[^swh-mirror-planning]

Acts on: polite bots, if their operators choose to use a mirror. Existing networks were built for preservation or for sharing open dumps, and none was built to serve bots.

Openness: adds availability. A mirror adds a route to the content and limits nothing.

## Incentives

- **Hosts:** a mirror moves load off the origin. Costs are storage, bandwidth and, in a charter network, a formal agreement.
- **Mirror operators:** get content for their own users, or serve their community (Wikimedia mirror universities). No network found pays them.

## Existing networks

| Network | Model | Worth noting | Watch out |
|---------|-------|--------------|-----------|
| LOCKSS / CLOCKSS / Private LOCKSS Networks[^lockss] | Independent nodes each hold a copy. They poll each other on checksums and repair copies that disagree. CLOCKSS nodes use mutual TLS[^clockss]. | Integrity is checked across nodes, not trusted. | Built for preservation, not for serving bots at speed |
| Software Heritage mirrors[^swh-mirrors] | Three operating mirrors (ENEA, GRNET, Universität Duisburg-Essen), one announced. Operators sign an ethical charter, commit to at least three years, and replicate within hours (GRNET, September 2025[^swh-grnet]). | Charter-based admission, minimum commitment, bounded lag | Governance takes effort; each mirror is a formal agreement |
| Wikimedia dump mirrors[^wikimedia-mirrors] | Volunteer rsync mirrors (Umeå University, C3SL and others) | Low-ceremony mirroring of open dumps | No usage reporting; no takedown process across mirrors |
| Academic Torrents[^academic-torrents] | HTTP plus BitTorrent for research datasets. Cited cost for one large dataset: about USD 4 per download by torrent vs. about USD 424 by plain HTTP (paper[^academictorrents-paper]). | Peer distribution for very large open snapshots | Takedown: the About page says DMCA requests go through a Google form, with a public list of requests. It does not describe review or what happens to removed data. |
| arXiv bulk data | S3 requester-pays bucket[^arxiv-s3], plus Kaggle (a Google Cloud copy is unverified) | Downloader pays bandwidth | Only for those with a cloud account |
| OpenAlex, Wikimedia Enterprise, Common Crawl, CORE, BASE, OpenAIRE Graph, Europeana | See [data dumps](data-dumps.md) | | |
| Internet Archive | Serves copies; takes ordinary takedown requests. Lost *Hachette v. Internet Archive* (2nd Cir., September 2024) over controlled digital lending (Bloomberg Law[^bloomberg-ia]). | | Legal risk falls on whoever serves the copy. Mirrors must only carry what they may redistribute. |

No surveyed network has a published protocol for passing takedowns across operators.

## Trust problems in a decentralised channel

These arise mainly when several independent operators serve the same content. With one operator, most are simpler.

| Problem | Why it matters | Answers found | Precedent |
|---------|----------------|---------------|-----------|
| Faithful copies | A mirror could serve altered or stale files | A signed manifest (BagIt plus signature) from the origin. Checksums show integrity; only a signature shows the file came from the origin. | LOCKSS polling; signed package manifests |
| Honest usage reports | Give-back is shared out by reported usage; a node could inflate it | Nodes sign receipts; a central party cross-checks them against token issuance and samples origin logs | None complete; partly like COUNTER audits |
| Takedowns (copyright, GDPR, retraction, terms change) | Every copy must go, quickly | A signed takedown feed that nodes poll and confirm. Nodes that lag leave the directory. | None found |
| Revocation of bots | Nodes check tokens offline | Short token lifetimes; a signed revocation list; introspection for high-volume clients | OAuth introspection; certificate revocation lists |
| Redistribution beyond the licence | Mirroring a Taverne copy is a copyright breach | Nodes take only items flagged mirrorable; the flag comes from the licence, default "no" | Internet Archive case as warning |
| Who pays the nodes | Mirrors cost storage and bandwidth | Give-back in proportion to receipts; requester-pays for the largest snapshots | Wikimedia mirrors (in kind), arXiv (requester pays) |
| Node admission | Who may join | A mirror charter plus a technical conformance test | Software Heritage |
| Operator stops | Bots lose a channel | Minimum commitment in the charter; several nodes per collection; fall back to the origin | Software Heritage (three years) |

## Who could run a bulk channel

| Operator | Content | Why they would |
|----------|---------|----------------|
| A national operator such as SURF | Many repositories' open content (national bulk channel) | Protect member repositories; already runs research infrastructure |
| A large repository (DANS, a university) | Its own content | Move bulk load off its live service; keep control of its copy |
| A library or consortium (UKB, KB) | Digitised heritage, institutional output | Serve AI users on its own terms |
| An aggregator (CORE, OpenAIRE) | Content it already holds | Already serves bulk |
| A foreign counterpart (a NREN or national library) | Its own region's content | The same protocol works across borders |

## Limits and side effects

- Existing networks do not report usage or handle takedowns across operators.
- A central copy lags behind the origin; freshness needs change feeds ([harvesting protocols](harvesting-protocols.md)).
- Legal risk falls on whoever serves the copy.

## Related

- [Data dumps](data-dumps.md)
- [Harvesting protocols](harvesting-protocols.md)
- [Wikimedia Enterprise](../../agreements/give-back-schemes/wikimedia-enterprise.md)

## Further reading

- [LOCKSS technical manual (PLN wiki)](https://plnwiki.lockss.org/index.php?title=LOCKSS_Technical_Manual)
- [IPFS scientific data landscape guide](https://docs.ipfs.tech/how-to/scientific-data/landscape-guide/)

[^swh-mirror-planning]: [Software Heritage mirror operations: planning](https://docs.softwareheritage.org/_sources/sysadm/mirror-operations/planning.rst.txt). Primary, not opened (seen in a search summary on 2026-10-22).
[^lockss]: [LOCKSS polling and repair protocol (CLOCKSS)](https://documents.clockss.org/index.php/LOCKSS:_Polling_and_Repair_Protocol). Primary. Checked 2026-10-02, not rechecked.
[^clockss]: [Understanding CLOCKSS security](https://clockss.org/understanding-clockss-security/). Primary. Checked 2026-10-02, not rechecked.
[^swh-mirrors]: [Software Heritage mirrors](https://www.softwareheritage.org/mirrors/). Primary. Checked 2026-10-02, not rechecked.
[^swh-grnet]: [Software Heritage: GRNET mirror, September 2025](https://www.softwareheritage.org/2025/09/24/grnet-mirror/). Primary. Checked 2026-10-02, not rechecked.
[^wikimedia-mirrors]: [Wikimedia dump mirrors](https://dumps.wikimedia.org/mirrors.html). Primary. Checked 2026-10-02, not rechecked.
[^academictorrents-paper]: [Academic Torrents (arXiv 1603.04395)](https://arxiv.org/pdf/1603.04395). Study. Checked 2026-10-02, not rechecked.
[^arxiv-s3]: [bulk_data_s3 (arXiv info)](https://info.arxiv.org/help/bulk_data_s3.html). Primary. Checked 2026-10-22.
[^bloomberg-ia]: [Internet Archive copyright loss (Bloomberg Law)](https://news.bloomberglaw.com/ip-law/internet-archive-copyright-loss-will-hit-library-digital-lending). Secondary. Checked 2026-10-02, not rechecked.
[^academic-torrents]: [Academic Torrents: about](https://academictorrents.com/docs/about.html). Primary. Checked 2026-10-22.
