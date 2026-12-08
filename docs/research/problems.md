# Problems

Date updated: 2026-12-07

What goes wrong when AI bots meet open content, and for whom. **Repositories** here means publication repositories, data repositories and the national library ([who this is for](../README.md#who-this-is-for)).

A large part of the reported trouble is bots scraping the web pages people read, such as item pages, search results and filter combinations, rather than files fetched through a bulk route. Bots at OAPEN, an open-access books platform, became trapped in faceted search (narrowing a search by year, author or type)[^hellman]. The GLAM-E Lab survey of cultural heritage institutions covers online collections[^glame]. [Peil](../peil/README.md) is a tool that repositories run on their access logs. It can test this at a Dutch repository, because it counts page, file and OAI-PMH (a protocol for harvesting metadata) requests for each kind of bot.

Each problem states who has it and the evidence found. Solutions are in [solutions/](solutions/); how well they answer each problem is in [gap-analysis.md](gap-analysis.md). Who wants what is in [stakeholders.md](stakeholders.md).

## Incentives: a lens, not a problem

Incentives are not a problem of their own. They explain why the problems below persist. The site that is crawled carries the cost of a crawl, and the bot operator gets the value. Nothing in HTTP makes the two meet. Without an incentive, a bot that ignores a site's rules loses nothing, and a bot that follows them gains nothing. An incentive is something outside the repository that rewards bots for following its terms or makes ignoring them costly. The incentives found are the default setting of a content delivery network (CDN, a service that stands in front of a website), a law with a penalty, and a deal with money in it. Each solution file has an "Incentives" section, and [gap-analysis.md](gap-analysis.md#incentives) brings them together.

## Kinds of openness: a lens, not a problem

The report defines three kinds of openness (rights, availability and service) in [Three kinds of content openness](../report/report.md#three-kinds-of-content-openness). Rights are what the licence allows, availability is where the content can be obtained, and service is whether, how fast and at whose cost a repository's server answers. Bots burden the service, and most of the problems below are problems of service. An open licence gives a repository no say over what readers do with the content, but the repository still decides whom its server answers and how often. So a repository can limit service and keep rights and availability open. Taking content offline changes availability, and reserving rights changes rights. A measure should say which of the three it changes.

## Problems of repositories

## Load

The service becomes slow or unavailable.

- **Who has it.** Repositories. The evidence below also comes from libraries, archives and museums abroad, open-source forges and documentation sites. Small repositories feel it first, because they have the least capacity.

- **Where it is documented.** Outside the Netherlands only. The cases come from surveys of repositories and of heritage institutions, and from reports by Zenodo (a research-data repository), the BMJ (a journal publisher) and SourceHut (a code host). None is Dutch. DANS's Data Stations and DataverseNL are data repositories on the infrastructure of SURF (the Dutch ICT cooperative for education and research). They filter bots with Anubis, an open-source challenge that makes a visitor's browser do a computation (proof of work) before the page is served. No public figures on bot traffic at Dutch repositories were found. Last checked 2026-10-22.

- **Evidence.**

    - **Repositories.** A survey by COAR (the Confederation of Open Access Repositories) received 66 responses. "Over 90% of survey respondents indicated their repository is encountering aggressive bots, usually more than once a week" (COAR, 3 June 2025[^coar-survey]).
    - **Cultural heritage.** Of 43 institutions in the GLAM-E Lab survey, 39 had a recent rise in traffic, and 27 of those 39 blamed AI training bots. One server graph shows load at "an unsustainable 100%" (GLAM-E Lab, June 2025[^glame]). Neither this survey nor the COAR survey gives shares of load by bot type.
    - **Open-access books.** Bots took OAPEN down "for a day or two". They use "as many connections as you have room for" and become trapped in faceted search (Hellman, 21 March 2025[^hellman]).
    - **Research data.** Zenodo reports bots that bypass its rate limits (caps on the requests one client may make). Limits alone no longer suffice (Zenodo, 28 January 2026[^zenodo-jan]; Zenodo, November 2025[^zenodo-limits]).
    - **Journals.** At BMJ, "bot traffic on our journal websites has now surpassed real user traffic" (Mulvany, 25 March 2025[^mulvany]).
    - **Forges.** SourceHut's git service was down for 168 hours 30 minutes, from 17 to 24 March 2025 (SourceHut status[^sourcehut]).
    - **Libraries.** The archives of Duke University blocked more than 4 million requests a day with a proof-of-work challenge (LWN, a Linux news site, 2025[^lwn-anubis]).

GLAM-E Lab distinguishes problems that more server capacity can fix from problems about openness that capacity cannot fix. Wikimedia (the foundation that runs Wikipedia) shows why capacity is costly: bots request the rarely used pages that are not in a cache (see [Cost](#cost)).

## Cost

Bandwidth, hardware and staff time, and who pays for them.

- **Who has it.** Every repository under [load](#load). For non-commercial repositories the cost is paid from budgets meant for their users.

- **Where it is documented.** Outside the Netherlands only. The Wikimedia Foundation runs Wikipedia and reports what bots cost its servers. Read the Docs, a documentation host, priced one crawler's traffic. Nothing Dutch was found. Last checked 2026-10-22.

- **Evidence.**

    - Bots are about 35% of Wikimedia pageviews but at least 65% of its most resource-consuming traffic, because they read pages that are not in a cache. Bandwidth for multimedia downloads grew by 50% (Wikimedia Diff, 1 April 2025[^wikimedia-crawlers]).
    - One crawler downloaded 73 TB from Read the Docs in May 2024. Blocking AI crawlers cut its bandwidth by 75%. Read the Docs estimates the cost of such traffic at "around $50/day, or $1,500/month" (Read the Docs, 25 July 2024[^rtd]).
    - DOAJ, the Directory of Open Access Journals, reports traffic up 419% in the second half of 2025 over a year earlier. It says its fixes "increased our server spend significantly" but gives no amount (DOAJ, 26 January 2026[^doaj-2026]). No research repository was found that publishes what crawler traffic costs it (searched 2026-12-07).
    - Defences cost too. A proof-of-work challenge or a CDN rule needs configuration, and each brings complaints from blocked users (see [Caught in the net](#caught-in-the-net)).

## Setting the rules

Saying what is allowed for each use: training, answers and search.

- **Who has it.** Any repository that wants to allow some uses and refuse others. Repositories often want research use and search, and are unsure about training.

- **Where it is documented.** In the Netherlands. All eleven Dutch university portals checked run on Elsevier's Pure, the software behind the portals, and send the header `tdm-reservation: 0`. The header states that text and data mining rights are not reserved. It is the vendor's default, so the libraries did not choose it. It also covers content whose rights the libraries may not hold. In *DPG Media v. HowardsHome* a Dutch court found in 2024 that the publishers had not shown a machine-readable reservation. The appeal court ruled in 2026 that the activity was not text and data mining and did not rule on this point, so that remark carries little weight now. See [the Netherlands](landscape/netherlands.md), [TDMRep](solutions/technical/usage-signals/tdmrep.md) and [case law](context/case-law.md). Last checked 2026-12-01.

- **Evidence.**

    - robots.txt, the file in which a site tells crawlers what they may fetch, addresses crawlers by name and has no field for a use. Separating uses works only if each operator runs a separate crawler for each use. Some do not: Cloudflare (a web infrastructure company) treats a crawler that mixes uses by the strictest rule, so blocking training also blocks Googlebot (Cloudflare, 1 July 2026[^cf-july]).
    - Sites restrict crawlers more often. From 2023 to 2024, 28% or more of the most actively maintained, critical sources in C4 (a web text collection used to train AI models) became fully restricted (Consent in Crisis[^consent-crisis]).
    - Few machine-readable statements of use exist. TDMRep was on 28 of 7,282 sites in one broad sample ([TDMRep](solutions/technical/usage-signals/tdmrep.md)). The most widely deployed statement of use, Content Signals, is on over 3.8 million domains because Cloudflare writes it by default (Cloudflare[^cf-signals]).
    - A reservation that is not machine-readable enough may fail in court. The Dutch *DPG Media v. HowardsHome* case is the example at first instance. The appeal court did not rule on this point, so the remark carries little weight now. See [case law](context/case-law.md).
    - The EU Intellectual Property Office (EUIPO) wrote: "No single opt-out mechanism has emerged" (EUIPO Executive Briefing, 2025[^euipo], pp. 7–8).

## Getting rules followed

Making bots follow the law, licences and house rules.

- **Who has it.** Every repository that sets a rule. House rules (rate limits, terms of use) count as much as law and licences.

- **Where it is documented.** Outside the Netherlands only. The cases come from an academic study of whether AI crawlers obey robots.txt, a report by Cloudflare (a web infrastructure company) on the crawler of Perplexity (an AI search service), and Zenodo (a research-data repository). Nothing Dutch was found. Last checked 2026-10-22.

- **Evidence.**

    - AI crawlers follow robots.txt inconsistently (arXiv:2505.21733[^arxiv-robots]).
    - Cloudflare saw Perplexity crawl through an undeclared browser user agent (the string with which a client identifies itself) and from IP addresses outside its published ranges, ignoring robots.txt. The figures were 20 to 25 million declared requests a day and 3 to 6 million undeclared (Cloudflare, 4 August 2025[^cf-perplexity]). Perplexity said Cloudflare got "almost everything wrong" (Perplexity, 4 August 2025[^perplexity-reply]).
    - Operators exempt fetches that a user starts. OpenAI: "Because these actions are initiated by a user, robots.txt rules may not apply." Perplexity, Meta and Amazon state similar exemptions ([crawler operator policies](solutions/rules-and-norms/codes-of-conduct/crawler-operator-policies.md)).
    - Bots bypass rate limits (Zenodo, January 2026[^zenodo-jan]).
    - Whether a downloaded document was used in training can hardly be checked. Tests that try to show that a document was used in training do barely better than chance (Duan et al., arXiv:2402.07841[^duan]).

## Knowing who is there

Telling whether a bot is who it claims to be, and who answers for it.

- **Who has it.** Repositories that want to treat bots differently, and anyone who counts bot traffic.

- **Where it is documented.** Outside the Netherlands only. The cases come from OAPEN's open-access books platform as reported on the blog Go To Hellman, and from Cloudflare (a web infrastructure company), LWN (a Linux news site) and the Wikimedia Foundation (the operator of Wikipedia). Nothing Dutch was found. Last checked 2026-10-22.

- **Evidence.**

    - A user agent is a string anyone can send. Bots send "randomly generated user-agent strings" (Hellman, 2025[^hellman]). Perplexity's undeclared crawler presented itself as Chrome on macOS (Cloudflare, 2025[^cf-perplexity]).
    - The traffic that is hardest to identify may come from scrapers that do not declare themselves. Wikimedia reports scrapers that spoof user agents and use residential proxies (proxies on home internet connections) (Wikimedia Foundation, 16 July 2026[^wmf-2026]). LWN found that declared bots were mostly identifiable (LWN, 10 July 2026[^lwn-2026]). Whether these scrapers or declared crawlers cause most of the load is not known ([gap 2](gap-analysis.md#the-gaps)).
    - Cryptographic signatures that let a bot prove its identity exist ([Web Bot Auth](solutions/technical/bot-verification/web-bot-auth.md)), but the large training crawlers do not use them.

## Losing sight

Usage statistics distorted by bots, and fewer visits and citations coming back.

- **Who has it.** Repositories and publishers that report usage to funders, authors and libraries.

- **Where it is documented.** Outside the Netherlands only. The cases come from the BMJ, a journal publisher, and from IRUS, the usage statistics service of Jisc (the UK body for digital services in education and research) for UK repositories. IRUS leaves out robots under the rules of COUNTER, the standard for reporting usage statistics. No Dutch platform was measured. Last checked 2026-10-22.

- **Evidence.**

    - Statistics remove robots and do not count them. IRUS excludes robots. No platform was found that reports agent use under COUNTER's new `Access_Method: Agent` ([COUNTER agent metrics](solutions/technical/measuring-bot-traffic/counter-agent-metrics.md)).
    - Bots now outnumber people at some sites (BMJ, above), so a count that misses even a share of them is no longer a count of readers.
    - Fewer visits come back from AI answers (see [Nothing comes back](#nothing-comes-back)).

## Nothing comes back

No attribution, money or contribution in return for use.

- **Who has it.** Every site that is crawled, and most of all repositories, because they have no paid product to sell.

- **Where it is documented.** Outside the Netherlands only. The cases come from figures by Cloudflare, a web infrastructure company, on how many pages bots crawl for each visitor they send back. They also come from finding no AI company that pays through Cloudflare's pay per crawl or through TollBit. Pay per crawl charges AI crawlers per request. TollBit is a company that meters AI use and pays publishers. No Dutch case was found. GPT-NL, a Dutch language model built by TNO, SURF and NFI, gets its content by agreement and does not scrape, so it is not a case. Last checked 2026-10-22.

- **Evidence.**

    - Over 12 months, 80% of AI crawling was for training, 18% for search and 2% for user actions. In January 2025 Anthropic's crawlers made 286,930 requests per visit sent back. By July, the figure was 38,066 (Cloudflare, 29 August 2025[^cf-radar]).
    - Money flows mostly through bilateral deals with large publishers and Wikimedia ([publisher AI deals](solutions/agreements/licensing-deals/publisher-ai-deals.md), [Wikimedia Enterprise](solutions/agreements/give-back-schemes/wikimedia-enterprise.md)). No AI company was found named as paying under Cloudflare's pay per crawl or TollBit (searched 2026-10-22; [integrated offerings](landscape/integrated-offerings.md)).
    - No sign was found that pooled funds for open infrastructure, such as SCOSS (a pool of institutional funds for open infrastructure), take AI money (checked 2026-10-22; [SCOSS](solutions/agreements/give-back-schemes/scoss-funds.md)).

## Problems of reusers

Reusers are researchers, AI developers, archives and aggregators (services that collect content from many sites) that copy content by machine.

## No clean route

Unclear or conflicting terms, and no cheap legal way to get content in bulk.

- **Who has it.** Researchers, AI developers who want to follow the terms, and aggregators.

- **Where it is documented.** Outside the Netherlands only. The cases come from the Data Provenance Initiative, a study of licence information on dataset hosts, from Consent in Crisis, a study of how websites restrict AI training data, and from Creative Commons, the organisation behind the CC licences. Nothing Dutch was found. Last checked 2026-10-22.

- **Evidence.**

    - Licence metadata is often missing or wrong. On popular dataset hosts, over 70% of licences were omitted and over 50% were miscategorised (Longpre et al., arXiv:2310.16787[^dpi]).
    - Terms of service and robots.txt often contradict each other (Consent in Crisis[^consent-crisis]).
    - Creative Commons says that AI labs read a conditional permission ("yes, if") as a refusal ("no") (Creative Commons, 21 September 2026[^cc-sands]).
    - Bulk routes are not available everywhere. Some sites publish dumps (complete copies of their content for download), many do not, and the sites that do are scraped anyway ([data dumps](solutions/technical/bulk-downloads/data-dumps.md)).

## Caught in the net

Legitimate harvesters, archives and research tools get blocked.

- **Who has it.** Archives, research crawlers, aggregators, and readers who connect to a site through an institution or proxy.

- **Where it is documented.** Outside the Netherlands only. The cases are the Internet Archive (which runs the Wayback Machine), the BMJ (a journal publisher) and Duke University Libraries. No Dutch harvester has been shown blocked. In the Netherlands, Delpher and DBNL, the digitised collections of the KB (the Dutch national library), block every crawler that is not on a list of search and social media bots. The KB says this targets commercial crawling and will not hinder academic research. Last checked 2026-12-02.

- **Evidence.**

    - More than 340 local news outlets limit the Internet Archive's crawlers because they are concerned that AI companies take their content from the Archive (Nieman Lab, 20 May 2026[^nieman-ia]).
    - BMJ's Cloudflare bot protection stopped some internal APIs and broke IP-based institutional access and proxy services (Mulvany, 2025[^mulvany]).
    - Duke's proof-of-work challenge caused about 12 user problems a week (LWN, 2025[^lwn-anubis]).
    - An allow-list (a list of the only crawlers permitted) excludes everything that is not on it. The robots.txt of Delpher and DBNL blocks every crawler except a list of search and social bots ([library positions](solutions/rules-and-norms/sector-positions/library-positions.md)), so it asks research harvesters not to crawl these collections.

## Shared problems

More than one party has these: repositories, reusers, and people whose personal data is in the content.

## Gatekeeping

A few companies decide which bots are admitted and on what terms. Most are CDNs, such as Cloudflare, that stand in front of a website and decide which requests are admitted. A repository that wants to admit checked bots, or to be paid, has to use one of these companies or a broker. A new crawler that is not on their lists is excluded.

- **Who has it.** Repositories and newcomers on both sides. Repositories no longer set the rules in front of their own site.

- **Where it is documented.** In the Netherlands. Eleven Dutch university portals run on Elsevier's Pure. DNS records show that Elsevier configures the Cloudflare CDN in front of them, so the universities do not set its rules (see [the Netherlands](landscape/netherlands.md)). The other cases come from Cloudflare itself and from Brookings, a US think tank. Last checked 2026-12-03.

- **Evidence.**

    - Cloudflare combines four roles: default blocker, registrar of verified bots, merchant of record (the party that collects the payment) for pay per crawl and, with Human Native, marketplace ([integrated offerings](landscape/integrated-offerings.md#analysis)).
    - Every integrated offering with a payment route that was found is run by a company between the site and the bot ([integrated offerings](landscape/integrated-offerings.md)). Brookings calls this "same gatekeepers, new tollbooths[^brookings]".
    - Allow-lists of known bots favour established crawlers: a new search engine or research crawler is not on them ([bot registries](solutions/technical/bot-verification/bot-registries.md)).

## Personal data

Personal data in scraped content. Copyright tools do not address it.

- **Who has it.** People whose data is in research data, interviews and social media corpora, and repositories that publish such data under an open licence.

- **Where it is documented.** Not documented. The European Data Protection Board, the EU body of national data protection authorities, says scraped data "may contain personal data". That is a regulator stating a possibility. No actual case was found. Last checked 2026-10-22.

- **Evidence.**

    - The European Data Protection Board says scraped data "may contain personal data", that legitimate interest is not a default basis for training, and that a model is not automatically anonymous (EDPB Opinion 28/2024, 17 December 2024[^edpb]). See [personal data](context/personal-data.md).
    - No statement of use, licence or pass in [solutions/](solutions/) carries a data-protection condition. The exceptions are [use-condition matching](solutions/technical/access-passes/use-condition-matching.md), in genomics, and [compute to data](solutions/technical/after-the-download/compute-to-data.md), for sensitive data.

## Further reading

- [Bots are scraping open data: how should researchers respond? (Nature, 8 June 2026)](https://www.nature.com/articles/d41586-026-01689-0)
- [AI scraping bots are breaking open libraries, archives and museums (404 Media)](https://www.404media.co/ai-scraping-bots-are-breaking-open-libraries-archives-and-museums/)
- [AI scraper report (Michael Weinberg, 25 June 2025)](https://michaelweinberg.org/blog/2025/06/25/ai-scraper-report/)
- [FAQ: publishers blocking the Wayback Machine (Internet Archive)](https://help.archive.org/help/faq-publishers-blocking-the-wayback-machine/)

[^coar-survey]: [Open repositories are being profoundly impacted by AI bots and other crawlers: results of a COAR survey](https://coar-repositories.org/news-updates/open-repositories-are-being-profoundly-impacted-by-ai-bots-and-other-crawlers-results-of-a-coar-survey/). Study. Checked 2026-10-22.
[^glame]: [Are AI bots knocking cultural heritage offline? (GLAM-E Lab, June 2025)](https://www.glamelab.org/files/Are_AI_Bots_Knocking_Cultural_Heritage_Offline.pdf). Study. Checked 2026-10-22.
[^hellman]: [AI bots are destroying Open Access (Go To Hellman, 21 March 2025)](https://go-to-hellman.blogspot.com/2025/03/ai-bots-are-destroying-open-access.html?m=1). Secondary. Checked 2026-10-22.
[^zenodo-jan]: [Zenodo: improvements and support expectations (28 January 2026)](https://blog.zenodo.org/2026/01/28/2026-01-28-improvements-and-support-expectations/). Primary. Checked 2026-10-22.
[^zenodo-limits]: [New rate-limits to Search API (Zenodo blog, 25 November 2025)](https://blog.zenodo.org/2025/11/25/2025-11-14-search-api-updates/). Primary. Checked 2026-10-22.
[^mulvany]: [AI bot traffic: a real problem right now (Ian Mulvany, BMJ, 25 March 2025)](https://world.hey.com/ian.mulvany/ai-bot-traffic-a-real-problem-right-now-a6a513a3). Primary. Checked 2026-10-22.
[^sourcehut]: [git.sr.ht outage due to LLM crawlers (SourceHut status)](https://status.sr.ht/issues/2025-03-17-git.sr.ht-llms/). Primary. Checked 2026-10-22.
[^lwn-anubis]: [Anubis sends AI scraperbots to a well-deserved fate (LWN, 10 July 2025)](https://lwn.net/Articles/1028558/). Secondary. Checked 2026-10-22.
[^wikimedia-crawlers]: [How crawlers impact the operations of the Wikimedia projects (Wikimedia Diff, 1 April 2025)](https://diff.wikimedia.org/2025/04/01/how-crawlers-impact-the-operations-of-the-wikimedia-projects/). Primary. Checked 2026-10-22.
[^rtd]: [AI crawlers need to be more respectful (Read the Docs, 25 July 2024)](https://about.readthedocs.com/blog/2024/07/ai-crawlers-abuse/). Primary. Checked 2026-10-22.
[^doaj-2026]: [Open access vs open excess: DOAJ and AI scraper bots (DOAJ blog, 26 January 2026)](https://blog.doaj.org/2026/01/26/open-access-vs-open-excess-doaj-and-ai-scraper-bots). Primary. Checked 2026-12-07.
[^cf-july]: [Content Independence Day: AI options (Cloudflare, 1 July 2026)](https://blog.cloudflare.com/content-independence-day-ai-options/). Primary. Checked 2026-10-22.
[^consent-crisis]: [Consent in Crisis, arXiv:2407.14933](https://arxiv.org/abs/2407.14933). Study. Checked 2026-10-22 (abstract).
[^cf-signals]: [Content Signals Policy (Cloudflare, 24 September 2025)](https://blog.cloudflare.com/content-signals-policy/). Primary. Checked 2026-10-22.
[^euipo]: [EUIPO, Development of Generative AI from a Copyright Perspective, Executive Briefing, 2025](https://mk.gov.cz/doc/cms_library/2025_genai_from_copyright_perspective_executive_brief_en-20582.pdf). Primary. Checked 2026-10-22.
[^arxiv-robots]: [Scrapers selectively respect robots.txt directives (arXiv:2505.21733)](https://arxiv.org/abs/2505.21733). Study. Checked 2026-10-02.
[^cf-perplexity]: [Perplexity is using stealth, undeclared crawlers (Cloudflare, 4 August 2025)](https://blog.cloudflare.com/perplexity-is-using-stealth-undeclared-crawlers-to-evade-website-no-crawl-directives/). Primary. Checked 2026-10-22.
[^perplexity-reply]: [Agents or bots? (Perplexity, 4 August 2025)](https://hub-prod.perplexity.ai/hub/blog/agents-or-bots-making-sense-of-ai-on-the-open-web). Primary. Checked 2026-10-22.
[^duan]: [Do membership inference attacks work on large language models? (Duan et al., arXiv:2402.07841)](https://arxiv.org/abs/2402.07841). Study. Checked 2026-10-22.
[^lwn-2026]: [An update on the scraper situation (LWN, 10 July 2026)](https://lwn.net/Articles/1081915/). Secondary. Checked 2026-10-22.
[^wmf-2026]: [The cost of "free": how Wikimedia Enterprise protects Wikipedia in the AI era (Wikimedia Foundation, 16 July 2026)](https://wikimediafoundation.org/news/2026/07/16/wikimedia-enterprise-protecting-wikipedia-ai/). Primary. Checked 2026-10-22.
[^cf-radar]: [The crawl-to-click gap: Cloudflare data on AI bots, training, and referrals (Cloudflare, 29 August 2025)](https://blog.cloudflare.com/crawlers-click-ai-bots-training/). Primary. Checked 2026-10-22.
[^dpi]: [The Data Provenance Initiative (Longpre et al., arXiv:2310.16787)](https://arxiv.org/abs/2310.16787). Study. Checked 2026-10-22.
[^cc-sands]: [A principled approach as the sands shift (Creative Commons, 21 September 2026)](https://creativecommons.org/2026/09/21/a-principled-approach-as-the-sands-shift/). Primary. Checked 2026-10-22.
[^nieman-ia]: [More than 340 local news outlets are limiting the Internet Archive's access (Nieman Lab, 20 May 2026)](https://www.niemanlab.org/2026/05/more-than-340-local-news-outlets-are-limiting-the-internet-archives-access-to-their-journalism/). Secondary. Checked 2026-10-22.
[^brookings]: [Same gatekeepers, new tollbooths in the AI content licensing market (Brookings)](https://www.brookings.edu/articles/same-gatekeepers-new-tollbooths-in-the-ai-content-licensing-market/). Secondary. Checked 2026-10-22.
[^edpb]: [EDPB Opinion 28/2024 on AI models (17 December 2024)](https://www.edpb.europa.eu/system/files/2024-12/edpb_opinion_202428_ai-models_en.pdf). Primary. Checked 2026-10-22.
