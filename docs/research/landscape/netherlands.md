# The Netherlands: who hosts what, and which signals they send

Date updated: 2026-12-02

## Short version

This survey looked at what the members of Universiteiten van Nederland (UNL) and UKB run, and who controls the edge in front of it. It was done on 2026-10-03.[^probes]

Findings:

- **No Dutch library host serves RSL or Content Signals.** Not one `License:` or `Content-Signal` line on any host checked.[^probes] For the signals themselves, see [usage signals](../solutions/technical/usage-signals/README.md).
- **Most university portals are Elsevier Pure Portal behind Cloudflare.** All eleven checked send `tdm-reservation: 0`: "text and data mining rights are not reserved" ([TDMRep](../solutions/technical/usage-signals/tdmrep.md)).[^probes-pure] The edge belongs to Elsevier, not the library: Elsevier's help page says Pure uses Cloudflare,[^pure] and each portal's address is an alias of a name in Elsevier's own domain `elsevierpure.com`, which Cloudflare serves.[^probes-dns]
- **DANS already gates bots.** DANS Data Stations and DataverseNL run their own nginx with Anubis, an open-source proof-of-work challenge. SURF runs the infrastructure.[^probes][^dans-arch]
- **No sector-wide AI statement.** The KB has one (January 2024).[^kb-statement] None was found from UKB, UNL or SURF.[^no-statement]
- **COAR runs the repository-side work on bots.** Its "Dealing with Bots" site and its pilot of protective measures are described in [repository community](../solutions/rules-and-norms/sector-positions/repository-community.md).

The edges a sector module could reach first are DANS (Dataverse), 4TU (Djehuty), the self-hosted DSpace repositories and the OJS journals. The Pure Portals need Elsevier.

## The Dutch landscape

**Who is in scope.** UNL has 14 universities.[^unl] UKB has 13 university libraries and the KB as full members, and KNAW, NWO, the Open Universiteit and WSWB as associate members. NIOD is not a member.[^ukb]

**How the survey was done.** One `curl` per page with a neutral user agent, four or five requests per host, no crawling, on 2026-10-03. Robots.txt, the response headers and `/.well-known/tdmrep.json` were read. Platform names come from headers and from the institutions' own pages.[^probes]

### Publications: CRIS portals and repositories

| Institution | Public portal | Platform | Edge | Signals seen |
|-------------|--------------|----------|------|--------------|
| VU, UU, RUG, EUR, Tilburg, Maastricht, TU Delft, TU/e, Twente, WUR, Open Universiteit | `research.*`, `research-portal.uu.nl`, `pure.eur.nl`, `cris.maastrichtuniversity.nl` | Elsevier Pure Portal (`x-product: Pure Portal`) | Cloudflare | `tdm-reservation: 0` header on every tenant; `tdmrep.json` with `[{"location":"/","tdm-reservation":0}]`. Generic robots.txt, no AI rules[^probes] |
| Utrecht | dspace.library.uu.nl | DSpace 7, self-hosted ("digital sovereignty") | Own | Old bad-bot list only. Its `tdmrep.json` is a false positive: the single-page app answers every path |
| TU Delft | repository.tudelft.nl | Own software, relaunched 2024-07-02[^tudelft-launch] | Own | `X-Policy: Respect robots.txt and fair use` header |
| UvA | dare.uva.nl | Own build (gunicorn) | Own | No AI rules |
| Leiden | scholarlypublications.universiteitleiden.nl | Drupal | Own | No AI rules |
| Radboud | repository.ubn.ru.nl | DSpace 6 (Atmire)[^radboud-atmire] | Own | No AI rules |
| Tilburg | Full text behind the Pure Portal | DSpace (Atmire) | Atmire | — |
| WUR | edepot.wur.nl | Older Apache site | Own | robots.txt blocks ImagesiftBot (an AI image scraper)[^probes] |

### Research data

