# 12 · Content scope and the channel network

Date updated: 2026-10-08
Stack layers: L0 (licences), L5 (channels), L7 (origin), L8 (usage reports), L9 (takedown, give-back)

## Short version

- **"Freely available" is not the same as "mirrorable".**
  - Gold open access (CC BY), open datasets (CC0, CC BY), public-domain heritage and open metadata may be copied and served by others.
  - Green open access and Taverne copies are free to read but not free to redistribute. Their files stay at the origin, where a checked-in bot gets the rate for token holders and other bots get the repository's edge rule ([09](09-target-architecture.md)).
- **On hold: records for every item, and collections per item (P9–P11 in the [direction tracker](direction.md)).** The idea was that the channel keeps each item's record (metadata, abstract, a small page or JSON). Each item would join a collection by its own licence field, because file URLs such as `/bitstreams/<uuid>/download` do not show the licence. Both wait for the traffic-split measurement at one real repository. Whether the channel may copy records depends on each repository's metadata licence, and abstracts need care (L5 in [11](11-open-questions-risks-and-decisions.md)). Today a collection is a class of terms in the terms file, and the channel keeps files only where the licence allows.
  - Licensed library content (e-journals, e-books, public library lending) is out of scope.
- **The protocols for a bulk channel exist.** ResourceSync (NISO Z39.99) and OAI-PMH for harvesting; BagIt, RO-Crate and WARC/WACZ for packaging; S3 and Globus for bulk transfer; FAIR Signposting and Croissant for machine-readable links and metadata. **Support across Dutch repository platforms is uneven:** confirmed in DSpace and OJS, not confirmed in Dataverse, Pure or EPrints. Budget for that.
- **Start with one operator: SURF.** A central SURF bulk channel for clearly open content is simpler than a network. One operator means one copy to take down, one source of usage reports and one party to hold to account. Most trust problems below only appear when several operators serve the same content (stage 4 in [09](09-target-architecture.md)).
- **SURF may only mirror what the licence allows,** unless it hosts on a repository's behalf under an agreement. Whether hosting on behalf covers green open access and Taverne copies needs a legal check.
- **Multi-operator mirror networks exist,** for later. Models range from cryptographic (LOCKSS's polling and repair protocol) to contractual (Software Heritage's mirror charter). If a Dutch network is ever wanted, the **charter model plus signed manifests** is the realistic start.
- **No surveyed network has a published protocol for passing takedowns across operators.** An open network would have to define one. With SURF as the only bulk operator, a simple takedown feed from origin to SURF is enough.
- **"Free bulk data plus paid better service" already works elsewhere.**
  - Wikimedia Enterprise sells snapshots and live feeds to AI companies.
  - OpenAlex keeps a free CC0 snapshot next to a paid, fresher API.
  - arXiv makes bulk downloaders pay the bandwidth ("requester pays").

  These are the closest models for DAB's give-back.
- **Not everyone wants to broker.** The KB restricts commercial AI training on its collections. Terms must allow "prohibit" as well as "permit with give-back".

## Content types and what each allows

