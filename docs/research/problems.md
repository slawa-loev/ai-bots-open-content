# Problems

Date updated: 2026-12-07

What goes wrong when AI bots meet open content, and for whom. **Repositories** here means publication repositories, data repositories and the national library ([who this is for](../README.md#who-this-is-for)).

A large part of the trouble reported is bots scraping the web pages people read, such as item pages, search results and filter combinations, rather than bulk downloads of files. OAPEN's bots got trapped in faceted search[^hellman], and the GLAM-E Lab survey is about online collections[^glame]. [Peil](../peil/README.md) can test this at a Dutch repository: it counts page, file and OAI-PMH requests for each kind of bot.

Each problem names who has it and the evidence found. Solutions are in [solutions/](solutions/); how well they answer each problem is in [gap-analysis.md](gap-analysis.md). Who wants what is in [stakeholders.md](stakeholders.md).

## Incentives: a lens, not a problem

Incentives are not a problem of their own. They explain why the problems below persist. The host carries the cost of a crawl, and the bot operator gets the value. Nothing in HTTP makes the two meet: a bot that ignores a host's rules loses nothing, and a bot that follows them gains nothing, unless someone adds a lever. The levers found are a CDN's default setting, a law with a penalty, and a deal with money in it. Each solution file has an "Incentives" section, and [gap-analysis.md](gap-analysis.md#incentives) draws them together.

## Kinds of openness: a lens, not a problem

Open access used to treat three things as one, because serving a reader was cheap:

- **Rights**: what anyone may do with the content. The licence sets them, for example CC BY.
- **Availability**: whether the content can be had somewhere, from the repository, a mirror or a bulk channel.
- **Service**: whether the repository's server answers a given client, how fast, and who pays for it.

The three do not stack. CC BY content can be offline, and in-copyright content can be served to anyone. Bots press on service, and most of the problems below are problems of service. An open licence gives a repository no say over what readers do with the content, but the repository still decides whom its server answers and how often. So a repository can limit service and keep rights and availability open. Wikimedia does this with free content and free dumps, plus a paid tier for heavy machine use ([Wikimedia Enterprise](solutions/agreements/give-back-schemes/wikimedia-enterprise.md)). Taking content offline changes availability, and reserving rights changes rights. Those two change what open access means, so a measure should say which of the three it changes.

## Problems of repositories

## Load

The service slows down or falls over.

- **Who has it.** Repositories. The evidence below also comes from libraries, archives and museums abroad, open-source forges and documentation sites. Small repositories feel it first, because they have the least capacity.

- **Where it is documented.** Outside the Netherlands only. The cases come from surveys of repositories and of heritage institutions, and from reports by Zenodo (a research-data repository), the BMJ (a journal publisher) and SourceHut (a code host). None is Dutch. DANS's Data Stations and DataverseNL, data repositories on SURF's infrastructure, filter bots with Anubis, an open-source proof-of-work challenge, but no public figures on bot traffic at Dutch repositories were found. Last checked 2026-10-22.

- **Evidence.**

    - **Repositories.** A COAR survey received 66 responses. "Over 90% of survey respondents indicated their repository is encountering aggressive bots, usually more than once a week" (COAR, 3 June 2025[^coar-survey]).
    - **Cultural heritage.** Of 43 institutions in the GLAM-E Lab survey, 39 had a recent rise in traffic, and 27 of those 39 blamed AI training bots. One server graph shows load at "an unsustainable 100%" (GLAM-E Lab, June 2025[^glame]).
    - **Open-access books.** Bots took OAPEN down "for a day or two". They use "as many connections as you have room for" and get trapped in faceted search (Hellman, 21 March 2025[^hellman]).
    - **Research data.** Zenodo reports bots that get round its rate limits; limits alone no longer suffice (Zenodo, 28 January 2026[^zenodo-jan], Zenodo, November 2025[^zenodo-limits]).
    - **Journals.** At BMJ, "bot traffic on our journal websites has now surpassed real user traffic" (Mulvany, 25 March 2025[^mulvany]).
    - **Forges.** SourceHut's git service was down for 168 hours 30 minutes, from 17 to 24 March 2025 (SourceHut status[^sourcehut]).
    - **Libraries.** Duke's archives blocked more than 4 million requests a day with a proof-of-work challenge (LWN, 2025[^lwn-anubis]).

GLAM-E Lab separates problems more server capacity can fix from problems about openness that it cannot. Wikimedia shows why capacity is costly: bots hit the uncached long tail (see [Cost](#cost)).

## Cost

Bandwidth, hardware and staff time, and who pays for them.

- **Who has it.** Every repository under [load](#load). For non-commercial repositories the cost comes out of budgets meant for their users.

- **Where it is documented.** Outside the Netherlands only. The figures come from the Wikimedia Foundation, which runs Wikipedia and reports what bots cost its servers, and from Read the Docs, a documentation host that priced one crawler's traffic. Nothing Dutch was found. Last checked 2026-10-22.

- **Evidence.**

    - Bots are about 35% of Wikimedia pageviews but at least 65% of its most resource-consuming traffic, because they read pages no cache holds. Bandwidth for multimedia downloads grew by 50% (Wikimedia Diff, 1 April 2025[^wikimedia-crawlers]).
    - One crawler downloaded 73 TB from Read the Docs in May 2024. Read the Docs estimates the cost of such traffic at "around $50/day, or $1,500/month" (Read the Docs, 25 July 2024[^rtd]).
    - DOAJ reports traffic up 419% in the second half of 2025 over a year earlier, and says its fixes "increased our server spend significantly"; it gives no amount (DOAJ, 26 January 2026[^doaj-2026]). No research repository was found that publishes what crawler traffic costs it (searched 2026-12-07).
    - Defences cost too: a proof-of-work challenge or a CDN rule needs setting up, and each brings complaints from blocked users (see [Caught in the net](#caught-in-the-net)).

## Setting the rules

Saying what is allowed, split by use: training, answers, search.

- **Who has it.** Any repository that wants to allow some uses and not others. Repositories often want research use and search, and are unsure about training.

- **Where it is documented.** In the Netherlands. All eleven Dutch university portals checked run on Elsevier's Pure and send `tdm-reservation: 0`, which says text and data mining rights are not reserved. That is the vendor's default, so the libraries did not choose it, and it covers content they may not hold the rights to. In DPG Media v HowardsHome a Dutch court found in 2024 that the publishers had not shown a machine-readable reservation, but the appeal court ruled in 2026 that the activity was not text and data mining and did not rule on this point, so that remark carries little weight now. See [the Netherlands](landscape/netherlands.md), [TDMRep](solutions/technical/usage-signals/tdmrep.md) and [case law](context/case-law.md). Last checked 2026-12-01.

- **Evidence.**

    - robots.txt names crawlers, not uses. A use split only works if each operator runs a separate crawler per use, and some do not: Cloudflare treats crawlers that mix uses by the strictest rule, so blocking training also blocks Googlebot (Cloudflare, 1 July 2026[^cf-july]).
    - Hosts are restricting more. In 2023 to 2024, 28% or more of the most actively maintained, critical sources in C4 became fully restricted (Consent in Crisis[^consent-crisis]).
    - Signals that state uses are few. TDMRep was on 28 of 7,282 hosts in one broad sample ([TDMRep](solutions/technical/usage-signals/tdmrep.md)). The widest use signal, Content Signals, sits on over 3.8 million domains because Cloudflare writes it by default (Cloudflare[^cf-signals]).
    - A reservation that is not machine-readable enough may lose in court. The Dutch *DPG Media v. HowardsHome* case is the example at first instance; the appeal court did not rule on this point, so the remark carries little weight now. See [case law](context/case-law.md).
    - "No single opt-out mechanism has emerged" (EUIPO Executive Briefing, 2025[^euipo], pp. 7–8).

## Getting rules followed

Making bots follow the law, licences and house rules.

- **Who has it.** Every repository that sets a rule. House rules (rate limits, terms of use) count as much as law and licences.

- **Where it is documented.** Outside the Netherlands only. The cases come from an academic study of whether AI crawlers obey robots.txt, a report by Cloudflare (a web infrastructure company) on the crawler of Perplexity (an AI search service), and Zenodo (a research-data repository). Nothing Dutch was found. Last checked 2026-10-22.

- **Evidence.**

    - AI crawlers follow robots.txt inconsistently (arXiv:2505.21733[^arxiv-robots]).
    - Cloudflare saw Perplexity crawl through an undeclared browser user agent and IP addresses outside its published ranges, ignoring robots.txt: 20 to 25 million declared requests a day, and 3 to 6 million undeclared (Cloudflare, 4 August 2025[^cf-perplexity]). Perplexity said Cloudflare got "almost everything wrong" (Perplexity, 4 August 2025[^perplexity-reply]).
    - Operators exempt fetches a user starts. OpenAI: "Because these actions are initiated by a user, robots.txt rules may not apply." Perplexity, Meta and Amazon say similar ([crawler operator policies](solutions/rules-and-norms/codes-of-conduct/crawler-operator-policies.md)).
    - Bots get round rate limits (Zenodo, January 2026[^zenodo-jan]).
    - After the download nothing can be checked. Tests that try to show a document was used in training do barely better than chance (Duan et al., arXiv:2402.07841[^duan]).

## Knowing who is there

Telling whether a bot is who it claims to be, and who answers for it.

- **Who has it.** Repositories that want to treat bots differently, and anyone who counts bot traffic.

- **Where it is documented.** Outside the Netherlands only. The cases come from OAPEN's open-access books platform as reported on the blog Go To Hellman, and from Cloudflare (a web infrastructure company), LWN (a Linux news site) and the Wikimedia Foundation, which runs Wikipedia. Nothing Dutch was found. Last checked 2026-10-22.

- **Evidence.**

    - A user agent is a string anyone can send. Bots send "randomly generated user-agent strings" (Hellman, 2025[^hellman]), and Perplexity's undeclared crawler posed as Chrome on macOS (Cloudflare, 2025[^cf-perplexity]).
    - The hardest traffic may come from someone else. LWN found no evidence that frontier AI companies use residential proxies, and found declared bots mostly identifiable (LWN, 10 July 2026[^lwn-2026]). Wikimedia reports scrapers that spoof user agents and use residential proxies (Wikimedia Foundation, 16 July 2026[^wmf-2026]).
    - Signatures exist but the big training crawlers do not use them ([Web Bot Auth](solutions/technical/bot-verification/web-bot-auth.md)).

## Losing sight

Usage statistics distorted by bots, and fewer visits and citations coming back.

- **Who has it.** Repositories and publishers that report usage to funders, authors and libraries.

- **Where it is documented.** Outside the Netherlands only. The cases come from the BMJ, a journal publisher, and from IRUS, Jisc's usage statistics service for UK repositories, which leaves out robots under the COUNTER rules. No Dutch platform was measured. Last checked 2026-10-22.

- **Evidence.**

    - Statistics remove robots; they do not count them. IRUS excludes robots, and no platform was found that reports agent use under COUNTER's new `Access_Method: Agent` ([COUNTER agent metrics](solutions/technical/measuring-bot-traffic/counter-agent-metrics.md)).
    - Bots now outnumber people at some hosts (BMJ, above), so a count that misses even a share of them is no longer a count of readers.
    - Fewer visits come back from AI answers: see [Nothing comes back](#nothing-comes-back).

## Nothing comes back

No attribution, money or contribution in return for use.

- **Who has it.** Every host, but most of all repositories, which have no paid product to sell.

- **Where it is documented.** Outside the Netherlands only. The cases come from figures by Cloudflare, a web infrastructure company, on how many pages bots crawl for each visitor they send back. They also come from finding no AI company that pays through Cloudflare's pay per crawl, which charges AI crawlers per request, or through TollBit, a company that meters AI use and pays publishers. No Dutch case was found. GPT-NL, a Dutch language model built by TNO, SURF and NFI, gets its content by agreement and does not scrape, so it is not a case. Last checked 2026-10-22.

- **Evidence.**

    - Over 12 months, 80% of AI crawling was for training, 18% for search and 2% for user actions. In January 2025 Anthropic's crawlers made 286,930 requests per visit sent back; by July, 38,066 (Cloudflare, 29 August 2025[^cf-radar]).
    - Money flows mostly through bilateral deals with large publishers and Wikimedia ([publisher AI deals](solutions/agreements/licensing-deals/publisher-ai-deals.md), [Wikimedia Enterprise](solutions/agreements/give-back-schemes/wikimedia-enterprise.md)). No AI company was found named as paying under Cloudflare's pay per crawl or TollBit ([integrated offerings](landscape/integrated-offerings.md)).
    - Pooled funds for open infrastructure, such as SCOSS, take no AI money, as far as was found ([SCOSS](solutions/agreements/give-back-schemes/scoss-funds.md)).

## Problems of reusers

Reusers are researchers, AI developers, archives and aggregators that copy content by machine.

## No clean route

Unclear or conflicting terms, and no cheap legal way to get content in bulk.

- **Who has it.** Researchers, AI developers who want to do it properly, and aggregators.

- **Where it is documented.** Outside the Netherlands only. The cases come from the Data Provenance Initiative, a study of licence information on dataset hosts, from Consent in Crisis, a study of how websites restrict AI training data, and from Creative Commons, the organisation behind the CC licences. Nothing Dutch was found. Last checked 2026-10-22.

- **Evidence.**

    - Licence metadata is often missing or wrong: over 70% of licences omitted and over 50% miscategorised on popular dataset hosts (Longpre et al., arXiv:2310.16787[^dpi]).
    - Terms of service and robots.txt often contradict each other (Consent in Crisis[^consent-crisis]).
    - Conditional permission reads as refusal: Creative Commons says AI labs read a "yes, if" as "no" (Creative Commons, 21 September 2026[^cc-sands]).
    - Bulk routes are uneven. Some hosts publish dumps, many do not, and those that do get scraped anyway ([data dumps](solutions/technical/bulk-downloads/data-dumps.md)).

## Caught in the net

Legitimate harvesters, archives and research tools get blocked.

- **Who has it.** Archives, research crawlers, aggregators, and readers who reach a site through an institution or proxy.

- **Where it is documented.** Outside the Netherlands only. The cases are the Internet Archive (which runs the Wayback Machine), the BMJ (a journal publisher) and Duke University Libraries. Delpher and DBNL, the digitised collections of the KB (the Dutch national library), block every crawler that is not on a list of search and social media bots. The KB says this targets commercial crawling and will not hinder academic research. No Dutch harvester has been shown blocked. Last checked 2026-12-02.

- **Evidence.**

    - More than 340 local news outlets limit the Internet Archive's crawlers over concern that AI companies take their content from the Archive (Nieman Lab, 20 May 2026[^nieman-ia]).
    - BMJ's Cloudflare bot protection stopped some internal APIs and broke IP-based institutional access and proxy services (Mulvany, 2025[^mulvany]).
    - Duke's proof-of-work challenge caused about 12 user problems a week (LWN, 2025[^lwn-anubis]).
    - Allow-lists keep out anyone not on them. Delpher's and DBNL's robots.txt block every crawler except a list of search and social bots ([library positions](solutions/rules-and-norms/sector-positions/library-positions.md)), so a research harvester is asked to stay out.

## Shared problems

More than one party has these: repositories, reusers, and people whose personal data is in the content.

## Gatekeeping

A few companies end up deciding which bots get in and on what terms. Most are content delivery networks (CDNs): services such as Cloudflare that stand in front of a website and decide which requests get through. A repository that wants to let checked bots in, or be paid, has to go through one of them or a broker, and a new crawler that is not on their lists is kept out.

- **Who has it.** Repositories, which no longer set the rules in front of their own site, and newcomers on both sides.

- **Where it is documented.** In the Netherlands. Eleven Dutch university portals run on Elsevier's Pure, and DNS shows that the Cloudflare CDN in front of them is set up by Elsevier, so the universities don't set its rules (see [the Netherlands](landscape/netherlands.md)). The other cases come from Cloudflare itself and from Brookings, a US think tank. Last checked 2026-12-03.

- **Evidence.**

    - Cloudflare is at once the default blocker, the registrar of verified bots, a merchant of record for pay per crawl and, with Human Native, a marketplace ([integrated offerings](landscape/integrated-offerings.md#analysis)).
    - Every bundle with a payment lane that was found is run by a company between host and bot ([integrated offerings](landscape/integrated-offerings.md)); Brookings calls this "same gatekeepers, new tollbooths[^brookings]".
    - Allow-lists of known bots favour incumbents: a new search engine or research crawler is not on them ([bot registries](solutions/technical/bot-verification/bot-registries.md)).

## Personal data

Personal data in scraped content, which copyright tools do not address.

- **Who has it.** People whose data sits in research data, interviews and social media corpora; and repositories that publish such data under an open licence.

- **Where it is documented.** Not documented. The European Data Protection Board, the EU body of national data protection authorities, says scraped data "may contain personal data". That is a regulator stating a possibility, and no actual case was found. Last checked 2026-10-22.

- **Evidence.**

    - The European Data Protection Board says scraped data "may contain personal data", that legitimate interest is not a default basis for training, and that a model is not automatically anonymous (EDPB Opinion 28/2024, 17 December 2024[^edpb]). More in [personal data](context/personal-data.md).
    - No signal, licence or pass in [solutions/](solutions/) carries a data-protection condition, apart from [use-condition matching](solutions/technical/access-passes/use-condition-matching.md) in genomics and [compute to data](solutions/technical/after-the-download/compute-to-data.md) for sensitive data.

## Further reading

- [Bots are scraping open data: how should researchers respond? (Nature, 8 June 2026)](https://www.nature.com/articles/d41586-026-01689-0)
- [AI scraping bots are breaking open libraries, archives and museums (404 Media)](https://www.404media.co/ai-scraping-bots-are-breaking-open-libraries-archives-and-museums/)
- [AI scraper report (Michael Weinberg, 25 June 2025)](https://michaelweinberg.org/blog/2025/06/25/ai-scraper-report/)
- [FAQ: publishers blocking the Wayback Machine (Internet Archive)](https://help.archive.org/help/faq-publishers-blocking-the-wayback-machine/)

[^coar-survey]: [Open repositories are being profoundly impacted by AI bots and other crawlers: results of a COAR survey](https://coar-repositories.org/news-updates/open-repositories-are-being-profoundly-impacted-by-ai-bots-and-other-crawlers-results-of-a-coar-survey/). Study. Checked 2026-10-22.
[^glame]: [Are AI bots knocking cultural heritage offline? (GLAM-E Lab, June 2025)](https://www.glamelab.org/files/Are_AI_Bots_Knocking_Cultural_Heritage_Offline.pdf). Study. Checked 2026-10-22.
[^hellman]: [AI bots are destroying Open Access (Go To Hellman, 21 March 2025)](https://go-to-hellman.blogspot.com/2025/03/ai-bots-are-destroying-open-access.html?m=1). Secondary. Checked 2026-10-22.
[^zenodo-jan]: [Zenodo: improvements and support expectations (28 January 2026)](https://blog.zenodo.org/2026/01/28/2026-01-28-improvements-and-support-expectations/). Primary. Checked 2026-10-22.
[^zenodo-limits]: [Zenodo: search API updates (November 2025)](https://blog.zenodo.org/2025/11/25/2025-11-14-search-api-updates/). Primary. Checked 2026-10-22.
[^mulvany]: [AI bot traffic: a real problem right now (Ian Mulvany, BMJ, 25 March 2025)](https://world.hey.com/ian.mulvany/ai-bot-traffic-a-real-problem-right-now-a6a513a3). Primary. Checked 2026-10-22.
[^sourcehut]: [git.sr.ht outage due to LLM crawlers (SourceHut status)](https://status.sr.ht/issues/2025-03-17-git.sr.ht-llms/). Primary. Checked 2026-10-22.
[^lwn-anubis]: [Duke archives and Anubis (LWN)](https://lwn.net/Articles/1028558/). Secondary. Checked 2026-10-22.
[^wikimedia-crawlers]: [How crawlers impact the operations of the Wikimedia projects (Wikimedia Diff, 1 April 2025)](https://diff.wikimedia.org/2025/04/01/how-crawlers-impact-the-operations-of-the-wikimedia-projects/). Primary. Checked 2026-10-22.
[^rtd]: [AI crawlers need to be more respectful (Read the Docs, 25 July 2024)](https://about.readthedocs.com/blog/2024/07/ai-crawlers-abuse/). Primary. Checked 2026-10-22.
[^doaj-2026]: [Open access vs open excess: DOAJ and AI scraper bots (DOAJ blog, 26 January 2026)](https://blog.doaj.org/2026/01/26/open-access-vs-open-excess-doaj-and-ai-scraper-bots). Primary. Checked 2026-12-07.
[^cf-july]: [Content Independence Day: AI options (Cloudflare, 1 July 2026)](https://blog.cloudflare.com/content-independence-day-ai-options/). Primary. Checked 2026-10-22.
[^consent-crisis]: [Consent in Crisis, arXiv:2407.14933](https://arxiv.org/abs/2407.14933). Study. Checked 2026-10-22 (abstract).
[^cf-signals]: [Content Signals Policy (Cloudflare)](https://blog.cloudflare.com/content-signals-policy/). Primary. Checked 2026-10-22.
[^euipo]: [EUIPO, Development of Generative AI from a Copyright Perspective, Executive Briefing, 2025](https://mk.gov.cz/doc/cms_library/2025_genai_from_copyright_perspective_executive_brief_en-20582.pdf). Primary. Checked 2026-10-22.
[^arxiv-robots]: [Scrapers selectively respect robots.txt directives, arXiv:2505.21733](https://arxiv.org/abs/2505.21733). Study. Checked 2026-10-02.
[^cf-perplexity]: [Perplexity is using stealth, undeclared crawlers (Cloudflare, 4 August 2025)](https://blog.cloudflare.com/perplexity-is-using-stealth-undeclared-crawlers-to-evade-website-no-crawl-directives/). Primary. Checked 2026-10-22.
[^perplexity-reply]: [Agents or bots? (Perplexity, 4 August 2025)](https://hub-prod.perplexity.ai/hub/blog/agents-or-bots-making-sense-of-ai-on-the-open-web). Primary. Checked 2026-10-22.
[^duan]: [Do membership inference attacks work on large language models? (Duan et al., arXiv:2402.07841)](https://arxiv.org/abs/2402.07841). Study. Checked 2026-10-22.
[^lwn-2026]: [An update on the scraper situation (LWN, 10 July 2026)](https://lwn.net/Articles/1081915/). Secondary. Checked 2026-10-22.
[^wmf-2026]: [Wikimedia Enterprise: protecting Wikipedia in the AI era (Wikimedia Foundation, 16 July 2026)](https://wikimediafoundation.org/news/2026/07/16/wikimedia-enterprise-protecting-wikipedia-ai/). Primary. Checked 2026-10-22.
[^cf-radar]: [The crawl-to-click gap (Cloudflare, 29 August 2025)](https://blog.cloudflare.com/crawlers-click-ai-bots-training/). Primary. Checked 2026-10-22.
[^dpi]: [The Data Provenance Initiative (Longpre et al., arXiv:2310.16787)](https://arxiv.org/abs/2310.16787). Study. Checked 2026-10-22.
[^cc-sands]: [A principled approach as the sands shift (Creative Commons, 21 September 2026)](https://creativecommons.org/2026/09/21/a-principled-approach-as-the-sands-shift/). Primary. Checked 2026-10-22.
[^nieman-ia]: [More than 340 local news outlets are limiting the Internet Archive's access (Nieman Lab, 20 May 2026)](https://www.niemanlab.org/2026/05/more-than-340-local-news-outlets-are-limiting-the-internet-archives-access-to-their-journalism/). Secondary. Checked 2026-10-22.
[^brookings]: [Same gatekeepers, new tollbooths in the AI content licensing market (Brookings)](https://www.brookings.edu/articles/same-gatekeepers-new-tollbooths-in-the-ai-content-licensing-market/). Secondary. Checked 2026-10-22.
[^edpb]: [EDPB Opinion 28/2024](https://www.edpb.europa.eu/system/files/2024-12/edpb_opinion_202428_ai-models_en.pdf). Primary. Checked 2026-10-22.