| Service | Operator | Platform | Edge | Bot rules |
|---------|----------|----------|------|-----------|
| DANS Data Stations | DANS (KNAW and NWO), infrastructure by SURF | Dataverse | nginx 1.24, **Anubis** (difficulty 2)[^probes] | robots.txt open apart from old NARCIS paths |
| DataverseNL | DANS, infrastructure by SURF | Dataverse, shared by many universities | nginx 1.24, **Anubis** (difficulty 5) | Deny by default; Googlebot and Bingbot allowed; `Crawl-delay: 10`[^probes] |
| 4TU.ResearchData | TU Delft Library for TU Delft, TU/e, Twente and WUR | Djehuty[^djehuty] (open source)[^djehuty] | Plain nginx 1.20.1 | Names only old scrapers (UbiCrawler, HTTrack, …); no AI crawlers[^probes] |
| Yoda | Utrecht University; hosted by SURF for VU, WUR and EUR | Yoda | Own | — |
| UvA/AUAS figshare | UvA and AUAS | figshare | AWS WAF challenge | — |

Twente moved its data from DataverseNL to 4TU.ResearchData in 2025 (one source; unverified). EUR stopped using DataverseNL in 2019.[^zenodo-dvnl]

### Journals

TU Delft OPEN, UU Uopen, RUG's University of Groningen Press, WUR and openjournals.nl (built by the KNAW Humanities Cluster)[^openjournals] run OJS.[^probes] openjournals.nl's robots.txt only blocks `/cache/`; it is open to every crawler.[^probes]

### Heritage

| Service | Platform | Edge | Bot rules |
|---------|----------|------|-----------|
| Delpher, DBNL (KB) | Own PHP apps on Apache | Own | Deny by default with an allowlist of search and social bots. Name `Google-Extended` and `Google-CloudVertexBot` as blocked[^probes] |
| kb.nl | Drupal 11 | Cloudflare | Default Drupal robots.txt |
| RUG, EUR, Radboud digital collections | CONTENTdm (OCLC) | OCLC | — |
| heritage.tudelft.nl | Next.js | Netlify | — |

The KB's AI statement[^kb-statement] (January 2024, news[^kb-news]) restricts commercial AI training on its collections.[^kb-news] It cites Art. 15o Auteurswet and DSM Art. 4(3).[^kb-statement] At the same time the KB supplies public-domain Delpher data to GPT-NL[^kb-gptnl].[^kb-gptnl] So the KB already makes the split this project proposes: open for some, on terms, and not for others.

### National services

- **SURFsharekit** (universities of applied sciences): robots.txt `Disallow: /`.[^probes] Its `tdmrep.json` is a false positive (the single-page app answers the path). Content goes out through OAI-PMH to HBO Kennisbank.[^surfsharekit]
- **Netherlands Research Portal** (OpenAIRE): replaced NARCIS in July 2023.[^narcis] It harvests metadata over OAI-PMH, not full text.

### What is not there

On no host checked was there:

- an RSL `License:` line or an RSL file;
- a `Content-Signal` or `Content-Usage` line;
- an AI statement from UKB, UNL or SURF.[^probes]

## What this means for gating

1. **The Pure edge is Elsevier's.** Eleven portals say "TDM rights not reserved" because that is the product's default, not because each library chose it. The headers are the same on every portal,[^probes-pure] and DNS shows that every portal is an alias of a name in Elsevier's domain, served by Cloudflare.[^probes-dns] Some of these portals hold Taverne copies, where the library may not hold the rights to waive (source not found). A library that wants a different signal, or an RSL line, has to ask Elsevier. UKB is the natural party to ask.
2. **Reachable edges, in order of fit:**
   1. **DANS (Dataverse).** Own nginx, already gates bots, SURF runs the infrastructure, open data with clear licences.[^probes][^dans-arch]
   2. **4TU.ResearchData (Djehuty).** Own nginx and open-source software. RSL could live in the application or at nginx. Its robots.txt needs updating anyway.
   3. **Self-hosted DSpace (Utrecht as the model).** Utrecht chose self-hosting for sovereignty;[^probes] an edge module fits that choice.
   4. **OJS journals.** Many small sites; a PKP plugin would reach them all.
   5. **KB.** Own Apache; terms already written.[^probes][^kb-statement] Public-domain material is a candidate for the bulk channel.