| Content | Typical rights | Bulk channel (mirror)? | Origin with token? | Note |
|---------|----------------|-------------|-----------------------|------|
| Gold open access articles | CC BY | Yes | Yes | Attribution is declared and not checked |
| Diamond open access journals (OJS) | Mostly CC BY, sometimes BY-NC | Yes, per licence | Yes | OJS supports ResourceSync and Signposting (OpenAIRE announcement, below) |
| Green open access, publisher allows self-archiving | Publisher terms; often no reuse licence | **No**, unless the licence allows | Yes | Free to read only |
| Taverne copies (Auteurswet Art. 25fa) | Copyright stays with the rights holder; the author may share "after a reasonable period"; the statute sets no number, and six months is the usual reading in practice ([EU copyright and TDM](../research/context/eu-copyright-tdm.md)) | **No** | Yes | The amendment gives the author a right to share. It gives third parties no right to redistribute |
| Theses and dissertations | Mixed; often all rights reserved | Per item | Yes | Check each repository |
| Datasets, CC0 or CC BY | Open | Yes | Yes | Large files: S3 or Globus instead of HTTP through the app |
| Datasets, CC BY-NC or custom | Restricted reuse | Only if the terms allow | Yes | Commercial use per provider terms |
| Datasets with personal data, even if "open" | GDPR applies | **No** | Per provider | Provider decides ([personal data](../research/context/personal-data.md)) |
| Public-domain digitised heritage | Public domain; the institution may set terms of use | If the institution agrees | Yes | KB restricts commercial AI training on its collections |
| Metadata (DataCite, OpenAIRE, Europeana) | Mostly CC0 | Yes | Yes | Already widely mirrored |
| Records of any item above (metadata, abstract) | Per repository's metadata licence; abstracts may be the author's or publisher's | **On hold** (P10). If built: where the metadata licence allows; abstracts after a check | Yes | OpenAlex ships abstracts only as an inverted index, "for legal reasons" ([data dumps](../research/solutions/technical/bulk-downloads/data-dumps.md)) |
| Landing pages | As the record | **On hold** (P11). Static copies would let the edge redirect page requests too | Yes | Wait for the traffic-split measurement |
| Search result pages, facets | — | No | Disallowed for bots | Offer a full item list or sitemap instead |
| Licensed library content | Contract | No | No | Out of scope |

In the design, the content index ([09](09-target-architecture.md)) carries a "mirrorable" flag, and it defaults to "no" when the licence is unknown. The bulk channel may only take content of items with the flag set. On hold with P9: deriving the collection per item from its licence field. For the report: terms can attach to each item through RSL's per-resource attachment (an HTTP `Link` header with `rel="license"`, or an HTML `<link rel="license">`) as well as through URL patterns in one RSL document. Per-item `Link rel=license` is recommended in the report but not built ([signposting](../research/solutions/technical/licence-information/signposting.md)).

## Protocols for a bulk channel

| Protocol | What it does | Support in Dutch-relevant platforms | Use in the DAB channel network |
|----------|--------------|-------------------------------------|---------------------------------|
| **ResourceSync** (ANSI/NISO Z39.99-2017) | Syncs the resources themselves as well as metadata, using sitemaps and change lists | DSpace (4Science, OpenAIRE work), DSpace-CRIS, OJS. Dataverse: not confirmed. Pure and EPrints: not found. | First choice for the bulk channel to harvest and for bots to follow changes ("change feed") |
| **OAI-PMH** | Metadata harvesting | Nearly every platform (DSpace, EPrints, Pure, Dataverse) | Fallback discovery; points to files but does not carry them |
| **FAIR Signposting** | Typed HTTP links from landing pages to files, licence and metadata | Zenodo, Dataverse, OJS, InvenioRDM, Pangaea, WorkflowHub | How the bulk channel finds files and the licence per item |
| **Dataverse native API, S3 direct download, Globus** | Bulk file transfer that bypasses the app server | Dataverse installations that turn it on | The Dataverse-native bulk channel; DAB points tokened bots to it |
| **BagIt** (RFC 8493) | Folder with a checksum manifest | Widely used in preservation | Snapshot packaging; the manifest is what the origin signs |
| **RO-Crate** | JSON-LD description of a research object; can sit inside a BagIt bag | Growing (bioinformatics, digital humanities) | Metadata inside a snapshot |
| **WARC / WACZ** (ISO 28500) | Web archive format and its browser-friendly zip | National libraries, Internet Archive | For web-born collections and landing pages |
| **Croissant** | ML-ready dataset metadata, extends schema.org Dataset | Hugging Face, Kaggle, OpenML | Tells AI pipelines what is in a snapshot |
| **S3 "requester pays"** | The downloader pays transfer costs | arXiv bulk data | A simple give-back for big downloads from a SURF mirror |
| **BitTorrent / IPFS** | Peer-to-peer distribution, content addressed by hash | Academic Torrents; IPFS science guide | Optional channel for very large CC0 snapshots; weak on usage reporting |

