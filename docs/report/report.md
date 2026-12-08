# Bots at Dutch repositories of open research output: what is known, and how to measure the rest

SURF · Technical work stream · 2026-12-07

Bots are putting load on Dutch repositories of open research output. Repository teams have to decide how to respond without knowing who is behind the traffic. This report sets out to do four things. It gathers what is known about that load. It compares the scenarios that the working group "Trainen van AI met wetenschappelijke werken" is weighing with the outcomes the research points to, that is, where each scenario could lead. It then examines the assumptions those scenarios rely on. Finally, it proposes how repositories can use their access logs to test those assumptions. The scenarios and the assumptions they rest on come from the group's *Possible Solutions* document. This report numbers the assumptions P1 to P8 and adds P9 and P10 where the scenarios rely on something the document does not state. The [research folder](../research/README.md) cites each source next to the claim it supports.

## 1. What is known

Most evidence comes from outside the Netherlands. Some of it is accounts of what happened (surveys, incident reports), some is figures that an operator or vendor measured on its own traffic, and a little is studies by others. Almost all of it is about behaviour and load.

- **Surveys.** In a COAR survey[^coar-survey] of 66 repositories, over 90% reported aggressive bots, usually more than once a week. In a GLAM-E Lab survey[^glame], 39 of 43 heritage institutions saw traffic rise, and 27 of those blamed AI training bots. Neither gives shares of load by bot type.
- **Single reports.** SourceHut's git service was down for a week[^sourcehut] in March 2025. Eric Hellman reported[^hellman] that OAPEN was down "for a day or two". At BMJ, bot traffic has surpassed[^mulvany] real user traffic. Read the Docs cut its bandwidth by 75%[^rtd] by blocking AI crawlers. LWN reported[^lwn-anubis] that Duke's library archives blocked over 4 million requests a day with a proof-of-work challenge.
- **Operators' figures from their own traffic.** Wikimedia reports[^wikimedia-crawlers] that bots make about 35% of pageviews but at least 65% of its most expensive traffic. Zenodo reports[^zenodo-jan] automated clients that try to bypass its rate limits.
- **Vendors' figures from their own networks.** Cloudflare reports[^cf-radar] that 80% of AI crawling on its network is for training. It also reported[^cf-perplexity] undeclared crawling by Perplexity. Perplexity attributes[^perplexity-reply] that crawling largely to a third-party browser service.
- **Studies by others: who the bots are.** A study[^arxiv-robots] found that AI crawlers follow robots.txt inconsistently. LWN[^lwn-2026] found the crawlers of large AI companies identifiable and mostly compliant and found no evidence that they use residential proxies. It also describes requests from millions of addresses that were each used two or three times.
- **Welcome traffic caught by defences.** BMJ's bot protection broke[^mulvany] institutional access and some internal APIs. Duke's challenge caused about 12 user problems a week. The robots.txt of Delpher (the site of the KB, the national library, for digitised newspapers, books and magazines) and DBNL (the Digital Library for Dutch Literature) disallows every crawler outside an allow-list. Research harvesters are among the crawlers excluded ([caught in the net](../research/problems.md#caught-in-the-net)).
- **Welcome use turning unwelcome.** Over 340 local news outlets now limit the Internet Archive[^nieman-ia] because they are concerned that AI companies take their content from it.
- **Members' experience.** In the group's document, UvA reports that the scrapers causing the most trouble use residential addresses, full browsers that solve JavaScript challenges and AI that imitates human behaviour. UvA also reports that simple scrapers do not cause the overload. WUR Library runs a gateway in front of its services. People it blocks by mistake see a block page with a request ID.
- **Dutch repositories.** [No public load figures](../research/solutions/technical/measuring-bot-traffic/README.md) for Dutch research repositories were found (searched 2026-10-22; [gap 2](../research/gap-analysis.md#the-gaps)). Tests of a few requests per repository in October 2026 show which defences are in place. DANS Data Stations (the data repositories of DANS, the research data institute of KNAW and NWO) and DataverseNL (a data repository that many universities share) run a proof-of-work challenge. Delpher, DBNL, DataverseNL and SURFsharekit (the repository SURF runs for universities of applied sciences) deny most bots in robots.txt. The Pure Portals of eleven universities, the research portals Elsevier runs for them, send the header `tdm-reservation: 0`. The header states that text and data mining (TDM) rights are *not* reserved. Two portals examined in a browser also show a footer that reserves all rights "including those for text and data mining, AI training". Those two portals therefore tell people that the rights are reserved and tell machines that they are not. Elsevier runs the servers in front of all the portals. The details are in [the Netherlands](../research/landscape/netherlands.md). The KB gives its royalty-free texts to the Dutch language model GPT-NL by agreement ([stakeholders](../research/stakeholders.md#libraries-archives-and-museums)).

Bot load is widely reported. No source, Dutch or foreign, shows which bots cause the load at a given repository or how much of that load serves a use the repository team welcomes (not found by 2026-12-07; [outcomes](outcomes.md)).

Defences are widely used. For some of them there is evidence of an effect: Read the Docs measured its bandwidth before and after blocking, and Duke counted the requests its challenge stopped. No source shows a defence that stops bots posing as people with a browser (not found by 2026-10-22; [problems](../research/problems.md)). The defences that stop the other bots also catch welcome traffic. None has been measured at a Dutch repository (not found by 2026-10-22). The research folder rates the evidence for every solution on the same scale: undocumented, an effect stated, an effect shown in before-and-after figures, or no effect found ([research folder](../research/README.md)).

## 2. How to read the evidence

### How a bot behaves, and what its output is used for

Two questions separate one bot from another. The first is how it behaves and how much it reveals about itself. The group's document sorts bots into three groups. This report calls them polite, naive and disguised. A polite bot (group 1) says who it is and follows the rules. LWN found that the crawlers of large AI companies mostly behave this way. A naive bot (group 2) breaks the rules and makes no attempt to hide it. A disguised bot (group 3) breaks the rules and hides what it is by posing as a person with a browser or as a polite bot. The scrapers with residential addresses and full browsers that UvA reports are disguised bots (§1).

The second question is what the bot's output is used for (discovery, archiving, research, AI training, resale) and whether the repository team welcomes that use. A log shows behaviour directly. It shows use only through the name a bot declares, so it does not show the use of bots that do not declare one. This limit explains why so little of the evidence in §1 is about use. A use can also be welcome if certain conditions are met, such as a limited rate, a bulk route or attribution.

The two questions are independent: any of the three behaviours can go with a welcome or an unwelcome use. A polite crawler can serve a use the repository team does not welcome, and a harvester for a welcome use can behave badly. Whether a use is welcome can also change: news outlets that once welcomed the Internet Archive now limit it ([caught in the net](../research/problems.md#caught-in-the-net)).

### Kinds of bots

Bots also differ in how they work. That difference matters, because the way a bot works determines how a repository can respond to it. This report distinguishes four kinds of bot. Kind is a separate question from behaviour: a kind of bot can show more than one behaviour and serve more than one use.

| Kind | What it does | Behaviour it usually shows | Use it usually serves |
|---|---|---|---|
| **Crawlers** | Follow links across many sites, with many workers that keep little or no state per site (`GPTBot`, `ClaudeBot`, `CCBot`). | Mostly polite: they name themselves and read robots.txt, though not always consistently[^arxiv-robots]. | Search indexing and AI training. Whether a repository team welcomes either differs. |
| **Harvesters** | Collect records through an interface such as OAI-PMH (a protocol through which aggregators copy a repository's metadata records), in long harvests by few operators (CORE, BASE, OpenAlex, research groups). | Polite, and willing to register with a repository. | Aggregation, research and archiving. Mostly welcome. |
| **Scrapers** | Take content from pages by any means: rotating User-Agents, residential addresses, hosted browsers, or ignoring robots.txt. | Naive or disguised. | Whatever its operator wants, regardless of the terms. The use is rarely known. |
| **Agents** | Fetch a page because a person just asked (`ChatGPT-User`, `Claude-User`, `Perplexity-User`), a few requests per task. | They name themselves, but operators say robots.txt may not apply to such fetches ([policies](../research/solutions/rules-and-norms/codes-of-conduct/crawler-operator-policies.md)). | Answering one person's question. Whether that is welcome is not settled. |

The table shows usual cases only. A crawler can be disguised: the undeclared crawling that Cloudflare reported[^cf-perplexity] came from a crawler that did not say who it was. A harvester can break the rules too.

The kinds matter because each requires a different defence. A crawler fleet keeps little or no state per site between requests, so a defence that needs a token for each repository does not suit it ([gateway doc 15](../gateway/15-bot-groups-and-crawl-scale.md#state)). A harvester can register with a repository once, before a long harvest. A scraper ignores robots.txt and does not register, sign its requests or use a bulk route, so only checks the repository makes itself can stop it: rate limits or a challenge. An agent works in short sessions with a person waiting for the answer. Which kind causes the load at a given repository is not known either.

### Three kinds of content openness

A response to bots can also change part of what open access means. Open access used to treat three things as one, because serving one more reader came at a low cost. The **rights** to use the content are set by the licence. Its **availability** is where it can be obtained: from this repository, a mirror or another bulk route. The **service** is whether this repository's server answers, how fast it answers and who pays for it. The three are independent: CC BY content can be offline, and in-copyright content can be served to anyone. Bots strain the service, because they make servers answer far more requests. A measure that changes only the service leaves the content open. Wikimedia changes only the service: its content and dumps are free, and a paid tier serves heavy machine use ([Wikimedia Enterprise](../research/solutions/agreements/give-back-schemes/wikimedia-enterprise.md)). A measure that changes availability or rights changes what open access means. The table "What each outcome changes, and for whom" in §3 shows which of the three each outcome changes.

The evidence in §1 touches all three. The `tdm-reservation` header and the footer of the Pure Portals both state rights. They contradict each other. The KB's supply of texts to GPT-NL makes them available outside its own website. The load at Read the Docs and Wikimedia is a matter of service.

### What is not known

The result of any response depends on two questions. Neither has an answer yet. The first is which bots cause the load at a repository. No load figures for Dutch repositories were found (searched 2026-10-22; [gap 2](../research/gap-analysis.md#the-gaps)). The surveys abroad do not give shares of load by type of bot (§1). The second is whether anything makes bots follow the terms a repository sets. An **incentive** is something outside the repository that gives a bot a reason to follow terms or makes ignoring them costly. The research finds three. The first is a default of a content delivery network (CDN), a service such as Cloudflare that stands in front of a website and decides which requests get through. The others are a law with a penalty and a deal with money in it (P10).

## 3. Decisions and their consequences

Repositories need to decide what to do about bots, and the working group aims to help them decide. The result of a decision depends on those two questions: which bots cause the load, and whether an incentive makes bots follow the terms a repository sets. The working group's document proposes three scenarios (A, B and C) and a variant between scenario B and scenario C. Each is a stance a repository can take. This report gives each a name that describes what it does. It adds No Decision as a fifth scenario and a baseline for comparison.

In the table under "Where each scenario leads", each row is a scenario and each column is a combination of answers to the two questions. Each cell gives a judgement of the likely outcome and one line on what decides it. None of the cells has been measured. The names of the outcomes come from [outcomes inferred from the research](outcomes.md).

### The scenarios

- **No Decision.** Repositories and their vendors continue as they do now. Several Dutch repositories already run defences, mostly ones the platform or vendor chose (P8). These defences examine how a bot behaves and ignore what the content is used for. The KB already supplies texts to GPT-NL by agreement (§1). That supply is a case of the [Selective Supply](outcomes.md#selective-supply) outcome. The table below leaves Selective Supply out, because it rests on agreements with chosen builders, whichever bots cause the load.
- **Stay Open.** The group's scenario A, open access. Repositories stay fully open to automated use by public and commercial parties and add capacity (CDNs, bulk routes) to handle the load. The group's document calls this the present situation with a short-term fix for server load. P8 tests that claim.
- **Access on Conditions.** The group's scenario B, regulated and semi-open access. Access for AI training is encouraged on stated conditions. It rests on rules for the compliant majority and on deterrence, with no technical barrier. Repositories tie access rules to legal terms (text and data mining opt-outs, licences) through machine-readable licence headers, API keys, User-Agent verification and rate limits, and they monitor traffic together. It does not exclude bots that break the rules.
- **Machine Channel.** The group's variant between scenario B and scenario C. Open reading for people without a login, plus a separate bulk route and API with higher limits for bots that sign their requests and accept machine-readable terms (TDM reservation, RSL).
- **Federation Login.** The group's scenario C, controlled access through identification. Access only after authentication through the academic federation (eduGAIN, SURFconext), with rules based on user attributes, and AI training inside a protected national or European environment. It protects rights strongly but excludes people outside the federation. That exclusion conflicts with open science.

The [directions](directions.md) are what SURF could do to implement one of these scenarios (§6). The potential solutions in the overview are existing measures that might help. They serve the directions.

### The four combinations of answers

|  | **An incentive makes bots follow terms** | **No incentive** |
|---|---|---|
| **Polite bots cause most of the load** | polite, incentive | polite, no incentive |
| **Disguised scrapers cause most of the load** | disguised, incentive | disguised, no incentive |

Naive scrapers are easy to identify in a log (P2), and a limit per address catches them. The columns therefore leave them out.

The two columns for disguised scrapers lead to nearly the same outcomes. With disguised scrapers an incentive hardly matters, because those scrapers do not do what an incentive rewards: they do not register, follow terms or use a bulk route. The columns "disguised, incentive" and "disguised, no incentive" therefore differ only in who sets the terms for the few polite bots. With polite bots and no incentive, robots.txt and rate limits still work because polite bots follow them. Terms per use (terms that allow some uses and refuse others) have no effect on these bots.

### Where each scenario leads

| Scenario | Polite, incentive | Polite, no incentive | Disguised, incentive | Disguised, no incentive |
|---|---|---|---|---|
| **No Decision** | **Vendor Rules**, or **Legal Rules** once the law is enforced. The party with the incentive sets the terms; for the Pure Portals that is Elsevier already. | **Fortress.** Each repository denies bots in robots.txt. Polite bots obey, and research harvesters are excluded with them. | **Fortress**, under **Vendor Rules** where a vendor runs the servers in front of the site. The incentive sets terms for polite bots, but the load comes from bots it does not affect. | **Fortress.** Each repository adds challenges and allow-lists on its own, and welcome traffic is caught too (P3). |
| **Stay Open** | **Open at Own Cost.** It sets no terms, so the incentive goes unused. Bulk routes may move polite crawlers away from the website (P6). | **Open at Own Cost.** The bill depends on whether bulk routes move polite crawlers away from the website (P6). | **Open at Own Cost**, as long as someone pays. Disguised scrapers do not use bulk routes, so caching and capacity handle the load. | **Open at Own Cost**, changing to **Fortress** if the bill becomes too high. |
| **Access on Conditions** | **Sector Front Door.** It works as designed: bots follow terms per use and take the bulk route. For open publications the terms control access only (P9). | **Shared Defence**, with terms that bots can ignore. robots.txt and rate limits restrain polite bots; terms per use have no effect on them. | **Shared Defence**, or **Fortress** if monitoring stays local. Its terms and keys do not affect the bots causing the load; what helps is its shared monitoring. | **Shared Defence**, or **Fortress** if monitoring stays local. Same as with an incentive. |
| **Machine Channel** | **Sector Front Door.** Bots sign and use the separate route; people read without a login. | **Shared Defence** with a way in for research. Harvesters register anyway and use the separate route; crawlers stay on the website under robots.txt and rate limits. | **Shared Defence.** The website still needs challenges against scrapers posing as people, but harvesters have their own way in, so fewer are caught (P3). | **Shared Defence.** Same as with an incentive. |
| **Federation Login** | **Selective Supply.** The login stops the load, though polite bots would have followed terms without it. | **Selective Supply.** The login stops the load; everyone outside the federation loses availability. | **Selective Supply.** The login excludes bots without an account. | **Selective Supply.** Same as with an incentive. |

Read across a row, the table shows how much a decision depends on what is not yet known:

- The Machine Channel scenario ends in the Sector Front Door or Shared Defence outcome in every column. As long as the licence stays open, its terms control access only (P9), so the scenario changes only the service. The table "What each outcome changes" lists rights for the Sector Front Door outcome because there terms per use also cover content in copyright. Its outcome does not depend on what Peil, the tool that reads access logs, finds.
- The Access on Conditions scenario ends in the Sector Front Door outcome only where polite bots cause the load and an incentive exists. Elsewhere bots can ignore its terms. What works there is the shared monitoring that Access on Conditions also asks for. Whether it succeeds therefore depends on which bots cause the load. That dependence is the reason to run the Peil pilot (§5) before choosing it. Where polite bots do cause the load, whether to serve or refuse them depends on their use. The working group's vision and legal work streams decide that question (§7).
- The Federation Login scenario ends in the same place in every column. It protects content by requiring a login. In every column, everyone outside the federation loses availability.
- The Stay Open scenario depends on what staying open costs, and no price has been found (searched 2026-12-07; [problems](../research/problems.md#cost); see the table of variables below and §5).
- Without a decision, repositories end in the Fortress outcome, or in the Vendor Rules outcome where a vendor controls an incentive.

Shared Defence is the outcome that appears in every column except "polite, incentive". It rests on the fewest assumptions not yet shown to be right.

### What each outcome changes, and for whom

| Outcome | Openness changed | Who sets the rules |
|---|---|---|
| **Fortress** | Service; availability for bots with no other route | Each repository, in practice the platform's defaults |
| **Vendor Rules** | Service and rights | The vendor |
| **Legal Rules** | Rights | The law |
| **Sector Front Door** | Service and rights | SURF, or [UKB](#ukb) or COAR |
| **Shared Defence** | Service | The sector, with SURF running the shared parts |
| **Selective Supply** | Rights and availability | Whoever signs the agreements or runs the login |
| **Open at Own Cost** | None | Each repository, as now |

UKB is the partnership of the 13 Dutch university libraries and the KB (the national library).[^ukb]
{: #ukb }

The cost of each outcome and who gets caught (P3) are in [What each outcome changes](outcomes.md#what-each-outcome-changes).

The gatekeeper changes with the outcome. Today Elsevier is the gatekeeper for the Pure Portals. SURF would be the gatekeeper in the Sector Front Door outcome and under the Machine Channel and Federation Login scenarios.

### What decides the column, and how to find out

| Variable | Values | How to determine it | Assumptions it covers |
|---|---|---|---|
| Who causes the load | Polite bots, or disguised scrapers; naive scrapers counted separately | Peil on each repository's logs ([§5](#5-how-to-test-them)); behaviour tests later | P1, P2 |
| Whether an incentive makes bots follow terms | Yes (a CDN default, a law with a penalty, money) or no | The external signs, with their dated state, are in [Signs that tell the outcomes apart](outcomes.md#signs-that-tell-the-outcomes-apart) | P4, P7, P10 |
| Whether a bulk route moves bots away from the website | Yes or no | Peil before and after a repository offers a bulk route | P6 |
| What staying open costs | An amount per repository | Ask the pilot repositories for their hosting bills ([§5](#5-how-to-test-them)) | The price of Stay Open |
| How much welcome traffic a defence stops | A share of requests | Peil's OAI-PMH count next to the defence's own logs ([§5](#5-how-to-test-them)) | P3 |

Two of these variables move with the scenario chosen. The Stay Open, Access on Conditions and Machine Channel scenarios all offer a bulk route. A bulk route may move polite bots away from the website (P6) and so change the load the website sees. Sector coordination could also create an incentive where there is none: a shared statement on AI crawlers, for example, or SRAM (SURF's service for research access management) accepting machine clients. The other signs depend on parties outside the sector, such as the European Commission, the courts and AI companies. [Signs that tell the outcomes apart](outcomes.md#signs-that-tell-the-outcomes-apart) lists them. Any of these signs that occurs moves the working group from one column to another.

### The answer differs by type of content

The kind of content and who has the rights to it decide which version of the table applies. Most open publications are CC BY, so terms per use change little for them (P9 in [What the scenarios rely on](#4-what-the-scenarios-rely-on)). [Points that cut across the outcomes](outcomes.md#points-that-cut-across-the-outcomes) compares publications, heritage and research data.

## 4. What the scenarios rely on

The scenarios rely on the assumptions below. P1 to P8 come from the group's document; this report adds P9 and P10.

| Assumption | Question | Evidence | State |
|---|---|---|---|
| **P1** Disguised scrapers (group 3) cause the overload | Behaviour | UvA's experience, Wikimedia and Hellman describe disguised scrapers, while LWN found the large AI crawlers identifiable ([gap 2](../research/gap-analysis.md#the-gaps)). No source gives a share (not found by 2026-10-22). Disguised bots look like browsers in a log, so counting them would need tests of how a client behaves. | Plausible, not measured |
| **P2** Naive scrapers (group 2) are rare | Behaviour | The group's experience is that they are becoming rare. No measurement was found (searched 2026-12-08; [claims](../research/claims.md), U63). These bots are easy to identify, so a log can count them: many requests from one address (the group's example), or an empty or default-tool User-Agent. | Untested |
| **P3** Blocking also stops welcome traffic | Both | The group's concern is people blocked by mistake; WUR Library answers it with a block page and a request ID. Some defences stop research harvesters as well as people ([caught in the net](../research/problems.md#caught-in-the-net)). No source was found that measures how much welcome traffic a defence stops (searched 2026-12-08; [claims](../research/claims.md), U64). | Supported; size unknown |
| **P4** Access on Conditions serves "the compliant majority" | Use, for polite bots | Compliance with robots.txt is inconsistent[^arxiv-robots]; operators exempt user-driven fetches from robots.txt ([policies](../research/solutions/rules-and-norms/codes-of-conduct/crawler-operator-policies.md)). Operators commit to robots.txt. Anthropic also says it recognises a "no AI training" line in robots.txt. No test of that claim was found by 2026-12-01 ([claims](../research/claims.md), U13 and U62). No measurement was found of a bot obeying TDMRep, Content Signals or aipref, nor of a crawler that calls an RSL licence server (searched 2026-10-22; [gap analysis](../research/gap-analysis.md#the-short-version)). A User-Agent is only a claim, so verifying it means checking it against the addresses operators publish (§5). If P1 is right, the compliant bots are not where most load comes from. | Untested, and in tension with P1 |
| **P5** Some AI agents prefer JSON endpoints | Behaviour | The group's document says some do. No source on JSON endpoints was found (searched 2026-12-08; [claims](../research/claims.md), U66). Two vendors measured requests for Markdown copies of pages instead. On one site, agents asked for Markdown in most reads. One agent, Claude Code, made nearly all of those requests. In a study of 25 sites, most agent fetches asked for Markdown ([cheaper to crawl](../research/solutions/technical/blocking-and-throttling/site-design.md#limits-and-side-effects)). A third vendor's test on its own site saw HTML fetched far more often than Markdown copies (Otterly; not yet in the research folder). | No support found for JSON; mixed for Markdown |
| **P6** A bulk route draws bots away from the website | Behaviour | The group's document gives arXiv, OpenAlex and Wikimedia as examples that it works. No measured switch from crawling to a dump was found (searched 2026-10-22; [gap 5](../research/gap-analysis.md#the-gaps)). | No measurement found |
| **P7** Bots register when a repository offers them something in return, such as higher limits | Behaviour | Some services offer higher limits to clients that identify themselves. Zenodo serves larger result pages to authenticated requests, and Wikimedia announced higher limits for identified traffic from April 2026 ([rate limits](../research/solutions/technical/blocking-and-throttling/rate-limits.md)). No source was found that counts the bots that registered for such an offer, and no case was found of a bot registering with a repository (searched 2026-12-08; [claims](../research/claims.md), U67). No major AI crawler that uses tokens was found (searched 2026-10-22; [RSL licence server](../research/solutions/technical/access-passes/rsl-licence-server.md)). The proof of concept shows that the steps work for bots written for it. That does not show how real bots behave (§8). | No support found |
| **P8** Stay Open describes the current situation | Both | Several Dutch repositories already run challenges, deny-by-default robots.txt, or servers in front of the site that admit only verified bots, as the Pure Portals do[^pure-ai-bots]. | Not the case for several repositories |
| **P9** A repository can set conditions on use | Use | An open licence already permits text and data mining, and Authors Alliance says CC licences "are not designed to limit or restrict AI training" ([stakeholders](../research/stakeholders.md#authors-and-data-subjects)). Art. 25fa Auteurswet lets the author of a short scientific work make it freely available after a reasonable period, if the research was wholly or partly paid for with Dutch public funds.[^auteurswet] A copy made available this way is a Taverne copy. For Taverne copies, UKB's copyright working group says the rights lie with the publishers. Some Pure Portals show a footer reserving TDM and AI training rights. UKB says Elsevier apparently added this footer and has no right to set it ([the Netherlands](../research/landscape/netherlands.md#what-this-means-for-gating)). For heritage in copyright, such as the KB's, the institution can set conditions. | Not for most open publications |
| **P10** An incentive makes bots follow terms | Use, for polite bots | The research finds three incentives. A CDN default works at scale: Cloudflare writes Content Signals into more than 3.8 million domains ([gap analysis](../research/gap-analysis.md#do-they-just-exist-or-are-they-used)), but the incentive belongs to Cloudflare, and for the Pure Portals to Elsevier. The law does not yet serve as an incentive: the Commission has not published its list of opt-out protocols,[^ec-optout-faq] the AI Office's first requests were reported to ask about documentation and Code of Practice adherence, not copyright,[^iapp-rfi] and C-250/25 has an Advocate General's Opinion only.[^curia-c250-25] Money is paid through a collective: Yahoo pays the RSL Collective (being renamed the Internet Licensing Collective),[^digiday-ilc] but by 2026-12-07 no open-access host was found among those paid. | One works: a vendor's CDN default |

P1, P3 and P4 matter most. If disguised scrapers cause most of the load, the statements of allowed use, keys and verification in Access on Conditions act on the bots that cause little of it. If polite bots cause much of it, Access on Conditions could work well. Its bulk route still depends on P6 and P7, and neither has support so far. The two cases cannot both be true at the same repository. P3 concerns what any defence costs: how much traffic that the repository team wants it also stops. Measuring at each repository would show which of these is the case there.

P9 limits Access on Conditions for open publications in every column, because terms per use cannot withdraw what an open licence allows. P10 corresponds to the incentive columns of the table in §3. It is stated as an assumption so that its evidence and state appear in the same table as the others.

## 5. How to test them

Most of these questions can be answered from access logs. [Peil](../peil/README.md) is a tool that a repository team runs on its own logs. It reports how requests, bytes and time are divided over the bot classes, which bots sign their requests, how often each bot asks for paths that robots.txt denies, and whether a bot's claimed name matches the addresses its operator publishes. Peil shows how a bot behaves. It shows how the content is used only for bots that declare their use. Its behaviour tests are designed but not yet built.

The proposed pilot starts with DANS Data Stations, DataverseNL and 4TU.ResearchData. A second step adds Utrecht's DSpace 7, one OJS platform and Delpher, and the Pure Portals would report through UKB ([pilot choice](../peil/design.md#choosing-pilot-partners)). Each pilot repository would also be asked for its hosting bills, so that the cost of Stay Open can be estimated ([evidence on cost](../research/problems.md#cost)). The pilot would start with logs only. If bots prove to be a small share of the load, it would stop there. The [design](../peil/design.md) and the [code](../peil/code.md) give the details.

## 6. What SURF could do

The [directions](directions.md) are what SURF could do about the problems in this report. Each serves one or more of the scenarios.

- [A Measure Bots](directions.md#a-measure-bots): divide the traffic at a few Dutch repositories by bot class and request type, and ask the repository teams what serving bots costs them.
- [B Register Research Crawlers](directions.md#b-register-research-crawlers): let a researcher or institution register a crawler or pipeline as a machine client, so that repository teams and CDN rules can let it through.
- [C Strengthen Platforms](directions.md#c-strengthen-platforms): change the defaults of the platforms Dutch repositories run, with caching, limits on faceted search and bulk routes.
- [D Defend Together](directions.md#d-defend-together): run a defence that Dutch repositories share, operated in front of them by a national operator such as SURF. It cuts scraper load and lets research reusers through.
- [E Shape the Rules](directions.md#e-shape-the-rules): take part where the rules are set, such as the Commission's list of opt-out protocols and the IETF aipref group.
- [F Negotiate with AI Operators](directions.md#f-negotiate-with-ai-operators): negotiate, as one party, a service tier for AI operators that rely on Dutch open content.
- [G Issue Licences](directions.md#g-issue-licences): publish terms per use in machine-readable form (RSL) and check a licence token at the servers in front of the site.

The directions document judges that the most to gain appears to lie in direction A, direction B and direction C, with direction E alongside at low cost. [Practices](practices.md) describes what each direction changes for repository teams.

## 7. Considerations for the vision and legal work streams

The points below follow from the technical work. Deciding them is a matter for the vision and legal work streams.

- **Vision and legal: which uses do repository teams welcome?** The group's document lists open academic language models as a benefit of Stay Open, and commercial AI products among its risks. A shared answer for each kind of content would tell the technical work stream which cell each bot belongs in. It would therefore also show which defence costs are worth paying. UKB's copyright working group has given a first answer for one use. On GPT-NL (16 December 2025) it advised giving no permission except for public-domain content and reserving rights in the terms of use. For theses, one option it gives is taking them offline. That advice changes rights and availability and does not address crawlers. Whether the UKB plenary adopted it is not stated.[^ukb-gptnl]
- **Legal: who has the rights to set conditions.** Terms per use, as in Access on Conditions, have effect only where the repository or its institution has the rights. The evidence is in P9 in [What the scenarios rely on](#4-what-the-scenarios-rely-on).
- **Vision and governance: who becomes the gatekeeper.** Today Elsevier decides which bots are admitted to the Pure Portals. In the Sector Front Door outcome and under the Machine Channel or Federation Login scenario, SURF would decide. The questions of governance and neutrality would then apply to SURF as well, such as whether it would need data-intermediary status ([Points that cut across the outcomes](outcomes.md#points-that-cut-across-the-outcomes)).
- **Vision: where a login fits with open access.** A login for heavy or bulk use, as in the Machine Channel scenario, fits the Budapest Open Access Initiative and Plan S. A login for every reader, as in the Federation Login scenario, does not. The principles and their sources are in [Points that cut across the outcomes](outcomes.md#points-that-cut-across-the-outcomes).
- **Vision and impact: a welcome use can lead to an unwelcome one.** The news outlets limiting the Internet Archive did so because of what others take from it ([caught in the net](../research/problems.md#caught-in-the-net)). Harvesters and aggregators of research output raise the same question: blocking an AI crawler at the repository does not prevent the crawler from obtaining the content from a harvester or aggregator.
- **Legal: what counts as a valid reservation.** Courts have not settled what a machine-readable opt-out looks like ([case law](../research/context/case-law.md)). Which opt-out a repository team sends, and whether bots read it, depends on that answer.
- **Legal: logs are personal data.** Measuring bots means processing IP addresses. IP addresses can be personal data. In Breyer (2016) the Court of Justice of the EU ruled on a dynamic IP address that a website operator records. The address is personal data for that operator where the operator has legal means to identify the person with additional data from the internet service provider.[^breyer] The ruling interprets the data protection directive that the GDPR replaced. A pilot would need a legal basis and data minimisation. Peil's report keeps only network prefixes. The research folder covers personal data in training sets ([personal data](../research/context/personal-data.md)) and does not cover logs.
- **Legal: obligations cover only some bots.** The AI Act's copyright duties fall on providers of general-purpose AI models ([AI Act](../research/context/ai-act.md)). Scrapers that sell data on, or hide who they are, fall outside these duties.
- **Vision and impact: "open for reading" versus "open for training".** One AI operator now says it recognises a "no AI training" line in robots.txt. Whether it follows that line has not been tested ([claims](../research/claims.md), U13 and U62). Whether universities want to publish such a line depends on whether they want their work open for reading only or for training as well.

## 8. A note on the proof of concept

A gateway was built as a design sketch and tested with bots written for the purpose. It does not show how real bots behave. Building it made three assumptions explicit: that declared bots cause much of the load, that a bulk route moves them (P6), and that bots will request tokens (P7) ([gateway](../gateway/README.md)). The gateway is one implementation of direction G, Issue Licences, and other directions reuse several of its parts ([directions](directions.md#g-issue-licences)).

[^coar-survey]: [Open repositories are being profoundly impacted by AI bots and other crawlers: results of a COAR survey](https://coar-repositories.org/news-updates/open-repositories-are-being-profoundly-impacted-by-ai-bots-and-other-crawlers-results-of-a-coar-survey/). Study. Checked 2026-10-22.
[^glame]: [Are AI bots knocking cultural heritage offline? (GLAM-E Lab, June 2025)](https://www.glamelab.org/files/Are_AI_Bots_Knocking_Cultural_Heritage_Offline.pdf). Study. Checked 2026-10-22.
[^sourcehut]: [git.sr.ht outage due to LLM crawlers (SourceHut status)](https://status.sr.ht/issues/2025-03-17-git.sr.ht-llms/). Primary. Checked 2026-10-22.
[^hellman]: [AI bots are destroying Open Access (Go To Hellman, 21 March 2025)](https://go-to-hellman.blogspot.com/2025/03/ai-bots-are-destroying-open-access.html?m=1). Secondary. Checked 2026-10-22.
[^mulvany]: [AI bot traffic: a real problem right now (Ian Mulvany, BMJ, 25 March 2025)](https://world.hey.com/ian.mulvany/ai-bot-traffic-a-real-problem-right-now-a6a513a3). Primary. Checked 2026-10-22.
[^rtd]: [AI crawlers need to be more respectful (Read the Docs, 25 July 2024)](https://about.readthedocs.com/blog/2024/07/ai-crawlers-abuse/). Primary. Checked 2026-10-22.
[^lwn-anubis]: [Anubis sends AI scraperbots to a well-deserved fate (LWN, 10 July 2025)](https://lwn.net/Articles/1028558/). Secondary. Checked 2026-10-22.
[^wikimedia-crawlers]: [How crawlers impact the operations of the Wikimedia projects (Wikimedia Diff, 1 April 2025)](https://diff.wikimedia.org/2025/04/01/how-crawlers-impact-the-operations-of-the-wikimedia-projects/). Primary. Checked 2026-10-22.
[^zenodo-jan]: [Zenodo: improvements and support expectations (28 January 2026)](https://blog.zenodo.org/2026/01/28/2026-01-28-improvements-and-support-expectations/). Primary. Checked 2026-10-22.
[^cf-radar]: [The crawl-to-click gap: Cloudflare data on AI bots, training, and referrals (Cloudflare, 29 August 2025)](https://blog.cloudflare.com/crawlers-click-ai-bots-training/). Primary. Checked 2026-10-22.
[^cf-perplexity]: [Perplexity is using stealth, undeclared crawlers (Cloudflare, 4 August 2025)](https://blog.cloudflare.com/perplexity-is-using-stealth-undeclared-crawlers-to-evade-website-no-crawl-directives/). Primary. Checked 2026-10-22.
[^perplexity-reply]: [Agents or bots? (Perplexity, 4 August 2025)](https://hub-prod.perplexity.ai/hub/blog/agents-or-bots-making-sense-of-ai-on-the-open-web). Primary. Checked 2026-10-22.
[^arxiv-robots]: [Scrapers selectively respect robots.txt directives (arXiv:2505.21733)](https://arxiv.org/abs/2505.21733). Study. Checked 2026-10-02.
[^lwn-2026]: [An update on the scraper situation (LWN, 10 July 2026)](https://lwn.net/Articles/1081915/). Secondary. Checked 2026-10-22.
[^nieman-ia]: [More than 340 local news outlets are limiting the Internet Archive's access (Nieman Lab, 20 May 2026)](https://www.niemanlab.org/2026/05/more-than-340-local-news-outlets-are-limiting-the-internet-archives-access-to-their-journalism/). Secondary. Checked 2026-10-22.
[^pure-ai-bots]: [AI bots and the Pure Portal (Elsevier Pure help, 19 October 2026)](https://pure.helpjuice.com/what-is-shown-on-the-portal/ai-bots-and-the-pure-portal). Primary. Checked 2026-12-07.
[^ec-optout-faq]: [Stakeholder consultation on AI and copyright compliance, FAQ (European Commission)](https://digital-strategy.ec.europa.eu/en/faqs/stakeholder-consultation-ai-and-copyright-compliance). Primary. Checked 2026-12-07; page last updated 1 December 2025.
[^iapp-rfi]: [Takeaways for GPAI providers from the AI Office's first requests for information (IAPP, 2 December 2026)](https://iapp.org/news/a/takeaways-for-gpai-providers-from-the-ai-office-s-first-requests-for-information). Secondary. Checked 2026-12-07 by a research agent; not opened here.
[^curia-c250-25]: [Curia, Opinion of Advocate General Szpunar in C-250/25, 3 Nov 2026](https://curia.europa.eu/site/jcms/p1_1000088866/en/). Primary. Checked 2026-12-07; no judgment listed.
[^digiday-ilc]: [Yahoo becomes first licensee of Spotify-like collective AI content licensing model (Digiday, 12 November 2026)](https://digiday.com/media/yahoo-becomes-first-licensee-of-spotify-like-collective-ai-content-licensing-model/). Secondary. Checked 2026-12-07.
[^ukb-gptnl]: [UKB scenarios inzake GPT-NL, deel 2 (UKB Werkgroep Auteursrecht, 16 December 2025)](https://ukb.nl/wp-content/uploads/2026/02/UKB-scenarios-inzake-GPT-NL-deel-2-publieksversie.pdf). Primary. Checked 2026-12-07 (pp. 5–6 and 11); read via a text extract.
[^breyer]: [Judgment of the Court in Case C-582/14, Breyer v Bundesrepublik Deutschland, 19 October 2016 (EUR-Lex)](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:62014CJ0582), para. 49 and point 1 of the ruling. Primary. Checked 2026-12-08.
[^ukb]: [UKB participating members](https://ukb.nl/en/about-ukb/participating-members/). Primary. Checked 2026-10-03.
[^auteurswet]: [Auteurswet (wetten.overheid.nl), art. 15n, 15o and 25fa](https://wetten.overheid.nl/BWBR0001886/). Primary. Checked 2026-10-22.
