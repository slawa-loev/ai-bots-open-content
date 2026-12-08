# Gap analysis

Date updated: 2026-12-02

This file sets the [problems](problems.md) against the [solutions](solutions/). For each problem it asks what exists, whether it is used, by whom, whether the bots that cause the problem respect it, and what is missing. Facts carry a footnote to their source, or to a record that no source was found. Judgements ("works", "missing", the patterns and the ratings) are marked as judgements. They are drawn from the sourced facts.

## The short version

1. **What a host can do alone gets used.** Hosts that have the problem use blocking, rate limits, proof-of-work challenges and CDN rules, and these cut load. A proof-of-work challenge makes a visitor's computer solve a task before the page loads. A CDN (content delivery network) is a service such as Cloudflare that stands in front of a website.[^zenodo-limits][^sourcehut][^lwn-anubis][^mit-default] They need no cooperation from bots. They also block bots and people nobody meant to block.[^nieman-ia][^mulvany] The cases are in [Caught in the net](problems.md#caught-in-the-net).
2. **What needs bots to cooperate is published but not respected.** Hosts publish statements of preference, licences and terms. On the bot side, the only commitment operators make is to follow robots.txt. One study finds even that followed inconsistently.[^arxiv-robots] No crawler that calls an RSL licence server was found, and neither was a measurement of any bot following TDMRep, Content Signals or aipref (searched 2026-10-22). RSL (Really Simple Licensing) is an XML vocabulary for AI usage, licensing and payment terms. TDMRep is the protocol with which rightsholders reserve text and data mining rights. Content Signals is a line in robots.txt, introduced by Cloudflare, that states which uses are permitted. Aipref is a pair of IETF drafts for stating preferences about AI use.
3. **Three incentives make bots follow a repository's terms.** An incentive is something outside the repository that rewards bots for following its terms or makes ignoring them costly: a CDN's default, a law with a penalty, and a deal with money in it. Cloudflare's defaults apply to millions of sites.[^cf-signals] The AI Act binds model providers, but the Code of Practice refers only to robots.txt.[^gpai-1-3] Bilateral deals pay large publishers and Wikimedia.[^wiley][^register]
4. **Open-access repositories have none of these incentives.** They do not sell content and mostly do not control the servers in front of their site. A law that relies on reservations of rights does not help a repository that wants to allow reuse on terms instead of refusing it. This is a judgement drawn from points 1 to 3.
5. **The most pressing need of open-access repositories is met only at a cost to their mission.** Load is the best-evidenced problem: over 90% of repositories in the COAR survey report aggressive bots.[^coar-survey] COAR is the Confederation of Open Access Repositories. Blocking answers the load, but it also excludes the archives, research tools and institutional users that these repositories exist to serve.[^nieman-ia][^mulvany] The other load and cost figures are in [Load](problems.md#load) and [Cost](problems.md#cost). Which bots cause the load at Dutch repositories is not known (gap 2 in [The gaps](#the-gaps), searched 2026-10-22).
6. **The gaps are ranked.** The table under [Where acting would do most](#where-acting-would-do-most) gives the ranking. A missing combination of existing tools is not counted as a gap in itself. A gap is a problem that stays unaddressed for someone, for a reason.

## How to read the adoption ladder

Each solution file rates the solution on four steps: specified, built, used by hosts, followed by bots. The Effect field answers a separate question: whether the solution reduces the problem ([README](README.md#the-adoption-ladder)). Two distinctions matter most here:

- **Used by hosts by choice, or by vendor default.** A default that a host never chose says little about what hosts want.
- **Followed by bots, by their word or as measured.** Operator pages say what operators will do. Few studies check whether bots do it.[^arxiv-robots]

## Problems against solutions

The first two columns list what exists. The "What is missing" column is a judgement.

| Problem | Best answers that exist | Used by those with the problem? | Respected by those causing it? | What is missing |
|---------|-------------------------|---------------------------------|--------------------------------|-----------------|
| [Load](problems.md#load) | [Blocking and throttling](solutions/technical/blocking-and-throttling/README.md); [bulk routes](solutions/technical/bulk-downloads/README.md); [site design](solutions/technical/blocking-and-throttling/site-design.md) | Yes. Hosts choose proof-of-work and rate limits.[^lwn-anubis][^zenodo-limits] Cloudflare customers get blocking by default.[^mit-default] | Not needed for blocking. Bots evade rate limits (Zenodo, a research-data repository).[^zenodo-limits] No evidence was found by 2026-10-22 that a bulk route such as a dump pulls scrapers off the site (gap 5 in [The gaps](#the-gaps)) | A route that bots prefer over the website, and proof that it moves load off the site |
| [Cost](problems.md#cost) | The same, plus [requester pays and metered access](solutions/agreements/give-back-schemes/requester-pays-and-metered-api.md), [Wikimedia Enterprise](solutions/agreements/give-back-schemes/wikimedia-enterprise.md) | Large open infrastructure only (arXiv, OpenAlex, Wikimedia)[^arxiv-s3][^openalex-pricing][^wmf-2026] | Wikimedia has nine named partners[^register] | A way for a small non-commercial host to recover cost |
| [Setting the rules](problems.md#setting-the-rules) | [robots.txt](solutions/technical/usage-signals/robots-txt.md), [Content Signals](solutions/technical/usage-signals/content-signals.md), [TDMRep](solutions/technical/usage-signals/tdmrep.md), [RSL terms](solutions/technical/usage-signals/rsl-terms.md), [aipref](solutions/technical/usage-signals/aipref.md), [licence fields](solutions/technical/licence-information/licence-fields.md) | robots.txt widely. Content Signals on 3.8M+ domains by Cloudflare default.[^cf-signals] TDMRep on 28 of 7,282 hosts in one sample.[^tdmrep-sample] aipref: no host found by 2026-10-22 | robots.txt by operators' word, measured as inconsistent.[^arxiv-robots] The others: no following found by 2026-10-22 | A statement of permitted uses that bots act on; a reservation of rights that courts accept as machine-readable |
| [Getting rules followed](problems.md#getting-rules-followed) | [Cloudflare verified bots](solutions/technical/bot-verification/cloudflare-verified-bots.md), [GPAI Code](solutions/rules-and-norms/codes-of-conduct/gpai-code-of-practice.md), [RSL licence server](solutions/technical/access-passes/rsl-licence-server.md), [gated requests](solutions/technical/access-passes/gated-requests.md), [after the download](solutions/technical/after-the-download/README.md) | Gated requests, for people (Zenodo, Dataverse, Hugging Face).[^zenodo-access][^dataverse-guides][^hf-gated] Licence server: no use found by 2026-10-22 | GPAI Code (a voluntary code of conduct for providers of general-purpose AI models): 22 signatories,[^gpai-signatories] robots.txt only,[^gpai-1-3] not measured. Licence server: no crawler that calls it was found (searched 2026-10-22). Verified-bots listing: the penalty is removal from the list[^cf-verified] | An incentive outside Cloudflare and the law; any check after the download |
| [Knowing who is there](problems.md#knowing-who-is-there) | [Web Bot Auth](solutions/technical/bot-verification/web-bot-auth.md), [IP ranges](solutions/technical/bot-verification/ip-ranges-and-reverse-dns.md), [bot registries](solutions/technical/bot-verification/bot-registries.md), [organisation credentials](solutions/technical/bot-verification/organisation-credentials.md) | Signatures checked by Cloudflare, AWS WAF and Akamai as a vendor feature.[^cf-signed-agents][^aws-waf][^akamai] IP ranges by many hosts (no count found) | Agents sign (ChatGPT agent, Google-Agent subset).[^cf-signed-agents][^google-wba] Training crawlers do not, as far as was found[^google-wba][^openai-bots] | Identity tied to an accountable organisation; a registry no single vendor runs |
| [Losing sight](problems.md#losing-sight) | [COUNTER agent metrics](solutions/technical/measuring-bot-traffic/counter-agent-metrics.md) (COUNTER is the standard that libraries and publishers use to report usage), [bot lists](solutions/technical/measuring-bot-traffic/bot-lists-for-statistics.md), [crawl-to-refer ratios](solutions/technical/measuring-bot-traffic/crawl-to-refer-ratios.md) | Bot lists, to remove robots.[^irus] Agent metrics: no platform found by 2026-10-22 | Not applicable | Agent use counted per host and not discarded |
| [Nothing comes back](problems.md#nothing-comes-back) | [Pay per crawl](solutions/agreements/paid-access/pay-per-crawl.md), [marketplaces](solutions/agreements/paid-access/licensing-marketplaces.md), [publisher deals](solutions/agreements/licensing-deals/publisher-ai-deals.md), [give-back schemes](solutions/agreements/give-back-schemes/README.md) | Commercial publishers (deals, marketplaces).[^wiley][^tollbit] Pay per crawl: closed beta.[^ppc] SCOSS (a scheme that pools institutional funding for open infrastructure): no AI money[^scoss] | Deals: yes, for large publishers and Wikimedia.[^wiley][^register] No AI payer named under pay per crawl or TollBit (searched 2026-10-22) | A give-back scheme that open-access repositories can use |
| [No clean route](problems.md#no-clean-route) | [Data dumps](solutions/technical/bulk-downloads/data-dumps.md), [harvesting protocols](solutions/technical/bulk-downloads/harvesting-protocols.md), [ready-made corpora](solutions/technical/bulk-downloads/ready-made-corpora.md), [collective licences](solutions/agreements/licensing-deals/collective-licences.md) | Dumps at large hosts;[^wmf-dumps][^arxiv-s3] OAI-PMH nearly everywhere (no count found, and none was searched for); ResourceSync in DSpace, DSpace-CRIS and OJS only[^openaire-rs] | Corpora are used by model builders.[^common-pile] Licence metadata is often missing or wrong[^dpi] | Bulk route with clear terms for the many small hosts |
| [Caught in the net](problems.md#caught-in-the-net) | Allow-lists and [verified-bot lists](solutions/technical/bot-verification/cloudflare-verified-bots.md) | Yes.[^delpher-robots][^cf-verified] They cause the problem as often as they solve it (a judgement).[^nieman-ia] | Not applicable | Access for research crawlers and archives |
| [Gatekeeping](problems.md#gatekeeping) | Open standards (Web Bot Auth at the IETF, RSL), the RSL Collective, open infrastructure[^ietf-httpsig][^rsl] | Little (a judgement) | Not applicable | A neutral operator for identity and terms |
| [Personal data](problems.md#personal-data) | [Compute to data](solutions/technical/after-the-download/compute-to-data.md), [use-condition matching](solutions/technical/access-passes/use-condition-matching.md) | Only for sensitive data and genomics[^duo][^kb-lab] | Among known partners only[^duo] | A data-protection condition in machine-readable terms for open data |

## Family by family

The step reached and "by choice or default" are taken from each family's README, where they are sourced.

| Family | Highest step reached | By choice or default | Bots follow it | Where used |
|--------|----------------------|----------------------|----------------|------------|
| [Usage signals](solutions/technical/usage-signals/README.md) | Followed, partly (robots.txt only)[^arxiv-robots] | robots.txt by choice; Content Signals by Cloudflare default[^cf-signals] | robots.txt by word; others not found by 2026-10-22 | Widely; TDMRep mostly in EU publishing[^tdmrep-sample] |
| [Licence information](solutions/technical/licence-information/README.md) | Used by hosts | By platform default (DataCite, Hugging Face, Signposting in Zenodo and Dataverse)[^datacite-rights][^hf-croissant][^konsortswd] | Not found by 2026-10-22 | Scholarly infrastructure |
| [Bot verification](solutions/technical/bot-verification/README.md) | Followed by some agents[^cf-signed-agents][^google-wba] | Vendor feature[^cf-signed-agents][^aws-waf][^akamai] | Agents sign; training crawlers do not[^google-wba][^openai-bots] | Cloudflare, AWS, Akamai customers |
| [Access passes](solutions/technical/access-passes/README.md) | Used by hosts, for people[^hf-gated][^zenodo-access] | By choice | No crawler use found by 2026-10-22 | Research data platforms; genomics[^duo] |
| [Blocking and throttling](solutions/technical/blocking-and-throttling/README.md) | Used by hosts, with collateral damage[^lwn-anubis][^nieman-ia] | Both: proof of work by choice, CDN blocking by default[^lwn-anubis][^mit-default] | Not needed | Widely; DANS and DataverseNL in the Netherlands ([details](landscape/netherlands.md#research-data)) |
| [Bulk routes](solutions/technical/bulk-downloads/README.md) | Used by hosts; not shown to move scrapers (searched 2026-10-22)[^hellman] | By choice | Model builders use corpora and dumps; scrapers keep crawling[^common-pile][^hellman] | Large open infrastructure[^wmf-dumps][^arxiv-s3] |
| [Measuring bot traffic](solutions/technical/measuring-bot-traffic/README.md) | Specified (agent metrics);[^counter-ai] built (lists, ratios)[^irus][^cf-radar] | By choice | Not applicable | Cloudflare Radar; COUNTER members (robot exclusion)[^cf-radar][^irus] |
| [After the download](solutions/technical/after-the-download/README.md) | Built[^datenraum] | Among partners | Only by contract | Dataspaces, sensitive data, research[^datenraum][^kb-lab] |
| [Paid access](solutions/agreements/paid-access/README.md) | Used by hosts, little money shown (searched 2026-10-22)[^ppc] | Choice, moving to CDN default[^cf-july] | No AI payer named by 2026-10-22 | Cloudflare sites, news publishers[^ppc][^tollbit] |
| [Licensing deals](solutions/agreements/licensing-deals/README.md) | Signed and paid[^wiley] | By choice | Yes, for those who signed[^wiley] | Large commercial publishers; higher education through CCC[^ccc] |
| [Give-back schemes](solutions/agreements/give-back-schemes/README.md) | Followed by bots, at Wikimedia[^wmf-2026] | By choice | Nine named Wikimedia partners[^register] | Wikimedia; OpenAlex plans[^openalex-pricing] |
| [Codes of conduct](solutions/rules-and-norms/codes-of-conduct/README.md) | Followed by promise[^gpai-signatories] | Under law (GPAI) or own policy | robots.txt only[^gpai-1-3] | EU (GPAI); operator pages worldwide[^openai-bots][^google-wba] |
| [Sector positions](solutions/rules-and-norms/sector-positions/README.md) | Specified | By choice | Not addressed to bots | Libraries, repositories, publishers, Creative Commons[^cc-sands][^coar-survey] |

## Four patterns in adoption {#do-they-just-exist-or-are-they-used}

Four patterns appear to explain most of the table. The patterns are judgements and the examples are sourced.

1. **Host-alone tools are used.** Proof of work is used at DANS ([The Netherlands](landscape/netherlands.md#research-data)), Duke and GNOME.[^lwn-anubis] Rate limits are used at Zenodo[^zenodo-limits] and IP blocks at SourceHut.[^sourcehut] These tools work without the bot's consent, so adoption depends only on the host's skill and budget.
2. **Statements of preference are published and no bot was found acting on them.** TDMRep, aipref, RSL and Content Signals are specified, and some are on many sites.[^cf-signals][^tdmrep-sample] No measurement of a bot obeying any of them was found (searched 2026-10-22). [The short version](#the-short-version) has the detail. Creative Commons moved CC Signals from a preference scheme to a legal tool, partly because, by its own account, labs read a conditional "yes" as "no".[^cc-sands]
3. **Defaults explain the big numbers.** The largest adoption figure, 3.8 million domains with Content Signals, is a Cloudflare default.[^cf-signals] Signature checking at three CDNs is a vendor feature.[^cf-signed-agents][^aws-waf][^akamai] These figures show what a vendor decided. They do not show what hosts asked for.
4. **Money explains the deals.** Where AI operators pay, they pay large publishers and Wikimedia through bilateral contracts instead of open protocols.[^wiley][^register]

## Who uses the solutions and who follows them

- **Used by those with the problem:** yes for load and cost, partly for setting rules, and hardly for getting rules followed. The tools that would get rules followed (licence servers, passes) have no counterpart on the bot side (none was found by 2026-10-22). This summary is a judgement drawn from the table above.
- **Followed by those causing the problem:** bots follow robots.txt by promise.[^gpai-1-3] Agents that want to bypass blocks sign their requests.[^cf-signed-agents] Bots with a deal pay.[^wiley][^register] Nothing else was found.
- **The bots causing most load may not be the ones that make promises.** Which bots cause most load is not known (gap 2 in [The gaps](#the-gaps)). If scrapers cause most of it, published preferences and codes act only on declared crawlers, and only blocking acts on the others.

## Where the solutions are used

- **Worldwide, through vendors.** Cloudflare applies its defaults and verified-bots list,[^mit-default][^cf-verified] and Cloudflare, AWS and Akamai check signatures.[^cf-signed-agents][^aws-waf][^akamai]
- **The EU, through law.** The GPAI Code binds 22 signatories.[^gpai-signatories] TDMRep is mostly found in European publishing.[^tdmrep-sample]
- **Sector by sector.** Gated requests are used in research data,[^zenodo-access][^dataverse-guides] use-condition matching in genomics,[^duo] dataspace connectors in culture (Datenraum Kultur)[^datenraum] and collective licences in higher education.[^ccc]
- **The Netherlands.** Defences are in place at some repositories, but no Dutch repository was found that serves RSL or Content Signals. The evidence is in [The Netherlands](landscape/netherlands.md).

## Incentives

The table shows who gains from each kind of solution and who loses. The table is a judgement. The "Result" column rests on the sources cited above.

| Kind | Host gains | Bot operator gains | Result |
|------|------------|--------------------|--------|
| Blocking and throttling | Less load and cost, at once | Nothing; loses access | Used by hosts; evaded by bots[^zenodo-limits][^wmf-2026] |
| Usage signals and licences | A stated position; a legal reservation | Nothing, unless a law or deal needs proof of compliance | Published, no bot found following them by 2026-10-22 |
| Signing requests | A way to tell operators apart | Bypassing blocks and challenges | Done by agents that are blocked; not by training crawlers[^cf-signed-agents][^google-wba] |
| Access passes and licence servers | Control per client | Nothing yet: open content is reachable without a pass | Built, no use found by 2026-10-22 |
| Bulk routes | Less load, if bots use them | Cheaper, cleaner data | Used by model builders; scrapers keep crawling[^common-pile][^hellman] |
| Payment and deals | Money | Legal certainty, quality data, fresh content | Works for large publishers[^wiley] |
| Codes and law | A promise backed by penalties | Avoiding fines | robots.txt only[^gpai-1-3] |

The core asymmetry is that for open content the bot operator already has the content, free and without asking. A stated rule, a pass or a bulk route changes that only if it is cheaper for the operator than crawling, or if an incentive (a CDN default, a law, a deal) makes crawling costlier. Open-access repositories can make crawling costlier only by blocking, and blocking hurts their mission. It follows that the gap is widest for them. This paragraph is reasoning from the table and is not a measured finding.

## The gaps

A gap here is a problem that stays unaddressed for someone, together with the reason it stays open. The absence of a tool, or of a combination of tools, does not count as a gap unless a problem follows from it.

| # | What stays unaddressed | Who has it | Why it stays open |
|---|------------------------|------------|-------------------|
| 1 | **Load is cut only by defences that also exclude wanted users.** | Repositories, data services, libraries; the archives and research tools they block | Defences sort traffic by behaviour or by allow-list. Neither tells a research harvester from a scraper. For example, more than 340 local news outlets limit the Internet Archive.[^nieman-ia] The other cases are in [Caught in the net](problems.md#caught-in-the-net). |
| 2 | **Which bots cause the load is not known per repository.** | Repository teams, and anyone choosing a remedy | Usage statistics remove robots rather than count them.[^irus] No public load figures for Dutch research repositories were found (searched 2026-10-22). The evidence points two ways. On one side, the crawlers of large AI companies appear identifiable and mostly follow robots.txt, with no evidence that they use residential proxies.[^lwn-2026] On the other, scrapers on residential proxies are reported as well.[^wmf-2026] LWN also describes requests from millions of addresses that were each used two or three times.[^lwn-2026] Whether declared crawlers or scrapers dominate determines whether any cooperative tool can help. |
| 3 | **Research reusers cannot show who they are, so repository teams cannot admit them.** | Research crawlers, archives, aggregators; repository teams that want to admit them | Federated identity (one login accepted across institutions) covers people. No flow in SRAM (SURF Research Access Management) registers a crawler as a machine client.[^sram] A signed request identifies an operator. It does not identify an accountable organisation or a purpose.[^rfc9421] Lists of known bots are kept by companies.[^cf-verified] |
| 4 | **Hosts cannot say "yes for research, on terms for training" in a form bots act on.** | Repository teams that want reuse on terms | robots.txt rules apply to crawlers and do not distinguish uses.[^cf-july] AI providers commit to robots.txt only.[^gpai-1-3] The Commission's list of other protocols has not appeared.[^ec-consultation] Creative Commons reports that AI labs read a conditional "yes" as "no".[^cc-sands] |
| 5 | **Bulk routes do not draw scrapers off the site.** | Repository teams that publish dumps | Crawling the site costs the bot little. Project Gutenberg still gets "a million requests" beside its bulk routes.[^hellman] Wikimedia is the one reported success. It combines dumps, measures that discourage scraping and a paid tier.[^siliconangle][^wmf-2026] No measured switch from crawling to a dump was found (searched 2026-10-22). |
| 6 | **Non-commercial hosts get nothing back from AI use.** | Repositories, open infrastructure | The operator already has the content for free. Payments go for content that is for sale or for a service tier: five of nine named Wikimedia Enterprise partners are AI operators.[^register] No AI company was found among SCOSS funders.[^scoss] |
| 7 | **Usage figures hide agent use.** | Repositories that report to funders | COUNTER defines `Access_Method: Agent`, reported only when a report consumer asks for it.[^counter-ai] No platform reporting it was found. |
| 8 | **Hosts depend on vendors for the servers in front of their site and for the list of good bots.** | Repositories that do not run the servers in front of their site; new bots | Dutch university portals built on Elsevier's Pure Portal are behind Cloudflare and send the vendor's default signal for text and data mining ([The Netherlands](landscape/netherlands.md#publications-cris-portals-and-repositories)). Cloudflare decides which bots count as verified.[^cf-verified] |
| 9 | **Open data with personal data in it carries no machine-readable data-protection condition.** | People in the data; repositories of interview and social media data | Copyright tools do not address personal data, and scraped data may contain it.[^edpb] |

## Where acting would do most

Priority is taken here as the effect of acting on a gap, given who would have to act and whether anyone else will. Each gap is rated on the five criteria defined in [How directions are judged](../report/directions.md#how-directions-are-judged). The ratings are judgements drawn from the cited evidence. None has been measured.

| Gap | Harm | Incentive fit | Position | Left open by others | Cost | Priority |
|-----|:----:|---------------|----------|---------------------|:----:|----------|
| 1. Defences exclude wanted users | H | M: repository teams act alone; the blocked cannot | H: SURF runs the DANS infrastructure and a research federation | M: CDNs cut load and do not address the side effects | M | High |
| 2. Unknown which bots cause load | H, indirectly: every remedy depends on it | H: repository teams want the figures | H: SURF runs infrastructure for DANS | H: no Dutch effort found | L | Highest; comes first |
| 3. Research reusers cannot identify | M: cases evidenced, size in the Netherlands unknown | H: both sides gain | H: SURF runs SRAM | H: no effort found | M | High |
| 4. No statement of permitted uses that bots act on | M | L for bots; the only incentive outside the repository is the law | M: a sector voice in consultations | M: publishers and CDNs also push | L | Medium, because cheap |
| 5. Bulk routes do not draw scrapers | H | L for scrapers; M for builders who want clean data | M | M: CORE, OpenAlex and Common Crawl exist | M–H | Low until gap 2 is answered |
| 6. Nothing comes back | M | L: the content is already free | M: Dutch institutions already contract with publishers as a consortium[^elsevier-nl][^oaf-sn] | H | M | Low until gap 2 is answered |
| 7. Agent use hidden in figures | M | H for repository teams | M | M: the COUNTER standard exists | L | Medium |
| 8. Vendor runs the servers in front of the site | M | M | M: UKB (the partnership of the Dutch university libraries and the KB) could ask Elsevier for all tenants | L | L | Medium, because cheap |
| 9. No data-protection condition | M | L | L | M | M | Low |

What the ratings imply for the order of work is in [What would change the ranking](../report/directions.md#what-would-change-the-ranking).

## Directions that could act on the gaps

The report compares the directions that could act on these gaps in [directions](../report/directions.md). One of them, direction G, Issue Licences, issues licences. The gateway implements it.

[^coar-survey]: [Open repositories are being profoundly impacted by AI bots and other crawlers: results of a COAR survey](https://coar-repositories.org/news-updates/open-repositories-are-being-profoundly-impacted-by-ai-bots-and-other-crawlers-results-of-a-coar-survey/). Study. Checked 2026-10-22.
[^nieman-ia]: [More than 340 local news outlets are limiting the Internet Archive's access (Nieman Lab, 20 May 2026)](https://www.niemanlab.org/2026/05/more-than-340-local-news-outlets-are-limiting-the-internet-archives-access-to-their-journalism/). Secondary. Checked 2026-10-22.
[^mulvany]: [AI bot traffic: a real problem right now (Ian Mulvany, BMJ, 25 March 2025)](https://world.hey.com/ian.mulvany/ai-bot-traffic-a-real-problem-right-now-a6a513a3). Primary. Checked 2026-10-22.
[^delpher-robots]: [delpher.nl/robots.txt](https://www.delpher.nl/robots.txt). Observation. Checked 2026-10-03.
[^irus]: [How IRUS excludes robots and rogue usage (Jisc)](https://irus.jisc.ac.uk/r5/us/about/policies/robots/). Primary. Checked 2026-10-22.
[^lwn-2026]: [An update on the scraper situation (LWN, 10 July 2026)](https://lwn.net/Articles/1081915/). Secondary. Checked 2026-10-22.
[^wmf-2026]: [The cost of "free": how Wikimedia Enterprise protects Wikipedia in the AI era (Wikimedia Foundation, 16 July 2026)](https://wikimediafoundation.org/news/2026/07/16/wikimedia-enterprise-protecting-wikipedia-ai/). Primary. Checked 2026-10-22.
[^sram]: [APIs and tokens, SURF IAM knowledge base](https://servicedesk.surf.nl/wiki/spaces/IAM/pages/74227815/APIs+and+tokens). Primary. Checked 2026-10-22. None of the token types listed registers a machine client.
[^rfc9421]: [RFC 9421, HTTP Message Signatures](https://datatracker.ietf.org/doc/html/rfc9421). Primary. Checked 2026-10-02.
[^cf-verified]: [Verified bots (Cloudflare docs)](https://developers.cloudflare.com/bots/concepts/bot/verified-bots/). Primary. Checked 2026-10-22.
[^cf-july]: [Content Independence Day: AI options (Cloudflare, 1 July 2026)](https://blog.cloudflare.com/content-independence-day-ai-options/). Primary. Checked 2026-10-22.
[^gpai-1-3]: [GPAI Code of Practice, copyright chapter, Measure 1.3](https://ec.europa.eu/newsroom/dae/redirection/document/118115). Primary. Checked 2026-10-06.
[^ec-consultation]: [Commission consultation on protocols for reserving rights from text and data mining](https://digital-strategy.ec.europa.eu/en/consultations/commission-launches-consultation-protocols-reserving-rights-text-and-data-mining-under-ai-act-and). Primary. Checked 2026-10-22. No published list found.
[^cc-sands]: [A principled approach as the sands shift (Creative Commons, 21 September 2026)](https://creativecommons.org/2026/09/21/a-principled-approach-as-the-sands-shift/). Primary. Checked 2026-10-22.
[^hellman]: [AI bots are destroying Open Access (Go To Hellman, 21 March 2025)](https://go-to-hellman.blogspot.com/2025/03/ai-bots-are-destroying-open-access.html?m=1). Secondary. Checked 2026-10-22.
[^siliconangle]: [Wikipedia offers AI developers its article data on Kaggle to stop automated scraping (SiliconANGLE, 17 April 2025)](https://siliconangle.com/2025/04/17/wikipedia-offers-ai-developers-article-data-kaggle-stop-automated-scraping/). Secondary. Checked 2026-10-22.
[^register]: [Wikimedia's 25th birthday gift (The Register, 16 January 2026)](https://www.theregister.com/2026/01/16/wikimedia_25_ai_partner_access/). Secondary. Checked 2026-10-22.
[^scoss]: [SCOSS current funding calls](https://scoss.org/how-it-works/current-funding-calls/). Primary. Checked 2026-10-22. No AI company named among funders.
[^counter-ai]: [Best practice on AI usage (COUNTER Metrics)](https://www.countermetrics.org/code-of-practice/best-practice/bp-ai/). Primary. Checked 2026-10-22.
[^edpb]: [EDPB Opinion 28/2024 on AI models (17 December 2024)](https://www.edpb.europa.eu/system/files/2024-12/edpb_opinion_202428_ai-models_en.pdf). Primary. Checked 2026-10-22.
[^elsevier-nl]: [Agreement between the Netherlands and Elsevier](https://www.elsevier.com/open-access/agreements/ukb-surf). Primary. Checked 2026-10-22. Signed by UNL, NFU, NWO-i, KNAW and 23 universities of applied sciences; articles submitted 1 January 2025 to 31 December 2026.
[^oaf-sn]: [Agreement registry: Springer Nature, UKB/SURF (OA Forward)](https://oaforward.org/community-resources/agreement-registry/sn2024ukb/). Secondary. Checked 2026-10-22. Period 1 January 2024 to 31 December 2026.
[^arxiv-robots]: [Scrapers selectively respect robots.txt directives (arXiv:2505.21733)](https://arxiv.org/abs/2505.21733). Study. Checked 2026-10-02.
[^cf-signals]: [Content Signals Policy (Cloudflare, 24 September 2025)](https://blog.cloudflare.com/content-signals-policy/). Primary. Checked 2026-10-22.
[^mit-default]: [Cloudflare will now block AI bots from crawling its clients' websites by default (MIT Technology Review, 1 July 2025)](https://www.technologyreview.com/2025/07/01/1119498/cloudflare-will-now-by-default-block-ai-bots-from-crawling-its-clients-websites/). Secondary. Checked 2026-10-02, not rechecked.
[^tdmrep-sample]: [TDMRep adoption survey (w3c-cg/tdm-reservation-protocol issue #62)](https://github.com/w3c-cg/tdm-reservation-protocol/issues/62). Study. Checked 2026-10-22. An independent measurement, not an official W3C survey.
[^gpai-signatories]: [The General-Purpose AI Code of Practice (European Commission)](https://digital-strategy.ec.europa.eu/en/policies/contents-code-gpai). Primary. Checked 2026-10-22.
[^zenodo-limits]: [New rate-limits to Search API (Zenodo blog, 25 November 2025)](https://blog.zenodo.org/2025/11/25/2025-11-14-search-api-updates/). Primary. Checked 2026-10-22.
[^sourcehut]: [git.sr.ht outage due to LLM crawlers (SourceHut status)](https://status.sr.ht/issues/2025-03-17-git.sr.ht-llms/). Primary. Checked 2026-10-22.
[^lwn-anubis]: [Anubis sends AI scraperbots to a well-deserved fate (LWN, 10 July 2025)](https://lwn.net/Articles/1028558/). Secondary. Checked 2026-10-22.
[^cf-signed-agents]: [The age of agents: cryptographically recognizing agent traffic (Cloudflare, 28 August 2025)](https://blog.cloudflare.com/signed-agents/). Primary. Checked 2026-10-22.
[^aws-waf]: [AWS WAF announces Web Bot Auth support (AWS, 21 November 2025)](https://aws.amazon.com/about-aws/whats-new/2025/11/aws-waf-web-bot-auth-support). Primary. Checked 2026-10-06, not rechecked.
[^akamai]: [Redefine trust: web bot authentication (Akamai, 10 November 2025)](https://www.akamai.com/blog/security/2025/nov/redefine-trust-web-bot-authentication). Primary. Checked 2026-10-22.
[^google-wba]: [Web Bot Auth (Google)](https://developers.google.com/crawling/docs/crawlers-fetchers/web-bot-auth). Primary. Checked 2026-10-06, not rechecked.
[^openai-bots]: [OpenAI crawlers](https://developers.openai.com/api/docs/bots). Primary. Checked 2026-10-22.
[^ietf-httpsig]: [draft-ietf-webbotauth-httpsig-protocol-00](https://datatracker.ietf.org/doc/draft-ietf-webbotauth-httpsig-protocol/00/). Primary. Checked 2026-10-22.
[^rsl]: [Really Simple Licensing (RSL) 1.0 Specification (RSL Collective)](https://rslstandard.org/rsl). Primary. Checked 2026-10-22.
[^ppc]: [What is Pay per crawl (Cloudflare docs, updated 28 July 2026)](https://developers.cloudflare.com/ai-crawl-control/features/pay-per-crawl/what-is-pay-per-crawl/). Primary. Checked 2026-10-22.
[^tollbit]: [TollBit](https://tollbit.com/) and [ProRata](https://www.prorata.ai/). Primary. Checked 2026-10-22.
[^wiley]: [Wiley and OUP confirm AI partnerships, CUP offers opt-in (Info Docket, 4 August 2024)](https://www.infodocket.com/2024/08/04/report-wiley-oup-confirm-ai-partnerships/). Secondary. Checked 2026-10-22.
[^arxiv-s3]: [bulk_data_s3 (arXiv info)](https://info.arxiv.org/help/bulk_data_s3.html). Primary. Checked 2026-10-22.
[^openalex-pricing]: [OpenAlex pricing (OpenAlex help, 11 August 2026)](https://help.openalex.org/hc/en-us/articles/24397762024087-Pricing). Primary. Checked 2026-10-22.
[^wmf-dumps]: [Wikimedia dump mirrors (Meta-Wiki)](https://meta.wikimedia.org/wiki/Mirroring_Wikimedia_project_XML_dumps). Primary. Checked 2026-10-22.
[^openaire-rs]: [Signposting and ResourceSync are now implemented in DSpace, DSpace-CRIS and OJS (OpenAIRE)](https://www.openaire.eu/signposting-and-resourcesync-are-now-implemented-in-dspace-dspace-cris-and-ojs). Secondary. Checked 2026-10-02, not rechecked.
[^common-pile]: [The Common Pile v0.1 (EleutherAI)](https://blog.eleuther.ai/common-pile/). Primary. Checked 2026-10-02, not rechecked.
[^dpi]: [The Data Provenance Initiative (Longpre et al., arXiv:2310.16787)](https://arxiv.org/abs/2310.16787). Study. Checked 2026-10-22 (abstract).
[^zenodo-access]: [Access requests (Zenodo help)](https://help.zenodo.org/docs/share/access-requests/). Primary. Checked 2026-10-02, not rechecked.
[^dataverse-guides]: [Dataset + File Management (Dataverse guides)](https://guides.dataverse.org/en/latest/user/dataset-management.html). Primary. Checked 2026-10-22.
[^hf-gated]: [Gated datasets (Hugging Face docs)](https://huggingface.co/docs/hub/en/datasets-gated). Primary. Checked 2026-10-22.
[^hf-croissant]: [Get Croissant metadata (Hugging Face docs)](https://huggingface.co/docs/dataset-viewer/croissant). Primary. Checked 2026-10-22.
[^datacite-rights]: [DataCite Metadata Schema 4.6: Rights](https://datacite-metadata-schema.readthedocs.io/en/4.6/properties/rights/). Primary. Checked 2026-10-02.
[^konsortswd]: [Improving research data findability with FAIR Signposting, KonsortSWD data centres (Zenodo)](https://zenodo.org/records/17151838). Study. Checked 2026-10-22.
[^duo]: [The Data Use Ontology to streamline responsible access to human biomedical datasets (PMC)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8591903/). Study. Checked 2026-10-02, not rechecked.
[^kb-lab]: [Access to sensitive data in a secure virtual research environment (KB Lab)](https://lab.kb.nl/news/access-sensitive-data-secure-virtual-research-environment). Primary. Listed as further reading in [gated requests](solutions/technical/access-passes/gated-requests.md); date checked not recorded.
[^datenraum]: [Datenraum Kultur (Fraunhofer FIT)](https://www.fit.fraunhofer.de/en/business-areas/human-centered-engineering-and-design/HCED_Research/datenraum-kultur.html). Primary. Checked 2026-10-02, not rechecked.
[^ccc]: [CCC expands annual copyright licence for higher education to include internal-use AI reuse rights (Copyright Clearance Center)](https://www.copyright.com/media-press-releases/ccc-copyright-clearance-center-expands-annual-copyright-license-for-higher-education-to-include-internal-use-ai-reuse-rights/). Primary. Checked 2026-10-02, not rechecked.
[^cf-radar]: [The crawl-to-click gap: Cloudflare data on AI bots, training, and referrals (Cloudflare, 29 August 2025)](https://blog.cloudflare.com/crawlers-click-ai-bots-training/). Primary. Checked 2026-10-22.