## SURF as the first bulk channel

A central bulk channel run by a national operator such as SURF is simpler than a network. This review proposes it as the first step. SURF is named as an example of the role; no agreement exists.

**Why one central channel first:**

- **For bots:** one place, one format and one change feed, instead of one per repository.
- **For repositories:** they add a robots.txt line and an edge rule. They run no extra service.
- **For trust:** one operator. Usage reports come from one place, a takedown applies to one copy, and there is one party to hold to account. Most of the trust problems below do not arise.
- **For the PoC:** one bulk node instead of two ([10](10-poc-path.md)).

**What it costs, and the answers:**

| Issue | Why it matters | Answer |
|-------|----------------|--------|
| What SURF may carry | As an independent mirror, SURF may only copy items whose licence allows redistribution (CC BY, CC0, public domain) | Mirrorable flag, default "no". Hosting on a repository's behalf, under an agreement, might cover free-to-read items too. **Legal check needed** before relying on it. |
| Harvesting from each platform | Dataverse, DSpace, Pure, OJS and library platforms all differ; ResourceSync support is uneven (table above) | Start with DataverseNL/DANS open datasets (Dataverse API, S3) and gold open access via OAI-PMH plus Signposting. Add platforms one at a time. |
| Bandwidth and storage | Costs fall on SURF and grow with demand | Give-back into a fund; requester-pays for the largest snapshots (arXiv model) |
| Concentration | One operator runs the channel and the directory | Keep the token, receipt, manifest and takedown formats open, so repositories or others can run channels later. The directory falls back to the origin. |
| Freshness | A central copy lags behind the origin | Change feeds from the origin (ResourceSync or OAI-PMH incremental); state the lag per collection in the directory |

**What comes after,** if wanted:

- **Stage 3:** repositories serve their own bulk downloads with the same tokens and receipts; SURF hosts free-to-read content on a repository's behalf, after the legal check.
- **Stage 4:** an open mirror network. Only then do the trust problems below matter in full.

## Existing networks and what to borrow

| Network | Model | Borrow | Watch out |
|---------|-------|--------|-----------|
| **LOCKSS / CLOCKSS / Private LOCKSS Networks** | Independent nodes each hold a copy. They poll each other on checksums and repair copies that disagree. CLOCKSS nodes use mutual TLS. | The idea that integrity is checked across nodes instead of trusted. Private networks for a closed set of operators. | Built for preservation and not for serving bots at speed |
| **Software Heritage mirrors** | Three operating mirrors (ENEA, GRNET, Universität Duisburg-Essen), one announced. Operators sign an ethical charter, commit to at least three years, and replicate within hours. | **Charter-based admission.** Minimum commitment. Bounded lag. This is the closest fit for a few Dutch operators. | Governance takes effort; each mirror is a formal agreement |
| **Wikimedia dump mirrors** | Volunteer rsync mirrors (Umeå University, C3SL and others) | Low-ceremony mirroring of open dumps | No usage reporting; no takedown process across mirrors |
| **Academic Torrents** | HTTP plus BitTorrent for research datasets. Cited cost: about USD 4 per download by torrent vs. about USD 424 by plain HTTP for one large dataset. | Peer distribution for very large open snapshots | Takedown handling not documented |
| **arXiv bulk data** | S3 requester-pays bucket, plus a Google Cloud mirror | Downloader pays bandwidth; open access kept | Only for those with a cloud account |
| **OpenAlex** | Free CC0 snapshot on S3 (transfer paid by the AWS Open Data programme); usage-based pricing on the live API since February 2026, with a free daily allowance | **Free snapshot plus paid freshness** | Pricing details change; check before citing |
| **Wikimedia Enterprise** | Paid API, hourly snapshots and a real-time stream, marketed to AI companies. Reported customers include Amazon, Google, Meta, Microsoft, Mistral and Perplexity. | **Snapshots and live feeds as the paid service; the content stays free** | Customer list from press reports |
| **Common Crawl** | Free crawl data on AWS; terms name AI training as a covered use | Shows what bots already use | Under pressure from publishers over attribution and opt-outs |
| **CORE** | Aggregates more than 10,000 repositories and journals, about 49 million full texts; free API and data dump; lists LLM training as a supported use | An existing Dutch-relevant aggregator; could be a channel in the directory | Funding details from secondary sources |
| **BASE, OpenAIRE Graph, Europeana** | Aggregators with dumps (OpenAIRE Graph on Zenodo, Europeana CC0 metadata via FTP and OAI-PMH) | Metadata channels already exist; DAB need not build them | Europeana objects follow per-item rights and are not CC0 |
| **Internet Archive** | Serves copies; takes ordinary takedown requests. Lost *Hachette v. Internet Archive* (2nd Cir., September 2024) over controlled digital lending. | — | Legal risk falls on whoever serves the copy. Mirrors must only carry what they may redistribute. |