3. **Anubis and the token path work together.** Anubis stops bots that pretend to be browsers; a token gives honest bots a way past. One observation from the probes: a browser user agent got the challenge, an honest bot user agent did not.[^probes-anubis] So today an honest bot meets only robots.txt. The token lane would give it a better rate in return for checking in.
4. **There is room for a sector edge module.** No Dutch host serves machine-readable AI terms. An nginx module or config kit, tested at one host such as DANS, could be offered more widely.

## Caveats and unverified claims

- Checked on 2026-12-03: the Cloudflare edge in front of every Pure Portal is Elsevier's, because each portal's address points to a name in Elsevier's domain (U33).[^probes-dns]
- Radboud journals may be moving to openjournals.nl; not checked.
- `dspace.ou.nl` did not answer; it may be retired.
- The platform behind Maastricht's digital collections is not confirmed.
- Pure's OAI-PMH path (`/ws/oai`) is from documentation, not tested.[^pure-oai]
- Web Bot Auth adoption figures come from vendors. See [Web Bot Auth](../solutions/technical/bot-verification/web-bot-auth.md).
- The "browser user agent gets the challenge, bot user agent does not" observation on Anubis comes from a few requests, not a test.
- A single look on one day. Edges change; re-check before quoting.

The ones still open are listed in [claims.md](../claims.md).

## Further reading

