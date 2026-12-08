---
summary: "The host publishes the whole collection, or large parts of it, as files that anyone can download on a schedule."
control: needs-bots
effort: run-service
step: used-by-hosts
effect: no-effect
acts_on: [polite]
openness: {availability: adds}
outcomes: [sector-front-door]
side_effects: low
---
# Data dumps

Family: [Bulk downloads](README.md) · Last checked: 2026-10-22
Also in: [Wikimedia Enterprise](../../agreements/give-back-schemes/wikimedia-enterprise.md) (the paid tier next to the free dump)

## What it is

The host publishes the whole collection, or large parts of it, as files that anyone can download. The files are updated on a schedule. Some hosts keep a free dump and meter the live API (OpenAlex) or make downloaders pay the transfer cost (arXiv).

## Problems it addresses

- [Load](../../../problems.md#load)
- [Cost](../../../problems.md#cost)

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | No standard. Each host sets its own format and terms. | |
| Built | Yes, see the cases below | |
| Used by hosts | Yes, by choice. | Below |
| Followed by bots | Not found. Gutenberg was still scraped. Wikimedia says automated requests grow through "scraping, APIs, and bulk downloads" and gives no split between them (Wikimedia Diff, April 2025[^wikimedia-crawlers]). Evidence that operators switch from crawling to dumps: Not found. | Hellman[^hellman] |

## Effect

**No effect.** On its own, a dump did not stop scraping. Project Gutenberg's bulk files did not stop it: bots still make "a million requests". OAPEN was taken down "for a day or two" in 2025 by bots (Hellman[^hellman]). The only reported success, at Wikimedia, came together with blocking or a paid tier. See [README](README.md#analysis).

Acts on: polite bots, the ones that choose to use the dump. Bots that already crawl the human site often keep doing so (Gutenberg).

Openness: adds availability. A dump adds a route to the content and limits nothing.

## Incentives

- **Hosts:** move load off the live service. A free dump costs storage and bandwidth. The cost is often carried by a cloud programme or by the downloader.
- **Bot operators:** complete data, no crawling cost. They stay on the human site when the dump is stale, partial or does not carry what they want.

## Cases

| Host | What it offers | Note |
|------|----------------|------|
| Wikimedia | Free dumps, under fair use. Its 2026 plan includes steering developers to supported access channels, and it rate-limits large reusers of its public APIs while keeping them open. Volunteer rsync mirrors[^wikimedia-mirrors] carry them. In April 2025 it put structured Wikipedia JSON on Kaggle to discourage scraping (SiliconANGLE[^siliconangle]). | The clearest case of a dump built to keep AI load off the reader site. Paid tier: [Wikimedia Enterprise](../../agreements/give-back-schemes/wikimedia-enterprise.md) |
| OpenAlex | Free CC0 snapshot on S3[^openalex-snapshot], no key, no limits on the snapshot. The AWS Open Data programme pays the transfer. The hosted API needs a key and has usage-based pricing[^casrai-openalex] since February 2026, with a free daily allowance. | Meters the convenience API, never the open dump. Prices change; check before citing. Abstracts ship only as an inverted index "for legal reasons"[^openalex-work] |
| Crossref | Annual public data file[^crossref-snapshots] | Same logic for DOI metadata |
| arXiv | Requester-pays S3 bucket[^arxiv-s3], about 9.2 TB as of April 2025, growing about 100 GB a month, with PDFs and source files added roughly monthly. Full text is also on Kaggle as a periodic snapshot. A Google Cloud mirror and a September 2026 community upload, named in earlier notes, are unverified: arXiv's page mentions neither | The downloader pays the bandwidth. Only for those with a cloud account. |
| Project Gutenberg | Bulk files in its feeds directory, free | Did not stop scraping: bots still make "a million requests" (Hellman[^hellman]) |
| OAPEN | Bulk files and an API | Taken down "for a day or two" in 2025 by bots (Hellman[^hellman]) |
| Common Crawl | Free crawl data on AWS[^commoncrawl-aws]. Its terms name AI training as a covered use. It respects robots.txt, but an opt-out only affects future crawls. | Includes academic material. Under pressure from publishers over attribution and opt-outs (Mozilla Foundation[^mozilla-commoncrawl]) |
| CORE | Aggregates more than 10,000 repositories and journals, about 49 million full texts. Free API and data dump. Names LLM training as a supported use. As of November 2025, 431 million metadata records, an estimated 323 million free-to-read full-text links and 46 million full texts hosted by CORE (Wikipedia summary[^core-wikipedia]); CORE's own pages returned an error when opened). Free API with a key; better for registered users. | Funding and counts from secondary sources Funding: the Open University delivers CORE with support from Jisc (Open University[^core-blog]); a Microsoft funding role is unverified. (About CORE[^core], Scientific Data paper[^core-paper]) |
| BASE, OpenAIRE Graph, Europeana | OpenAIRE Graph dumps[^openaire-graph] (on Zenodo); Europeana CC0 metadata[^europeana-ftp] over FTP and OAI-PMH; BASE API[^base-api] | Metadata channels already exist. Europeana objects follow per-item rights, not CC0. |

## Limits and side effects

- A dump does not stop scraping of the human site by itself.
- Licence limits: a host may only dump what it may redistribute. Dumps of green open access or Taverne copies may breach copyright ([doc 12](../../../../gateway/12-content-scope-and-channel-network.md)).
- Pricing and customer details for OpenAlex change; check the source.

## Related

- [Wikimedia Enterprise](../../agreements/give-back-schemes/wikimedia-enterprise.md)
- [Harvesting protocols](harvesting-protocols.md)
- [Mirror networks](mirror-networks.md)
- [Making the site cheaper to crawl](../blocking-and-throttling/site-design.md)

## Further reading

- [The Entire arXiv in One Dataset (Thaki Cloud)](https://thakicloud.com/tech-blog/en/datasets/arxiv-complete-hf-dataset/)
- [arXiv Bulk Data Access (NCSU Libraries)](https://www.lib.ncsu.edu/text-and-data-mining/arxiv-bulk-data-access)
- [OpenAlex 2026 Roadmap](https://blog.openalex.org/openalex-2026-roadmap/)
- [Europeana licensing framework](https://pro.europeana.eu/page/europeana-licensing-framework)
- [CORE blog, Open Repositories 2025](https://blog.core.ac.uk/2025/07/01/core-at-open-repositories-2025-reflections-from-the-global-stage/)
- [Wikimedia Enterprise: protecting Wikipedia in the AI era](https://wikimediafoundation.org/news/2026/07/16/wikimedia-enterprise-protecting-wikipedia-ai/). Primary. Checked 2026-10-22.

[^wikimedia-crawlers]: [How crawlers impact the operations of the Wikimedia projects](https://diff.wikimedia.org/2025/04/01/how-crawlers-impact-the-operations-of-the-wikimedia-projects/). Primary. Checked 2026-10-22.
[^hellman]: [AI bots are destroying Open Access (Go To Hellman)](https://go-to-hellman.blogspot.com/2025/03/ai-bots-are-destroying-open-access.html?m=1). Secondary. Checked 2026-10-02, not rechecked.
[^wikimedia-mirrors]: [Wikimedia dump mirrors](https://dumps.wikimedia.org/mirrors.html). Primary. Checked 2026-10-02, not rechecked.
[^siliconangle]: [Wikipedia offers AI developers its article data on Kaggle (SiliconANGLE)](https://siliconangle.com/2025/04/17/wikipedia-offers-ai-developers-article-data-kaggle-stop-automated-scraping/). Secondary. Checked 2026-10-02, not rechecked.
[^openalex-snapshot]: [OpenAlex snapshot](https://help.openalex.org/access/snapshot/). Primary. Checked 2026-10-02, not rechecked.
[^casrai-openalex]: [OpenAlex API key now required (CASRAI)](https://casrai.org/news/openalex-api-keys-mandatory-usage-based-pricing-2026). Secondary. Checked 2026-10-02, not rechecked.
[^openalex-work]: [OpenAlex work object](https://help.openalex.org/api-entities/works/work-object). Primary. Checked 2026-10-06, not rechecked.
[^crossref-snapshots]: [Public data files and snapshots (Crossref)](https://www.crossref.org/documentation/retrieve-metadata/bulk-downloads/). Primary. Checked 2026-10-02, not rechecked.
[^arxiv-s3]: [arXiv bulk data on S3](https://info.arxiv.org/help/bulk_data_s3.html). Primary. Checked 2026-10-22.
[^commoncrawl-aws]: [Common Crawl on the AWS Open Data registry](https://registry.opendata.aws/commoncrawl/). Primary. Checked 2026-10-02, not rechecked.
[^mozilla-commoncrawl]: [Common Crawl and generative AI training data (Mozilla Foundation)](https://www.mozillafoundation.org/en/research/library/generative-ai-training-data/common-crawl/). Study. Checked 2026-10-02, not rechecked.
[^core-wikipedia]: [CORE (research service), Wikipedia](https://en.wikipedia.org/wiki/CORE_(research_service)). Secondary. Checked 2026-10-22.
[^core-blog]: [Making scientific knowledge more easily discoverable through CORE (Open University)](https://computing-research.open.ac.uk/impact-cases/making-scientific-knowledge-more-easily-and-freely-discoverable-through-core-ac-uk). Secondary. Checked 2026-10-22.
[^core]: [About CORE](https://core.ac.uk/about). Primary. Checked 2026-10-02, not rechecked.
[^core-paper]: [CORE Scientific Data paper](https://www.nature.com/articles/s41597-023-02208-w). Study. Checked 2026-10-02, not rechecked.
[^openaire-graph]: [OpenAIRE Graph full dumps](https://graph.openaire.eu/docs/downloads/full-graph/). Primary. Checked 2026-10-02, not rechecked.
[^europeana-ftp]: [Europeana FTP and OAI-PMH servers](https://europeana.atlassian.net/wiki/spaces/EF/pages/2324463617/Europeana+s+FTP+And+OAI-PMH+servers). Primary. Checked 2026-10-02, not rechecked.
[^base-api]: [BASE API](https://api.base-search.net/). Primary. Checked 2026-10-02, not rechecked.