## Trust problems in a decentralised channel, and answers

These problems belong mainly to stage 4, when several independent operators serve the same content. With SURF as the only bulk operator, the last column shows what is still needed.

| Problem | Why it matters | Answer in an open network | Precedent | Needed with SURF only? |
|---------|----------------|--------------------------|-----------|------------------------|
| **Faithful copies** | A mirror could serve altered or stale files | The origin (or DAB on its behalf) publishes a **signed manifest** (BagIt + signature). Nodes and bots check hashes against it. Checksums alone show integrity; only a signature shows the file came from the origin. | LOCKSS polling; signed package manifests | Yes, signed manifest (cheap, and needed by bots anyway) |
| **Honest usage reports** | Give-back is shared out by reported usage; a node could inflate it | Bots get tokens from the licence server, so DAB knows who was allowed to fetch what. Nodes sign receipts; DAB cross-checks receipts against token issuance and samples them against origin harvest logs. Outliers are reviewed. | None complete; partly like COUNTER audits | Light: SURF reports, DAB checks against tokens |
| **Takedowns** (copyright, GDPR, retraction, terms change) | Every copy must go, quickly | A **takedown feed** published by DAB and signed. Nodes must poll it (for example hourly) and confirm removal. Node conformance includes a maximum lag. Nodes that lag leave the directory. | **None found.** This is new work. | Yes, but simple: one feed, one copy |
| **Revocation of bots** | Nodes check tokens offline | Short token lifetimes (hours); a signed revocation list nodes poll; introspection for high-volume clients | OAuth introspection; certificate revocation lists | Yes, short tokens and a revocation list |
| **Redistribution beyond the licence** | Mirroring a Taverne copy is a copyright breach | Nodes only take items flagged mirrorable; the flag comes from the licence, default "no" | Internet Archive case as warning | Yes, the mirrorable flag |
| **Who pays the nodes** | Mirrors cost storage and bandwidth | Configurable give-back ([09](09-target-architecture.md)) can flow to the operators who carried the load, in proportion to receipts. Requester-pays for the largest snapshots. | Wikimedia mirrors (in kind), arXiv (requester pays) | Yes, but one recipient: SURF |
| **Node admission** | Who may join the directory | A mirror charter (as at Software Heritage) plus a technical conformance test | Software Heritage | No |
| **Operator stops** | Bots lose a channel | Minimum commitment in the charter; several nodes per collection; the directory falls back to the origin | Software Heritage (three years) | Directory falls back to the origin |

## Who could run a bulk channel

SURF first (stage 2). The others become relevant at stage 3 or 4.

| Operator | Content | Why they would |
|----------|---------|----------------|
| SURF (stage 2) | Many repositories' open content (national bulk channel) | Protect member repositories; already runs research infrastructure |
| A large repository (DANS, a university) | Its own content | Move bulk load off its live service; keep control of its copy |
| A library or consortium (UKB, KB) | Digitised heritage, institutional output | Serve AI users on its own terms |
| An aggregator (CORE, OpenAIRE) | Content it already stores | Already serves bulk; joining the directory adds tokens and receipts |
| A foreign counterpart (a NREN or national library) | Its own region's content | The same protocol works across borders |

