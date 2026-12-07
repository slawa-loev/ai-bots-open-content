# Bots at Dutch repositories of open research output: what is known, and how to find out

SURF · Technical line · 2026-12-07

Bots are putting load on Dutch repositories of open research output, and repository teams have to decide how to respond without knowing who is behind the traffic. This report gathers what is known, compares the scenarios that the working group "Trainen van AI met wetenschappelijke werken" is weighing with where the research suggests things could end up, tests the assumptions behind them, and proposes how repositories can find out from their own access logs. The scenarios, and the assumptions they rest on, come from the group's *Possible Solutions* document. We numbered the assumptions P1 to P8, and added P9 and P10 where the scenarios rely on something the document does not state. The [research folder](../research/README.md) cites each source next to the claim it supports.

## 1. What is known

Most evidence comes from outside the Netherlands. Some of it is accounts of what happened (surveys, incident reports), some is figures that an operator or vendor measured on its own traffic, and a little is studies by others. Almost all of it is about behaviour and load.

- **Surveys.** In a COAR survey[^coar-survey] of 66 repositories, over 90% reported aggressive bots, usually more than once a week. In a GLAM-E Lab survey[^glame], 39 of 43 heritage institutions saw traffic rise, and 27 of those blamed AI training bots. Neither gives shares of load by bot type.
- **Single reports.** SourceHut's git service was down for a week[^sourcehut] in March 2025. OAPEN was down "for a day or two", as reported by Eric Hellman[^hellman]. At BMJ, bot traffic has surpassed[^mulvany] real user traffic. Read the Docs cut its bandwidth by 75%[^rtd] by blocking AI crawlers. Duke's library archives blocked over 4 million requests a day[^lwn-anubis] with a proof-of-work challenge (as reported by LWN).
- **Operators' figures from their own traffic.** Wikimedia reports[^wikimedia-crawlers] that bots make about 35% of pageviews but at least 65% of its most expensive traffic. Zenodo reports[^zenodo-jan] automated clients that try to get around its rate limits.
- **Vendors' figures from their own networks.** Cloudflare reports[^cf-radar] that 80% of AI crawling on its network is for training. It also reported[^cf-perplexity] undeclared crawling by Perplexity, which Perplexity attributes[^perplexity-reply] largely to a third-party browser service.
- **Studies by others: who the bots are.** A study[^arxiv-robots] found that AI crawlers follow robots.txt inconsistently. LWN[^lwn-2026] found the crawlers of large AI companies identifiable and mostly compliant, and found no evidence that they use residential proxies. It also describes requests from millions of addresses, each used two or three times.
- **Welcome traffic caught by defences.** BMJ's bot protection broke[^mulvany] institutional access and some internal APIs. Duke's challenge caused about 12 user problems a week. Delpher's and DBNL's robots.txt ask every crawler outside an allow-list, research harvesters included, to stay out ([caught in the net](../research/problems.md#caught-in-the-net)).
- **Welcome use turning unwelcome.** Over 340 local news outlets now limit the Internet Archive[^nieman-ia], out of concern that AI companies take their content from it.
- **Members' experience.** In the group's document, UvA reports that the scrapers causing the most trouble use residential addresses, full browsers that solve JavaScript challenges and AI that imitates human behaviour, and that simple scrapers are not the ones that cause overload. WUR Library runs a gateway in front of its services, with a block page and a request ID for people blocked by mistake.
- **Dutch repositories.** [No public load figures](../research/solutions/technical/measuring-bot-traffic/README.md) for Dutch research repositories were found. What is known are the defences, from tests of a few requests each in October 2026 ([details](../research/landscape/netherlands.md)). DANS Data Stations and DataverseNL run a proof-of-work challenge. Delpher, DBNL, DataverseNL and SURFsharekit deny most bots in robots.txt. The Pure Portals of eleven universities send `tdm-reservation: 0`, which states that text and data mining rights are *not* reserved. Elsevier runs their edge: only Cloudflare-verified bots get through, and the TDM setting "is a vendor-only setting" that a library has to ask Elsevier to change[^pure-ai-bots]. Two portals we read in a browser also show a footer that reserves all rights, "including those for text and data mining, AI training", so they say "reserved" to people and "not reserved" to machines ([details](../research/landscape/netherlands.md#what-this-means-for-gating)). The KB gives its royalty-free texts to GPT-NL, a Dutch language model, by agreement ([stakeholders](../research/stakeholders.md#libraries-archives-and-museums)).

So the problem is real and widely reported. Which bots cause the load at a given repository, and how much of it serves a use the repository team welcomes, is not known, at Dutch repositories or elsewhere.

Defences are widely used, and for some there is evidence of an effect. Read the Docs measured its bandwidth before and after blocking, and Duke counted the requests its challenge stopped. No source shows a defence that stops bots posing as people with a browser, and the defences that stop the others catch welcome traffic too. None has been measured at a Dutch repository. The research folder rates every solution the same way: undocumented, an effect stated, an effect shown in before-and-after figures, or no effect found ([research folder](../research/README.md)).

## 2. How we read the evidence

### How a bot behaves, and what its output is used for

Two questions separate one bot from another. The first is how it behaves, and how much it reveals about itself. The group's document sorts bots into three groups, which we call polite, naive and disguised. A polite bot (group 1) says who it is and follows the rules, as LWN found the crawlers of large AI companies mostly do. A naive bot (group 2) breaks the rules and does nothing to hide it. A disguised bot (group 3) breaks the rules and hides what it is, posing as a person with a browser or as a polite bot, like the scrapers with residential addresses and full browsers that UvA reports (§1).

The second question is what the bot's output is used for (discovery, archiving, research, AI training, resale) and whether the repository team welcomes that use. A log shows behaviour directly. It shows use only indirectly: from the name a bot declares, and only for bots that declare one. That is why so little of the evidence in §1 is about use. A use can also be welcome on conditions, such as at a limited rate, through a bulk route or with attribution.

The two questions are independent of each other: polite, naive or disguised behaviour against a welcome or unwelcome use. A polite crawler can serve a use the repository team does not welcome, and a harvester for a welcome use can behave badly. Whether a use is welcome can also change: news outlets that once welcomed the Internet Archive now limit it (§1).

### Kinds of bots

Bots also differ in what they do, and that decides how each can be dealt with. A kind is a different question from the three behaviour groups: each kind can show more than one kind of behaviour, and serve more than one use. We distinguish four kinds ([details](../gateway/15-bot-groups-and-crawl-scale.md)).

| Kind | What it does | Behaviour it usually shows | Use it usually serves |
|---|---|---|---|
| **Crawlers** | Follow links across many sites, with many workers that remember almost nothing about each site (`GPTBot`, `ClaudeBot`, `CCBot`). | Mostly polite: they name themselves and read robots.txt, though not always consistently[^arxiv-robots]. | Search indexing and AI training. Whether a repository team welcomes either differs. |
| **Harvesters** | Collect records through an interface such as OAI-PMH, in long harvests by few operators (CORE, BASE, OpenAlex, research groups). | Polite, and willing to check in with a repository. | Aggregation, research and archiving. Mostly welcome. |
| **Scrapers** | Take content from pages by any means: rotating User-Agents, residential addresses, hosted browsers, or ignoring robots.txt. | Naive or disguised. | Whatever its operator wants, regardless of the terms. The use is rarely known. |
| **Agents** | Fetch a page because a person just asked (`ChatGPT-User`, `Claude-User`, `Perplexity-User`), a few requests per task. | They name themselves, but operators say robots.txt may not apply to such fetches ([policies](../research/solutions/rules-and-norms/codes-of-conduct/crawler-operator-policies.md)). | Answering one person's question. Whether that is welcome is not settled. |

The table shows usual cases only. The undeclared crawling that Cloudflare reported[^cf-perplexity] is a crawler that did not name itself, so a crawler can be disguised, and a harvester can break the rules too.

The kinds matter because they ask different things of a defence. A crawler fleet remembers almost nothing about a single site between requests, so a defence that needs a token for each repository does not suit it. A harvester will register with a repository once, before a long harvest. A scraper ignores robots.txt and does not check in, sign its requests or use a bulk route, so only checks the repository makes itself, such as rate limits or a challenge, can stop it. An agent works in short sessions with a person waiting for the answer. Which kind causes the load at a given repository is not known either.

### Three kinds of openness

Any response to bots also changes part of what open access means. Open access used to treat three things as one, because serving one more reader cost almost nothing: the rights to use the content, which the licence sets; its availability, from this repository, a mirror or a bulk channel; and the service, meaning whether this repository's server answers, how fast, and who pays for it. Bots strain the service, because they make servers answer far more requests. A measure that changes only service leaves the content open, while one that changes availability or rights changes what open access means. The tables in §3 show which of the three each outcome changes.

The evidence in §1 touches all three. The `tdm-reservation` header and the footer of the Pure Portals both state rights, and they contradict each other. When the KB supplies its texts to GPT-NL, it makes them available outside its own website, while the load at Read the Docs and Wikimedia is a matter of service.

### What nobody has measured yet

Two things decide how any response turns out, and nobody has measured either. The first is which bots cause the load at a repository. No load figures for Dutch repositories were found, and the surveys abroad do not give shares of load by type of bot (§1). The second is whether anything makes bots follow terms. We call that a **lever**: something outside the repository that gives a bot a reason to follow terms, or makes ignoring them cost it something. The research finds three: a CDN default, a law with a penalty, and a deal with money in it (P10).

## 3. What each decision leads to

The working group has to choose what repositories, and SURF for them, do about bots. How that choice turns out depends on the two things from §2 that nobody controls and nobody has measured yet: which bots cause the load, and whether a lever makes bots follow terms. We set the group's scenarios out as rows and the four combinations of those two unknowns as columns. Each cell gives where things end up, which we call an end state, using the names from [scenarios inferred from the research](scenarios-from-research.md), with one line on what decides it. The cells are our judgement; none of them has been measured.

### The decisions

The working group's document sets out three scenarios for the longer term, A, B and C, and a variant between B and C. We give each a name that says what it does, and add a row for doing nothing new, to compare them with.

- **No decision.** Repositories and their vendors go on as they do now. Several Dutch repositories already run defences, mostly chosen by the platform or vendor, and these defences look at how a bot behaves and ignore what the content is used for (P8).
- **Stay open.** The group's scenario A, open access. Repositories stay fully open to automated use by public and commercial parties, and add capacity (CDNs, bulk data sets) to carry the load. The group's document calls this the present situation, with a short-term fix for server load; P8 tests that.
- **Access on conditions.** The group's scenario B, regulated and semi-open access. Access for AI training is encouraged on stated conditions. It rests on rules for the compliant majority and on deterrence, with no technical wall. Repositories tie access rules to legal terms (TDM opt-outs, licences) through machine-readable licence headers, API keys, User-Agent verification and rate limits, and they monitor traffic together. It does not keep bad bots out.
- **Machine channel.** The group's variant between B and C. Open reading for people without a login, plus a separate bulk and API channel with higher limits for bots that sign their requests and accept machine-readable terms (TDM reservation, RSL).
- **Federation login.** The group's scenario C, controlled access through identification. Access only after authentication through the academic federation (eduGAIN, SURFconext), with rules based on user attributes, and AI training inside a protected national or European environment. It protects rights strongly, but it shuts out people outside the federation, which runs against open science.

The [directions](directions.md) are what SURF could do to carry out one of these rows, and the solutions in the overview serve the directions.

### The states of the world

|  | **A lever makes bots follow terms** | **No lever** |
|---|---|---|
| **Polite bots cause most of the load** | polite, lever | polite, no lever |
| **Disguised scrapers cause most of the load** | disguised, lever | disguised, no lever |

Naive scrapers give themselves away in a log (P2), and a limit per address catches them, so we leave them out of the columns.

Two of the four columns end up close to another column. With polite bots and no lever, robots.txt and rate limits still work, because polite bots follow them, but terms per use change nothing. With disguised scrapers, the lever hardly matters, because those scrapers do none of the things a lever rewards: they do not check in, follow terms or use a bulk route. So "disguised, lever" and "disguised, no lever" lead to the same end states, apart from who sets the terms for the few polite bots.

### Where each decision leads

| Decision | Polite, lever | Polite, no lever | Disguised, lever | Disguised, no lever |
|---|---|---|---|---|
| **No decision** | **Vendor rules**, or **law-driven** once the law is enforced. The party with the lever sets the terms; for the Pure Portals that is Elsevier already. | **Fortress.** Each repository denies bots in robots.txt. Polite bots obey, and research harvesters are shut out with them. | **Fortress**, under **vendor rules** where a vendor runs the edge. The lever sets terms for polite bots, but the load comes from bots it does not affect. | **Fortress.** Each repository adds challenges and allow-lists on its own, and welcome traffic is caught too (P3). |
| **Stay open** | **Absorb the cost.** It sets no terms, so the lever goes unused. Bulk sets may take polite crawlers off the website (P6). | **Absorb the cost.** The bill depends on whether bulk sets draw polite crawlers off (P6). | **Absorb the cost**, as long as someone pays. Disguised scrapers do not use bulk sets, so caching and capacity carry the load. | **Absorb the cost**, sliding to **fortress** if the bill grows too high. |
| **Access on conditions** | **Front door.** It works as designed: bots follow terms per use and take the bulk route. For open publications the terms control access only (P9). | **Shared defence**, with terms that bots can ignore. robots.txt and rate limits keep polite bots in check; terms per use change nothing. | **Shared defence**, or **fortress** if monitoring stays local. Its terms and keys do not affect the bots causing the load; what helps is its shared monitoring. | **Shared defence**, or **fortress** if monitoring stays local. Same as with a lever. |
| **Machine channel** | **Front door.** Bots sign and use the channel; people read without a login. | **Shared defence** with a way in for research. Harvesters, which check in anyway, use the channel; crawlers stay on the website under robots.txt and rate limits. | **Shared defence.** The website still needs challenges against scrapers posing as people, but harvesters have their own way in, so fewer are caught (P3). | **Shared defence.** Same as with a lever. |
| **Federation login** | **Selective supply.** The login stops the load, though polite bots would have followed terms without it. | **Selective supply.** The login stops the load; everyone outside the federation loses availability. | **Selective supply.** The login keeps out bots without an account. | **Selective supply.** Same as with a lever. |

Read across a row, the table shows how much a decision depends on what is not yet known:

- Machine channel ends in front door or shared defence in every column, and it changes service only, as long as the licence stays open. It does not depend on what Peil finds.
- Access on conditions ends in front door only where polite bots cause the load and a lever exists. Elsewhere bots can ignore its terms, and what works is the shared monitoring it also asks for. Whether it pays off therefore depends on the load column, which is the reason to run the Peil pilot (§5) before choosing it. Where polite bots do cause the load, whether to serve or refuse them depends on the use, and that is for the vision and legal lines to decide (§6).
- Federation login ends in the same place in every column. It protects content by closing it, and costs availability for everyone outside the federation in every column.
- Stay open depends on a price nobody has published (see the table of variables below, and §5).
- With no decision, repositories end in fortress, or under a vendor's rules where a vendor has a lever.

Shared defence is the end state that turns up in every column. It rests on the fewest assumptions not yet shown to be right.

### What each end state changes, and for whom

| End state | Openness changed | Who sets the rules | Cost and who pays | Who gets caught (P3) |
|---|---|---|---|---|
| **Fortress** | Service; availability for bots with no other route | Each repository, in practice the platform's defaults; Google becomes the de facto gatekeeper through allow-lists | Each repository pays for its own defences | Research harvesters, archives, and people who fail a challenge (about 12 a week at Duke) |
| **Vendor rules** | Service and rights: the vendor sets the TDM header and the footer | The vendor: Elsevier for the Pure Portals, Cloudflare at its edge | Part of the vendor contract. Commercial publishers take the money; no open-access host was found receiving any | Any bot the vendor has not verified |
| **Law-driven** | Rights: opt-outs the law recognises | The law (the Commission's list, the CJEU) | Each repository publishes a recognised opt-out | Few at the website itself. The AI Act's duties cover only providers of general-purpose AI models, so other scrapers are not covered |
| **Front door** | Service and rights: a separate way in for bots, terms per use | SURF, or UKB or COAR | The sector runs the front door | Bots that do not check in, which meet the website's own defences |
| **Shared defence** | Service | The sector pools bot lists, an edge tool and measurement; SURF would run them | Shared by the repositories | Fewer: known harvesters are allow-listed, unknown research crawlers can still be caught |
| **Selective supply** | Availability, for everyone outside the agreements or the federation | Whoever signs the agreements or runs the login: SURF (SURFconext) under Federation login, the KB for GPT-NL | The protected environment and the agreements | Readers without a federation login, and every bot outside an agreement |
| **Absorb the cost** | None | Each repository, as now | The repository or its funder pays for capacity; the amount is unknown | Nobody |

So the gatekeeper changes with the end state: Elsevier for the Pure Portals today, and SURF in the front door end state and under Machine channel or Federation login.

### What decides the column, and how to find out

| Variable | Values | How we find out | Assumptions it covers |
|---|---|---|---|
| Who causes the load | Polite bots, or disguised scrapers; naive scrapers counted separately | Peil on each repository's logs (§5); behaviour tests later | P1, P2 |
| Whether a lever makes bots follow terms | Yes (a CDN default, a law with a penalty, money) or no | Signs to watch: the Commission's list of opt-out protocols, AI Act copyright enforcement, the C-250/25 judgment, a crawler calling an RSL licence server, AI money paid to open-access hosts | P4, P7, P10 |
| Whether a bulk route draws bots off the website | Yes or no | Peil before and after a repository offers a bulk channel | P6 |
| What staying open costs | An amount per repository | Ask the pilot repositories for their hosting bills | The price of Stay open |
| How much welcome traffic a defence stops | A share of requests | Peil's OAI-PMH count next to the defence's own logs | P3 |

Two of these variables move with the decision itself. A bulk route, offered under Stay open, Access on conditions or Machine channel, may draw polite bots off the website (P6) and so change the load the website sees. And sector coordination, such as a shared statement on AI crawlers or SRAM accepting machine clients, could create a lever where there is none. The other signs depend on parties outside the sector, such as the Commission, the courts and AI companies: each one in the table above, if it happens, moves the working group from one column to another.

### The answer differs by type of content

What kind of content a repository keeps, and who has its rights, is known already, so it decides which version of the table applies.

- **Publications.** The Pure Portals of eleven universities are behind Elsevier's edge, so for them "no decision" has already led to vendor rules. Most open publications are CC BY, and Taverne rights lie with the publishers, so terms per use, as in Access on conditions, change little for them (P9).
- **Heritage at the KB.** In copyright, so terms per use would have effect. The KB already supplies GPT-NL by agreement, which is selective supply, and Delpher's and DBNL's allow-lists already shut out every other bot, as in fortress.
- **Research data** at DANS, DataverseNL and 4TU.ResearchData. SURF runs the infrastructure of the first two, so for research data SURF can still choose which decision to take.

## 4. What the decisions rely on

The assumptions below are what the scenarios rely on, P1 to P8 from the group's document and P9 and P10 added by us.

| Assumption (numbered by us) | Question | Evidence | State |
|---|---|---|---|
| **P1** Disguised scrapers (group 3) cause the overload | Behaviour | UvA's experience; Wikimedia and Hellman describe disguised scrapers; LWN finds the large AI crawlers identifiable and found no evidence that they use residential proxies. No source gives a share. Disguised bots look like browsers in a log, so counting them would need tests of how a client behaves. | Plausible, not measured |
| **P2** Naive scrapers (group 2) are rare | Behaviour | The group's experience is that they are becoming rare; we found no measurement. These bots give themselves away, so a log can count them: many requests from one address (the group's example), or an empty or default-tool User-Agent. | Untested |
| **P3** Blocking hits people too | Both | The group's concern is people blocked by mistake; WUR Library answers it with a block page and a request ID. BMJ, Duke, and Delpher's and DBNL's allow-lists show defences stopping research harvesters as well as people. No source was found that measures how much welcome traffic a defence stops. | Supported; size unknown |
| **P4** Access on conditions serves "the compliant majority" | Use, for polite bots | Compliance with robots.txt is inconsistent[^arxiv-robots]; operators exempt user-driven fetches from robots.txt ([policies](../research/solutions/rules-and-norms/codes-of-conduct/crawler-operator-policies.md)). Operators commit to robots.txt; one, Anthropic, also says it recognises a "no AI training" line in robots.txt, which nobody has tested ([claims](../research/claims.md), U13 and U62). We found no measurement of a bot obeying TDMRep, Content Signals or aipref, nor a crawler that calls an RSL licence server ([gap analysis](../research/gap-analysis.md)). A User-Agent is only a claim, so verifying it means checking it against the addresses operators publish (§5). If P1 is right, the compliant bots are not where most load comes from. | Untested, and in tension with P1 |
| **P5** Some AI agents prefer JSON endpoints | Behaviour | The group's document says some do; we found no source. One vendor's test on its own site saw HTML fetched far more often than Markdown copies (Otterly; not yet in the research folder). | No support found |
| **P6** A bulk channel draws bots away from the website | Behaviour | The group's document gives arXiv, OpenAlex and Wikimedia as examples that it works. We found no measured switch from crawling to a dump. Project Gutenberg still gets "a million requests" beside its bulk feeds[^hellman], and Wikimedia pairs its dumps with discouraging scraping and a paid tier ([data dumps](../research/solutions/technical/bulk-downloads/data-dumps.md)). | No measurement found |
| **P7** Bots check in when offered an incentive such as higher limits | Behaviour | We found no case of a bot checking in with a repository, and know of no major AI crawler that uses tokens. The proof of concept shows the steps work for bots we wrote ourselves, which says nothing about real ones (§7). | No support found |
| **P8** Stay open describes the current situation | Both | Several Dutch repositories already run challenges, deny-by-default robots.txt, or an edge that admits only verified bots, as the Pure Portals do[^pure-ai-bots]. | Not the case for several repositories |
| **P9** A repository can set conditions on use | Use | An open licence already permits text and data mining, and Authors Alliance says CC licences "are not designed to limit or restrict AI training" ([stakeholders](../research/stakeholders.md#authors-and-data-subjects)). For Taverne copies, UKB's copyright working group says the rights lie with the publishers. Some Pure Portals show a footer reserving TDM and AI training rights, which UKB says Elsevier added and has no right to set ([the Netherlands](../research/landscape/netherlands.md#what-this-means-for-gating)). For heritage in copyright, such as the KB's, the institution can set conditions. | Not for most open publications |
| **P10** A lever makes bots follow terms | Use, for polite bots | The research finds three levers. A CDN default works at scale: Cloudflare writes Content Signals into more than 3.8 million domains ([gap analysis](../research/gap-analysis.md#do-they-just-exist-or-are-they-used)), but the lever is Cloudflare's, and for the Pure Portals Elsevier's. The law is not working yet: the Commission has not published its list of opt-out protocols,[^ec-optout-faq] the AI Office's first requests were reported to ask about documentation and Code of Practice adherence, not copyright,[^iapp-rfi] and C-250/25 has an Advocate General's Opinion only.[^curia-c250-25] Money moves through a collective: Yahoo pays the Internet Licensing Collective,[^digiday-ilc] but no open-access host was found among those paid. | One lever works, and it is a vendor's |

P1, P3 and P4 carry the most weight. If disguised scrapers cause most of the load, the statements of allowed use, keys and verification in Access on conditions work on the bots that cause little of it. If polite bots cause much of it, Access on conditions could work well, though its bulk route depends on P6 and P7, which have no support so far. Both cannot be true at the same repository. P3 is about what any defence costs: how much of the traffic the repository team wants does it stop as well? Measuring at each repository would show which of these is the case there.

P9 limits Access on conditions for open publications in every column, because terms per use cannot take back what an open licence allows. P10 is the lever column of the table in §3, stated as an assumption so its evidence and state are in the same table as the others.

## 5. How to test them

Most of these questions can be answered from access logs. That is what [Peil](../peil/README.md) is for: a lightweight tool that a repository team runs on its own logs. Its report shows how requests, bytes and time are divided over the bot classes, which bots sign their requests, how often each bot asks for paths that robots.txt denies, and whether a bot's claimed name matches the addresses its operator publishes. It keeps network prefixes only, never full IP addresses.

Peil directly sees how a bot behaves, but not how the content is used. That it can only infer from the name a bot declares, and only for bots that declare one. Peil sorts traffic into four classes: AI bots, search engines, other bots and browsers. A bot that presents a browser's User-Agent counts as a browser. Metadata harvesters don't get a class of their own, because their User-Agents are not published, but Peil does count their OAI-PMH requests separately. Put next to the logs of a defence mechanism, that count would show how much harvesting the mechanism stops (P3). We have also designed behaviour tests, such as whether a bot follows a redirect or backs off after a 429, but we have not built them yet ([design](../peil/design.md)).

We propose a pilot in steps ([pilot choice](../peil/design.md#choosing-pilot-partners)):

1. **First step:** DANS Data Stations, DataverseNL and 4TU.ResearchData. SURF runs the infrastructure of the first two and TU Delft Library runs 4TU, so obtaining the logs should be possible. Their data is comparable, but their defences differ: none vs. a challenge at two different settings. SURFsharekit, the repository SURF runs for universities of applied sciences, can be easily added. Its robots.txt denies all bots, so every bot request in its log is a violation.
2. **Second step:** Utrecht's DSpace 7, one OJS platform and Delpher, to cover publications, journals and digitised collections. We add WUR and UvA here as candidates. Their experience shaped the group's document, and WUR runs a gateway whose logs would show what it stops.
3. **Alongside:** the Pure Portals through UKB, with the report filled in by the vendor.

We would also ask each pilot repository for its hosting bills, so that the cost of Stay open can be estimated. No research repository was found that publishes what crawler traffic costs it. DOAJ says its fixes "increased our server spend significantly", without an amount,[^doaj-2026] and Read the Docs estimates abusive crawler traffic at "around $50/day, or $1,500/month"[^rtd] ([cost](../research/problems.md#cost)).

Start with logs only, and if bots turn out to be a small share of the load, stop there. If every repository reports in the same format, the results can be combined. COAR runs a resource site on bots[^coar-dwb], but we found no log data from several sites there, so the combined Dutch results could be offered to it.

## 6. Considerations for the vision and legal lines

These come out of the technical work. We don't decide them here; that is for the vision and legal lines.

- **Vision and legal: which uses do repository teams welcome?** The group's document lists open academic language models as a benefit of Stay open, and commercial AI products among its risks. A shared answer, per kind of content, would tell the technical line which cell each bot belongs in, and so which defence costs are worth paying. UKB's copyright working group has given a first answer for one use: on GPT-NL (16 December 2025) it advised no permission except for public-domain content, rights reserved in the terms of use, and for theses one option is taking them offline. That changes rights and availability, and says nothing about crawlers; whether the plenary adopted it is not stated.[^ukb-gptnl]
- **Legal: who has the rights to set conditions.** Terms per use, as in Access on conditions, have effect only where the repository or its institution has the rights (P9). For Taverne copies UKB's working group says the rights lie with the publishers, and it says the Pure footer reserving TDM and AI training rights was apparently added by Elsevier, which has no right to set it.[^ukb-gptnl]
- **Vision and governance: who becomes the gatekeeper.** Today Elsevier decides which bots get through to the Pure Portals. In the front door end state, and under Machine channel or Federation login, SURF would decide, and the governance and neutrality questions apply to SURF as well, such as whether it would need data-intermediary status ([open legal questions](../research/context/open-legal-questions.md), question 7).
- **Vision: where a login fits with open access.** The Budapest Open Access Initiative includes use by machines and allows no technical barriers beyond internet access;[^boai] Plan S's strongly recommended repository criteria want access barrier-free for the majority of users.[^plan-s-advice] So a login for heavy or bulk use, as in Machine channel, fits, and a login for every reader, as in Federation login, does not.
- **Vision and impact: a welcome use can lead to an unwelcome one.** The news outlets limiting the Internet Archive did so because of what others take from it. Harvesters and aggregators of research output raise the same question: blocking an AI crawler at the repository does not stop the content getting to it another way.
- **Legal: what counts as a valid reservation.** Courts have not settled what a machine-readable opt-out looks like ([case law](../research/context/case-law.md)). Which opt-out a repository team sends, and whether bots read it, depends on that answer.
- **Legal: logs are personal data.** Measuring bots means processing IP addresses, which can be personal data. A pilot would need a legal basis and data minimisation; Peil's report keeps network prefixes only. The research folder covers personal data in training sets ([personal data](../research/context/personal-data.md)), not in logs, so this point is our own judgement, without a source behind it.
- **Legal: obligations cover only some bots.** The AI Act's copyright duties fall on providers of general-purpose AI models ([AI Act](../research/context/ai-act.md)). Scrapers that sell data on, or hide who they are, fall outside these duties.
- **Vision and impact: "open for reading" versus "open for training".** One AI operator now says it recognises a "no AI training" line in robots.txt; whether it follows it has not been tested ([claims](../research/claims.md), U13 and U62). Whether universities want to publish such a line is a question about how they publish.

## 7. A note on the proof of concept

A gateway was built as a design sketch, with bots written for the test. It shows nothing about how real bots behave. Its use here is that it made the assumptions explicit: that declared bots cause much of the load, that a bulk route moves them (P6), and that bots will request tokens (P7) ([gateway](../gateway/README.md)).

[^coar-survey]: [Open repositories are being profoundly impacted by AI bots and other crawlers: results of a COAR survey](https://coar-repositories.org/news-updates/open-repositories-are-being-profoundly-impacted-by-ai-bots-and-other-crawlers-results-of-a-coar-survey/). Study. Checked 2026-10-22.
[^glame]: [Are AI bots knocking cultural heritage offline? (GLAM-E Lab, June 2025)](https://www.glamelab.org/files/Are_AI_Bots_Knocking_Cultural_Heritage_Offline.pdf). Study. Checked 2026-10-22.
[^sourcehut]: [git.sr.ht outage due to LLM crawlers (SourceHut status)](https://status.sr.ht/issues/2025-03-17-git.sr.ht-llms/). Primary. Checked 2026-10-22.
[^hellman]: [AI bots are destroying Open Access (Go To Hellman, 21 March 2025)](https://go-to-hellman.blogspot.com/2025/03/ai-bots-are-destroying-open-access.html?m=1). Secondary. Checked 2026-10-22.
[^mulvany]: [AI bot traffic: a real problem right now (Ian Mulvany, BMJ, 25 March 2025)](https://world.hey.com/ian.mulvany/ai-bot-traffic-a-real-problem-right-now-a6a513a3). Primary. Checked 2026-10-22.
[^rtd]: [AI crawlers need to be more respectful (Read the Docs, July 2024)](https://about.readthedocs.com/blog/2024/07/ai-crawlers-abuse/). Primary. Checked 2026-10-22.
[^lwn-anubis]: [Anubis sends AI scraperbots to a well-deserved fate (LWN, 10 July 2025)](https://lwn.net/Articles/1028558/). Secondary. Checked 2026-10-22.
[^wikimedia-crawlers]: [How crawlers impact the operations of the Wikimedia projects (Wikimedia Diff, 1 April 2025)](https://diff.wikimedia.org/2025/04/01/how-crawlers-impact-the-operations-of-the-wikimedia-projects/). Primary. Checked 2026-10-22.
[^zenodo-jan]: [Zenodo: improvements and support expectations (28 January 2026)](https://blog.zenodo.org/2026/01/28/2026-01-28-improvements-and-support-expectations/). Primary. Checked 2026-10-22.
[^cf-radar]: [The crawl-to-click gap: Cloudflare data on AI bots, training, and referrals (Cloudflare)](https://blog.cloudflare.com/crawlers-click-ai-bots-training/). Primary. Checked 2026-10-22.
[^cf-perplexity]: [Perplexity is using stealth, undeclared crawlers (Cloudflare, 4 August 2025)](https://blog.cloudflare.com/perplexity-is-using-stealth-undeclared-crawlers-to-evade-website-no-crawl-directives/). Primary. Checked 2026-10-22.
[^perplexity-reply]: [Agents or bots? (Perplexity, 4 August 2025)](https://hub-prod.perplexity.ai/hub/blog/agents-or-bots-making-sense-of-ai-on-the-open-web). Primary. Checked 2026-10-22.
[^arxiv-robots]: [Scrapers selectively respect robots.txt directives (arXiv:2505.21733)](https://arxiv.org/abs/2505.21733). Study. Checked 2026-10-02.
[^lwn-2026]: [An update on the scraper situation (LWN, 10 July 2026)](https://lwn.net/Articles/1081915/). Secondary. Checked 2026-10-22.
[^nieman-ia]: [More than 340 local news outlets are limiting the Internet Archive's access (Nieman Lab, 20 May 2026)](https://www.niemanlab.org/2026/05/more-than-340-local-news-outlets-are-limiting-the-internet-archives-access-to-their-journalism/). Secondary. Checked 2026-10-22.
[^pure-ai-bots]: [AI bots and the Pure Portal (Elsevier Pure help, 19 October 2026)](https://pure.helpjuice.com/what-is-shown-on-the-portal/ai-bots-and-the-pure-portal). Primary. Checked 2026-12-07.
[^coar-dwb]: [COAR, Dealing with Bots](https://dealing-with-bots.coar-repositories.org/). Primary. Checked 2026-10-22.
[^ec-optout-faq]: [Stakeholder consultation on AI and copyright compliance, FAQ (European Commission)](https://digital-strategy.ec.europa.eu/en/faqs/stakeholder-consultation-ai-and-copyright-compliance). Primary. Checked 2026-12-07; page last updated 1 December 2025.
[^iapp-rfi]: [Takeaways for GPAI providers from the AI Office's first requests for information (IAPP, 2 December 2026)](https://iapp.org/news/a/takeaways-for-gpai-providers-from-the-ai-office-s-first-requests-for-information). Secondary. Checked 2026-12-07 by a research agent; not opened here.
[^curia-c250-25]: [Curia, Opinion of Advocate General Szpunar in C-250/25, 3 Nov 2026](https://curia.europa.eu/site/jcms/p1_1000088866/en/). Primary. Checked 2026-12-07; no judgment listed.
[^digiday-ilc]: [Yahoo becomes first licensee of Spotify-like collective AI content licensing model (Digiday, 12 November 2026)](https://digiday.com/media/yahoo-becomes-first-licensee-of-spotify-like-collective-ai-content-licensing-model/). Secondary. Checked 2026-12-07.
[^doaj-2026]: [Open access vs open excess: DOAJ and AI scraper bots (DOAJ blog, 26 January 2026)](https://blog.doaj.org/2026/01/26/open-access-vs-open-excess-doaj-and-ai-scraper-bots). Primary. Checked 2026-12-07.
[^ukb-gptnl]: [UKB scenarios inzake GPT-NL, deel 2 (UKB Werkgroep Auteursrecht, 16 December 2025)](https://ukb.nl/wp-content/uploads/2026/02/UKB-scenarios-inzake-GPT-NL-deel-2-publieksversie.pdf). Primary. Checked 2026-12-07 (pp. 5–6 and 11); read via a text extract.
[^boai]: [Read the Budapest Open Access Initiative](https://www.budapestopenaccessinitiative.org/read/). Primary. Checked 2026-12-07.
[^plan-s-advice]: [Plan S practical advice (cOAlition S)](https://www.coalition-s.org/plan-s-practical-advice/). Primary. Checked 2026-12-07; row "Open API" under "Strongly recommended additional criteria".