- [Tilburg University adopts Open Repository, Atmire](https://www.atmire.com/news-case-studies/tilburg-university-adopts-open-repository-to-ensure-plan-s-compliance-pure-migration-story).
- [Leiden: LUCRIS and Scholarly Publications](https://www.library.universiteitleiden.nl/researchers/lucris-and-scholarly-publications).
- [UvA electronic publishing](https://uba.uva.nl/en/content/a-z/electronic-publishing/electronic-publishing.html), [UvA/AUAS figshare](https://rdm.uva.nl/en/uva-auas-figshare/manuals/manuals.html).
- [EUR and SURF Yoda](https://www.eur.nl/en/research/research-services/research-data-management/surf-yoda), [Yoda](https://github.com/UtrechtUniversity/yoda).
- [Utrecht University Repository](https://www.uu.nl/en/university-library/utrecht-university-repository).
- [Netherlands Research Portal](https://netherlands.openaire.eu/).
- [DANS information security](https://dans.knaw.nl/en/information-security/), [openjournals.nl launch](https://dans.knaw.nl/en/news/open-access-platform-for-dutch-academic-journals-launched/), [Introducing Djehuty](https://community.data.4tu.nl/2023/04/05/introducing-djehuty-4tu-researchdatas-open-source-repository-software/).
- [Ius Mentis on the KB restrictions, 18 Jan 2024](https://blog.iusmentis.com/2024/01/18/koninklijke-bibliotheek-beperkt-toegang-tot-collecties-voor-trainen-commerciele-ai/).
- [DANS Data Stations (EOSC Association)](https://eosc.eu/use-case/dans-data-stations), [Dataverse at the core of the DANS repository services (KNAW)](https://pure.knaw.nl/portal/en/publications/dataverse-at-the-core-of-the-dans-repository-services/).
- [Open Science NL, Work programme 2026-2027](https://www.openscience.nl/en/news/work-programme-2026-2027-the-netherlands-takes-the-next-step-towards-open-science).

[^probes]: Robots.txt, response headers and `/.well-known/tdmrep.json`, a few requests per host with a neutral user agent, 2026-10-03. Observation. Hosts: Pure Portals (research.vu.nl, research-portal.uu.nl, research.rug.nl, pure.eur.nl, research.tilburguniversity.edu, cris.maastrichtuniversity.nl, research.tudelft.nl, research.tue.nl, research.utwente.nl, research.wur.nl, research.ou.nl); own repositories (dspace.library.uu.nl, repository.tudelft.nl, dare.uva.nl, scholarlypublications.universiteitleiden.nl, repository.ubn.ru.nl, edepot.wur.nl); research data (dans.knaw.nl, dataverse.nl, data.4tu.nl, uva.figshare.com); journals and heritage (platform.openjournals.nl, journals.open.tudelft.nl, www.delpher.nl, www.dbnl.org, www.kb.nl, heritage.tudelft.nl); national (surfsharekit.nl).
[^probes-pure]: `x-product` and `tdm-reservation` headers and `/.well-known/tdmrep.json` on the eleven Pure Portals listed in the first table, 2026-10-03. Observation.
[^probes-dns]: DNS lookups (`dig`) for the eleven Pure Portals, 2026-12-03. Each address is a CNAME to `<tenant>.elsevierpure.com` (for example `research.vu.nl` to `vu.elsevierpure.com`), and every tenant name resolves through `eu.prod.elsevierpure.com.cdn.cloudflare.net`. Observation.
[^probes-anubis]: Responses of the Anubis-protected hosts to a browser user agent and to a bot user agent, a few requests, 2026-10-03. Observation.
[^no-statement]: Not found. Searched 2026-10-03. Recorded in [What is not there](#what-is-not-there).
[^pure]: [AI Bots and the Pure Portal (Pure Help Center)](https://helpcenter.pure.elsevier.com/en_US/what-is-shown-on-the-portal/ai-bots-and-the-pure-portal). Primary. Checked 2026-10-02, not rechecked. Cited in [site design](../solutions/technical/blocking-and-throttling/site-design.md).
[^ukb]: [UKB participating members](https://ukb.nl/en/about-ukb/participating-members/). Primary. Checked 2026-10-03.
[^unl]: [Universiteiten van Nederland members](https://www.universiteitenvannederland.nl/wie-wij-zijn/onze-leden). Primary. Checked 2026-10-03.
[^kb-statement]: [KB statement on commercial generative AI](https://www.kb.nl/en/ai-statement). Primary. Checked 2026-10-03.
[^kb-news]: [KB restricts access to collections for training commercial AI](https://www.kb.nl/en/news/kb-restricts-access-to-collections-for-training-commercial-ai). Primary. Checked 2026-10-03.
[^kb-gptnl]: [KB makes royalty-free collections available for a Dutch AI model](https://www.kb.nl/en/news/kb-makes-royalty-free-collections-available-dutch-ai-model). Primary. Checked 2026-10-03.
[^djehuty]: [Djehuty, 4TU.ResearchData's repository software](https://github.com/4TUResearchData/djehuty). Primary. Checked 2026-10-03.
[^narcis]: [Next NARCIS: Netherlands Research Portal on OpenAIRE (UKB)](https://ukb.nl/nieuws/next-narcis-nederlands-onderzoeksportaal-op-openaire/). Primary. Checked 2026-10-03.
[^surfsharekit]: [SURFsharekit](https://www.surf.nl/en/services/publishing/surfsharekit). Primary. Checked 2026-10-03.
[^dans-arch]: [DANS Data Station architecture, core services](https://dans-knaw.github.io/dans-datastation-architecture/core-services/). Primary. Checked 2026-10-03.
[^zenodo-dvnl]: [Ten years of DataverseNL](https://zenodo.org/records/20424539). Primary. Checked 2026-10-03.
[^tudelft-launch]: [Launch of the new TU Delft Repository](https://www.tudelft.nl/en/2024/library/launch-of-the-new-tu-delft-repository). Primary. Checked 2026-10-03.
[^radboud-atmire]: [Radboud repository upgraded to DSpace 6, Atmire](https://www.atmire.com/articles/detail/highly-integrated-radboud-repository-upgraded-to-dspace-6). Secondary. Checked 2026-10-03.
[^pure-oai]: [Pure OAI-PMH interface, Elsevier help](https://helpcenter.pure.elsevier.com/en_US/web-service/pure-oai-interface). Primary. Checked 2026-10-03.
[^openjournals]: [openjournals.nl launch (DANS)](https://dans.knaw.nl/en/news/open-access-platform-for-dutch-academic-journals-launched/). Primary. Listed also under Further reading, without a check date.