## Reciprocity models already in use

| Initiative | What is given back | Fit for DAB |
|------------|--------------------|-------------|
| **RSL 1.0** | Free, attribution, subscription, pay per crawl, pay per inference, contribution | The format for stating give-back to bots ([RSL terms](../research/solutions/technical/usage-signals/rsl-terms.md)) |
| **CC Signals** | Credit, direct contribution, "ecosystem contribution", open (still a pilot) | Closest to the open-science sector's values; interoperate when it settles |
| **Wikimedia Enterprise** | Money for better service | Model for give-back |
| **OpenAlex pricing** | Money for fresher, faster API access | Model for "fresher bulk access" as the benefit |
| **arXiv requester pays** | Bandwidth cost | Model for the largest snapshots |
| **Wikimedia mirrors** | Bandwidth and hosting in kind | Model for "run a mirror" as give-back |
| **SCOSS** | Pooled institutional funding for open infrastructure | A possible home for a shared fund; no sign it takes AI-company money yet |
| **GPT-NL** | Revenue share, one-time fee, or access back | Model for "access back" as give-back ([GPT-NL compensation](../research/solutions/agreements/give-back-schemes/gpt-nl-compensation.md)) |

## Evidence of the problem

- COAR's April 2025 survey of 66 member repositories: more than 90% face aggressive bot traffic weekly, often with slowdowns or outages. Blanket blocking also harms legitimate users.
- COAR formed a "Repositories and AI Bots" task force in July 2025. In the material checked, it has not yet published a bot registry or trust-marker standard. A DAB proposal could feed into that group.

## Gaps for DAB

1. **Takedown propagation across operators.** No precedent. At stage 2 a simple feed from origin to SURF is enough; define a cross-operator protocol only for stage 4.
2. **ResourceSync for Dataverse.** Not confirmed. Use the Dataverse API and S3/Globus instead, or contribute an implementation.
3. **Usage receipts that can be checked.** No standard format; define a small signed receipt and map it to COUNTER 5.1.1 later.
4. **Per-item mirrorable flag.** Licence data is uneven, especially for green open access. Default to "no".
5. **Rights in records.** Metadata licences differ per repository, and abstracts may not be the repository's to give. Ask before copying (L5 in [11](11-open-questions-risks-and-decisions.md)).

## What this means for DAB

- **Start central, keep the protocol open.** A national operator such as SURF could run the first bulk channel. The manifest, receipt, takedown feed and directory entry are written down as an open spec from the start, so stage 3 and 4 operators can reuse them.
- **Start with what is clearly mirrorable.** CC0 and CC BY datasets and gold open access articles. Leave green open access files at the origin until the legal check on hosting on behalf is done. Records for every item stay on hold (P10) until the traffic-split measurement.
- **Only if an open network is wanted:** use the charter model for admission (Software Heritage) and signed manifests for integrity. Keep LOCKSS-style cross-checks as a later step still.
- **Point to existing channels before building new ones.** Dataverse S3/Globus, CORE, the OpenAIRE Graph and OpenAlex already serve bulk. DAB adds terms, tokens, receipts and a directory around them.
- **Give "prohibit" the same weight as "permit".** Institutions like the KB will only join if they can say no to some uses.

## Not yet verified

| # | Claim | How to check |
|---|-------|--------------|
| U21 | Dataverse does not ship ResourceSync | Dataverse guides and issue tracker; ask IQSS |
| U22 | Pure and EPrints do not support ResourceSync | Vendor documentation |
| U24 | CC Signals' final list of signals and how they combine | CC Signals spec or repository |
| U26 | COAR AI bots task force has published no technical recommendations yet | COAR site; ask COAR |
| U27 | Wikimedia Enterprise customer list | Wikimedia Enterprise announcements |
| U30 | SCOSS does not take AI-company funding | SCOSS |
| U31 | Invest in Open Infrastructure has no AI-specific funding mechanism | IOI site |

## Sources

See the References sections of the files in [research/solutions](../research/solutions/).
