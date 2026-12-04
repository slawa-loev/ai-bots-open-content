# Bulk downloads

Category: [Technical](../README.md) · Last checked: 2026-10-22

## What this family does

A host offers the content in bulk, in a form that is cheap to serve and easy to take: a data dump, a harvesting feed or a mirror. The idea is that a bot with a better route to the content has less reason to crawl the human site.

## Solutions

| Solution | Problems | Highest step reached | Where it is used |
|----------|----------|----------------------|------------------|
| [Data dumps](data-dumps.md) | [Load](../../../problems.md#load), [Cost](../../../problems.md#cost) | Used by hosts. Reduced scraping only together with blocking or a paid tier (Wikimedia). Did not stop scraping at Project Gutenberg.[^hellman] | Wikimedia, OpenAlex, Crossref, arXiv, Project Gutenberg, OAPEN, Common Crawl, CORE (see [data dumps](data-dumps.md) for sources) |
| [Harvesting protocols](harvesting-protocols.md) | [Load](../../../problems.md#load), [No clean route](../../../problems.md#no-clean-route) | Used by hosts | OAI-PMH nearly everywhere (source not found); ResourceSync in DSpace and OJS[^openaire-rs] |
| [Mirror networks](mirror-networks.md) | [Load](../../../problems.md#load), [No clean route](../../../problems.md#no-clean-route) | Used by hosts (for preservation, not for serving bots) | LOCKSS,[^lockss] Software Heritage,[^swh-mirrors] Wikimedia mirrors,[^wikimedia-mirrors] Academic Torrents[^academic-torrents] |
| [Ready-made corpora](ready-made-corpora.md) | [No clean route](../../../problems.md#no-clean-route) | Built | Common Pile,[^common-pile] Common Corpus,[^common-corpus] Institutional Books,[^institutional-books] BigScience ROOTS[^roots] |

## Analysis

**Does a dump reduce scraping?** Not on its own.

- Project Gutenberg offers its files through "one click on a file in its feeds directory", and bots still make "a million requests". OAPEN was taken down "for a day or two".[^hellman]
- Wikimedia is the one case with reported success. It combines discouraging scraping, free dumps and a [paid Enterprise tier](../../agreements/give-back-schemes/wikimedia-enterprise.md).[^wikimedia-crawlers][^wmf-2026][^siliconangle] Read the Docs, which reports a cut by blocking,[^rtd] had no dump (see [CDN bot management](../blocking-and-throttling/cdn-bot-management.md)) (source not found for "had no dump"). "Success" here is a reading of the reports, not a measurement.
- So a bulk route reduced scraping only where it came with blocking ([blocking and throttling](../blocking-and-throttling/README.md)) or a managed tier.

**By choice or default.** Hosts choose to publish dumps. Bots that already crawl the human site often keep doing so (Gutenberg). Whether any bot operator switched from crawling to a dump: Not found.[^no-switch]

**Incentives.** Hosts gain when load moves off the live service. Bot operators gain from cleaner, complete data and no crawling cost, but only if the bulk route is easier than crawling. Metered APIs next to a free snapshot (OpenAlex) push heavy users to the snapshot.[^openalex-snapshot][^casrai-openalex] This is a judgement, not a measurement.

**Where it fits the existing content.** "Freely available" is not the same as "mirrorable": gold open access and open datasets may be copied; green open access and Taverne copies are free to read but not to redistribute ([doc 12](../../../../gateway/12-content-scope-and-channel-network.md)). This is the project's reading of the licences, not a legal opinion.

**What is missing.** No surveyed mirror network has a published protocol for passing takedowns across operators (see [mirror networks](mirror-networks.md)).[^no-takedown-protocol] Support for ResourceSync is uneven across platforms.[^openaire-rs]

## For the gateway

- Dumps and channels do not replace edge defences. A bulk file alone did not stop scraping at Gutenberg, so the redirect and the edge rule work together ([doc 15](../../../../gateway/15-bot-groups-and-crawl-scale.md)).
- Start with one bulk operator (for example SURF) and clearly mirrorable content: CC0 and CC BY datasets, gold open access. Leave green open access files at the origin until a legal check on hosting on behalf is done. Records for every item stay on hold ([doc 12](../../../../gateway/12-content-scope-and-channel-network.md)).
- Point to existing channels before building new ones: Dataverse S3 and Globus,[^dataverse-bulk] CORE,[^core] the OpenAIRE Graph[^openaire-graph] and OpenAlex[^openalex-snapshot] already serve bulk.
- Keep the manifest, receipt, takedown feed and directory entry formats open so others can run channels later.

## Further reading

- [COAR: Dealing with bots](https://dealing-with-bots.coar-repositories.org/)
- [Repository Discoverability Implementation Guide (COAR)](https://coar-repositories.org/repository-discoverability-implementation-guide/)

[^hellman]: [AI bots are destroying Open Access (Go To Hellman)](https://go-to-hellman.blogspot.com/2025/03/ai-bots-are-destroying-open-access.html?m=1). Secondary. Checked 2026-10-02, not rechecked.
[^wikimedia-crawlers]: [How crawlers impact the operations of the Wikimedia projects (Wikimedia Diff, April 2025)](https://diff.wikimedia.org/2025/04/01/how-crawlers-impact-the-operations-of-the-wikimedia-projects/). Primary. Checked 2026-10-22.
[^wmf-2026]: [Wikimedia Enterprise: protecting Wikipedia in the AI era (Wikimedia Foundation, 16 July 2026)](https://wikimediafoundation.org/news/2026/07/16/wikimedia-enterprise-protecting-wikipedia-ai/). Primary. Checked 2026-10-22.
[^siliconangle]: [Wikipedia offers AI developers its article data on Kaggle (SiliconANGLE, 17 April 2025)](https://siliconangle.com/2025/04/17/wikipedia-offers-ai-developers-article-data-kaggle-stop-automated-scraping/). Secondary. Checked 2026-10-02, not rechecked.
[^rtd]: [AI crawlers need to be more respectful (Read the Docs, 2024)](https://about.readthedocs.com/blog/2024/07/ai-crawlers-abuse/). Primary. Checked 2026-10-02, not rechecked.
[^openalex-snapshot]: [OpenAlex snapshot](https://help.openalex.org/access/snapshot/). Primary. Checked 2026-10-02, not rechecked.
[^casrai-openalex]: [OpenAlex API key now required (CASRAI)](https://casrai.org/news/openalex-api-keys-mandatory-usage-based-pricing-2026). Secondary. Checked 2026-10-02, not rechecked.
[^openaire-rs]: [Signposting and ResourceSync are now implemented in DSpace, DSpace-CRIS and OJS (OpenAIRE)](https://www.openaire.eu/signposting-and-resourcesync-are-now-implemented-in-dspace-dspace-cris-and-ojs). Secondary. Checked 2026-10-02, not rechecked.
[^lockss]: [LOCKSS polling and repair protocol (CLOCKSS)](https://documents.clockss.org/index.php/LOCKSS:_Polling_and_Repair_Protocol). Primary. Checked 2026-10-02, not rechecked.
[^swh-mirrors]: [Software Heritage mirrors](https://www.softwareheritage.org/mirrors/). Primary. Checked 2026-10-02, not rechecked.
[^wikimedia-mirrors]: [Wikimedia dump mirrors](https://dumps.wikimedia.org/mirrors.html). Primary. Checked 2026-10-02, not rechecked.
[^academic-torrents]: [Academic Torrents: about](https://academictorrents.com/docs/about.html). Primary. Checked 2026-10-22.
[^common-pile]: [The Common Pile v0.1 (EleutherAI)](https://blog.eleuther.ai/common-pile/). Primary. Checked 2026-10-02, not rechecked.
[^common-corpus]: [Common Corpus (Pleias, Hugging Face)](https://huggingface.co/datasets/PleIAs/common_corpus). Primary. Checked 2026-10-22.
[^institutional-books]: [Institutional Books 1.0 (arXiv)](https://arxiv.org/pdf/2506.08300). Study. Checked 2026-10-02, not rechecked.
[^roots]: [The BigScience ROOTS Corpus (arXiv)](https://arxiv.org/pdf/2303.03915). Study. Checked 2026-10-02, not rechecked.
[^dataverse-bulk]: [Dataverse big data support](https://guides.dataverse.org/en/latest/developers/big-data-support.html). Primary. Checked 2026-10-02, not rechecked.
[^core]: [About CORE](https://core.ac.uk/about). Primary. Checked 2026-10-02, not rechecked.
[^openaire-graph]: [OpenAIRE Graph full dumps](https://graph.openaire.eu/docs/downloads/full-graph/). Primary. Checked 2026-10-02, not rechecked.
[^no-switch]: Not found. Searched 2026-10-22. Recorded in [Data dumps](data-dumps.md).
[^no-takedown-protocol]: Not found. Searched 2026-10-22. Recorded in [Mirror networks](mirror-networks.md).
