# Directions

Date updated: 2026-12-08
Stack layers: L0–L9
Builds on the [gap analysis](../research/gap-analysis.md)

This doc compares seven directions that could act on the [gaps](../research/gap-analysis.md#the-gaps). It starts from the problems. Direction G, Issue Licences, is therefore one option among seven, and the gateway built in the PoC is one implementation of it. The ratings are judgements drawn from the cited evidence. Which direction to take is for the working group.

## Short version

- **Load is the most pressing problem.** Over 90% of repositories in the COAR survey report aggressive bots.[^coar-survey] Blocking cuts the load but also shuts out archives and institutional users.[^nieman-ia][^mulvany]
- **Cooperation appears to work only where the cooperating party profits.** Agents sign their requests because signed traffic is let through where unsigned traffic is blocked.[^cf-signed-agents] No comparable benefit was found for crawlers that read terms or fetch a licence token.[^rsl-home] One operator, Anthropic, says it recognises a "no AI training" line in robots.txt; whether it follows it is untested ([claims](../research/claims.md), U13 and U62).
- **Who causes the load at Dutch repositories is not known.** The crawlers of large AI companies appear identifiable and mostly follow robots.txt;[^lwn-2026] scrapers on residential proxies are reported as well.[^wmf-2026] Which of the two it is decides which direction is worth its cost.
- **The most to gain appears to lie in direction A (measure bots), direction B (register research crawlers) and direction C (strengthen platforms), with direction E (shape the rules) alongside at low cost.**
- **Direction G rests on premises that lack evidence:** that declared bots cause much of the load, that a bulk route moves them, and that bots will request tokens. No crawler was found that calls a licence server.[^rsl-home] Several parts of the gateway carry over to other directions.
- **Without a choice, the sector is already on three paths.** Repositories harden one by one, Elsevier sets the rules for the Pure portals, and content goes by agreement to chosen model builders. Each of them shuts some readers or bots out, and which path is under way differs by type of content.

## What happens without a choice

These paths are under way and needed no decision ([outcomes](outcomes.md)). The directions below are judged by what they change about them.

- **Each repository hardens on its own.** Several Dutch repositories already deny most bots or run a challenge ([the Netherlands](../research/landscape/netherlands.md)). Research crawlers and archives are [caught in the net](../research/problems.md#caught-in-the-net), the search bots that are let through decide who finds the content, and usage statistics do not count agents. It changes service, and availability for bots with no other route.
- **The vendor sets the rules.** Elsevier runs the servers in front of the Pure portals and sets their bot and TDM settings ([the Netherlands](../research/landscape/netherlands.md#what-this-means-for-gating)). It changes service and rights, and the libraries decide neither.
- **Content goes by agreement.** The KB gives its royalty-free texts to GPT-NL ([stakeholders](../research/stakeholders.md#libraries-archives-and-museums)). UKB's copyright working group advised reserving rights in the terms of use and, for theses, taking them offline as one option.[^ukb-gptnl] It changes rights, which the agreements set, and availability for everyone outside the agreements.

The paths differ by type of content, and so do the directions that can act on them:

| Content | Who runs the servers in front of the site | Path under way | Directions that apply directly |
|---|---|---|---|
| Publications (Pure portals, DSpace, OJS) | Elsevier for Pure; the university or its host for DSpace and OJS | The vendor sets the rules | A, with Elsevier filling in the report; C in the platforms' own code, and through UKB for Pure; E |
| Research data (DANS Data Stations, DataverseNL, 4TU.ResearchData) | DANS on SURF's infrastructure; TU Delft Library for 4TU | Each hardens on its own | A, B, C, D |
| Heritage (Delpher, DBNL) | KB | Each hardens on its own; content by agreement | A, E, F |

Most publications are CC BY, and an open licence already permits mining, so terms per use (directions E and G) have less effect there than on heritage that is still in copyright ([outcomes](outcomes.md#points-that-cut-across-the-outcomes)).

## How directions are judged

Each direction is rated on the five criteria that head the columns of the [comparison](#comparison). The [gap analysis](../research/gap-analysis.md#where-acting-would-do-most) rates each gap on the same five. The ratings are judgements drawn from the cited evidence; none has been measured.

1. **Harm:** how large the underlying problem is, and how well evidenced, for open-access repositories and research.
2. **Incentive fit:** whether the party that must change its behaviour gains from doing so. The evidence in the [gap analysis](../research/gap-analysis.md#incentives) suggests this criterion predicts uptake best: tools that need nothing from bots are used, and tools that ask bots for something unrewarded are not.
3. **Position:** whether SURF or the Dutch research and education sector is well placed to act.
4. **Left open:** how much of the problem other parties leave open, that is, whether CDNs, the law or sector bodies are unlikely to close the gap anyway.
5. **Cost:** the effort and money to act, and how hard the step is to reverse. L is cheap.

Whether others already cover a problem has no column of its own, because every gap is a problem that stays unaddressed for someone.

## The directions

The [report](report.md#the-scenarios) sets out five scenarios the working group can choose from: No Decision, Stay Open, Access on Conditions, Machine Channel and Federation Login. Each direction serves one or more of these scenarios, apart from direction A, which serves choosing between them. No direction serves the No Decision scenario, which is there to compare the others with, or the Federation Login scenario.

### A. Measure Bots

- **What.** Divide the traffic at a few Dutch repositories by bot class and request type: DANS Data Stations, DataverseNL and 4TU.ResearchData. Which bots cause load, on which paths, and do they declare themselves? Ask the same repository teams what serving bots costs them, so that the Stay Open scenario and paying for the load can be priced.

- **Scenario.** None of the [scenarios](report.md#the-scenarios). Direction A serves choosing between them, because who causes the load and what staying open costs decide where each scenario leads.

- **Gaps.** 2 directly; it decides the weight of 1, 3, 5 and 6.

- **Evidence.** We found no public load figures for Dutch research repositories (searched 2026-10-22). Usage statistics remove robots rather than count them.[^irus] The two readings of the load, declared crawlers or disguised scrapers, lead to different remedies.[^lwn-2026][^wmf-2026] Repository teams want the figures; the cost is analyst time and log access. No research repository was found that publishes what crawler traffic costs it (searched 2026-12-07). DOAJ says its fixes "increased our server spend significantly", without an amount.[^doaj-2026]

- **Risks.** IP addresses in logs can be personal data,[^breyer] so access needs a legal basis and a retention limit. A few repositories may not stand for the sector.

- **Carries over from the PoC.** [Peil](../peil/README.md) and the pilot plan in [15](../gateway/15-bot-groups-and-crawl-scale.md#what-to-measure-in-a-pilot). [Peil design](../peil/design.md) works this out: an instrument with behaviour probes, and how to choose pilot partners among Dutch research and heritage repositories.

### B. Register Research Crawlers

- **What.** Let a researcher or institution register a crawler or pipeline as a machine client, under the research federation (SRAM, eduGAIN) and tied to the institution's ROR ID, with a Web Bot Auth key. Repository teams and CDN rules can then let such clients through challenges and blocks.

- **Scenario.** [Machine Channel](report.md#the-scenarios). Direction B gives research crawlers and pipelines that sign their requests a separate way in, and people go on reading without a login.

- **Gaps.** 3 and 1; in part 8, because the list of good bots would not be a vendor's.

- **Evidence.** No SRAM flow registers a machine client.[^sram] No AARC guideline on non-human identities was found.[^aarc] Defences catch wanted reusers: news outlets limit the Internet Archive,[^nieman-ia] Delpher admits a fixed list of search and social bots,[^delpher-robots] and BMJ's bot protection broke institutional access.[^mulvany] Both sides profit: the reuser gets through, the repository team can admit it without opening the door to all. Signing is already done by some agents for the same reason.[^cf-signed-agents] SURF runs SRAM.

- **Risks.** The number of research crawlers is not measured; if it is small, so is the benefit. At DANS today an honest bot user agent passes the challenge anyway, so a separate way in matters there only if repository teams tighten their rules.[^dans-probe] Registration must stay free and fast, or it becomes a gate.

- **Carries over from the PoC.** Check-in, key registration, the directory, the revocation list and the edge kit.

### C. Strengthen Platforms

- **What.** Change the defaults of the platforms Dutch repositories run (Dataverse, DSpace, OJS, Djehuty, Pure): cache the long tail, cap faceted search, and offer bulk routes: machine endpoints, dumps and ResourceSync feeds. Make the changes in the platforms' own code, with the people who build them, so every repository that runs them benefits. This is how a repository stays open and carries the load itself; the costs from A show whether funders need to pay for more capacity.

- **Scenario.** [Stay Open](report.md#the-scenarios), because the platforms carry the load themselves. The machine endpoints and dumps of direction C can also be the bulk routes of the Machine Channel scenario.

- **Gaps.** 1 and 5, for all bots, declared or not.

- **Evidence.** At Wikimedia, bots are about 35% of pageviews but at least 65% of the most costly traffic, because they read pages that are not in any cache.[^wikimedia-crawlers] Hellman can no longer offer more than two facets.[^hellman] Elsevier says it is adding an update timestamp to Pure pages, aiming for bots to fetch each page at most once a day.[^pure-ai-bots] We found no guidance specific to DSpace or EPrints and no measured effect of such design changes (searched 2026-10-22). COAR's guidance says there is "no silver bullet".[^coar-dwb] The change asks nothing of bots, which fits the incentive finding.

- **Risks.** The projects that build these platforms move slowly. Pure is Elsevier's product and its bot and TDM settings are vendor-only, so for Pure the route is UKB asking Elsevier.[^pure-ai-bots] The effect is unmeasured, and disguised scrapers may still find the expensive paths.

- **Carries over from the PoC.** The bulk channel and the collection index, as a reference for bulk routes.

### D. Defend Together

- **What.** A defence that a national operator such as SURF could run in front of Dutch repositories that cuts scraper load and lets research reusers through (combined with B).

- **Scenario.** [Access on Conditions and Machine Channel](report.md#the-scenarios). Where bots ignore terms or disguise themselves, both lead to the Shared Defence outcome ([where each scenario leads](report.md#where-each-scenario-leads)), and direction D is the shared monitoring and the shared servers in front of the repositories that this outcome asks for.

- **Gaps.** 1 and 8.

- **Evidence.** Blocking AI crawlers cut Read the Docs' download bandwidth by 75%;[^rtd] eleven Dutch Pure portals are already behind Elsevier's Cloudflare account, which lets only Cloudflare-verified bots through.[^nl-observation][^pure-ai-bots] Small repositories lack the staff to tune defences.

- **Risks.** SURF becomes a gatekeeper for the sector's open content. Cost is high and hard to reverse. Whether it is needed depends on A.

- **Carries over from the PoC.** The edge kit and the nginx rules.

### E. Shape the Rules

- **What.** Take part where the rules are set: the Commission's list of opt-out protocols, the IETF aipref group, AARC guidelines for machine identities, COUNTER agent metrics, and a sector statement on AI reuse of open content. Where this leads to reservations, it changes the rights to use the content, and so what open access means.

- **Scenario.** [Access on Conditions](report.md#the-scenarios), whose terms per use have effect only where an incentive exists: something outside the repository, such as the law, that gives bots a reason to follow terms. The AARC work of direction E prepares direction B, and so the Machine Channel scenario. A sector statement on AI crawlers could also create an incentive, which would change which column of the report's table applies ([what decides the column](report.md#what-decides-the-column-and-how-to-find-out)).

- **Gaps.** 4 and 7; it also prepares direction B (AARC).

- **Evidence.** AI providers in the GPAI Code commit to robots.txt only and to a list of other protocols that the Commission has not published.[^gpai-1-3][^ec-consultation] COUNTER defines `Access_Method: Agent`, reported only when a report consumer asks for it.[^counter-ai] We found no statement on AI crawlers from UKB, UNL or SURF (searched 2026-12-07). UKB's copyright working group did advise on GPT-NL: no permission except for public-domain content, rights reserved in the terms of use, and taking theses offline as one option.[^ukb-gptnl] The cost is staff time, and the incentive is the law. That incentive is not yet shown to work: the Commission has not published its list and gives no date,[^ec-optout-faq] the AI Office's first requests for information (August 2026) were reported to ask about documentation, not copyright,[^iapp-rfi] and C-250/25 has an Advocate General's Opinion but no judgment.[^curia-c250-25]

- **Risks.** Slow, and the outcome is shared with publishers and CDNs that push their own aims.

- **Carries over from the PoC.** The terms registry, as an example of terms per use in machine-readable form.

### F. Negotiate with AI Operators

- **What.** The sector negotiates, as one party, a service tier for AI operators that rely on Dutch open content: feeds, support, uptime.

- **Scenario.** [Access on Conditions and Machine Channel](report.md#the-scenarios). The tier offers AI operators a service on stated conditions, with feeds as a bulk route, and a deal with money in it is one of the incentives the research found.

- **Gaps.** 6, and 5 if the tier includes a bulk route.

- **Evidence.** Five of nine named Wikimedia Enterprise partners are AI operators,[^register] and Wikimedia ties the tier to protecting its servers.[^wmf-2026] Dutch institutions already negotiate as a consortium with publishers.[^elsevier-nl][^oaf-sn] No AI company was found among SCOSS funders.[^scoss] Money has begun to move through a collective: Yahoo is the first licensee of the RSL Collective, being renamed the Internet Licensing Collective, at an undisclosed fee. No open-access host was found among the recipients.[^digiday-ilc]

- **Risks.** Operators would pay only for service, since they can already crawl open content. Research organisations may mine under DSM Art. 3, and contracts cannot override that (Art. 7), so the deal may never charge for the right.[^dsm-directive] Needs evidence from direction A that AI operators cause the load.

- **Carries over from the PoC.** The ledger and the give-back records.

### G. Issue Licences

- **What.** The repository publishes its terms per use in machine-readable form (RSL). A bot that accepts the terms gets a licence token and sends it with each request, and the servers in front of the site check the token. The gateway built in the PoC is one implementation: a terms registry with RSL output, bot check-in, a licence server with DPoP-bound tokens, a directory, a ledger, an edge kit and a bulk channel ([09](../gateway/09-target-architecture.md)). The token changes the service a bot gets. The terms per use that the gateway publishes are the provider's own (design principles P2 and P6 in [09](../gateway/09-target-architecture.md#design-principles)). Where those terms reserve uses, they change the rights to use the content, and so what open access means.

- **Scenario.** [Machine Channel and Access on Conditions](report.md#the-scenarios). Direction G gives bots that sign their requests and accept the terms in RSL a separate way in. Licence headers and keys tie each request to the terms.

- **Gaps.** Aims at 1, 3, 4, 5 and 7 for bots that register.

- **Premises and evidence.**

    1. *Declared bots cause much of the load.* Unknown for Dutch repositories (we found no load figures by 2026-10-22). Elsewhere both readings have support.[^lwn-2026][^wmf-2026]
    2. *The gateway's bulk route moves bots off the site.* We found no measured switch (searched 2026-10-22); Project Gutenberg still gets "a million requests" beside its bulk feeds.[^hellman]
    3. *Bots will request licence tokens.* No crawler was found that calls a licence server, and no AI company is named as supporting RSL.[^rsl-home] Yahoo licenses content through the RSL Collective,[^digiday-ilc] but that is a contract with a collective, and it says nothing about crawlers fetching tokens.

- **Risks.** The direction depends on a step no crawler is known to take: requesting a licence token. The gateway's licence server and DPoP binding implement that step. Built further without evidence, the gateway may serve bots that cause little load.

- **Carries over.** Most of the gateway is reusable: check-in and keys (B), the edge kit (B, D), the bulk channel and collection index (C), the terms registry (E), the ledger (F), Peil (A).

## Comparison

Judgements, not measurements. H, M, L as in the gap analysis. Incentive is incentive fit. Openness says which of the [three kinds of openness](report.md#three-kinds-of-content-openness) a direction changes: the rights to use the content, its availability, or the service a repository's server gives. Left open is how much of the problem other parties leave open. The column Needs A says whether the direction depends on direction A. Both are in the second table.

| Direction | Harm | Incentive | Position | Left open | Cost |
|-----------|:----:|:---------:|:--------:|:---------:|:----:|
| A. Measure Bots | H* | H* | H | H | L |
| B. Register Research Crawlers | M–H | H* | H* | H | M |
| C. Strengthen Platforms | H | H* | M | M | M |
| D. Defend Together | H | M | M | L* | H |
| E. Shape the Rules | M | L* | M | M | L |
| F. Negotiate with AI Operators | M | L–M* | M | H | M |
| G. Issue Licences | Unknown | L* | M | H | M* |

| Direction | Openness | Needs A |
|-----------|----------|:-------:|
| A. Measure Bots | None | (is A) |
| B. Register Research Crawlers | Service | Partly |
| C. Strengthen Platforms | Service | No |
| D. Defend Together | Service | Yes |
| E. Shape the Rules | Rights* | No |
| F. Negotiate with AI Operators | Service | Yes |
| G. Issue Licences | Service and rights | Yes |

Notes on the starred cells:

- **A:** harm is H, but indirectly. Incentive is H because repository teams want figures.
- **B:** incentive is H because both sides profit. Position is H because SURF runs SRAM.
- **C:** incentive is H because the direction asks nothing of bots.
- **D:** left open is L because CDNs sell this.
- **E:** incentive fit is L for bots, and the only incentive outside the repository is the law. Openness is rights if reservations follow.
- **F:** incentive is L–M because direction F targets two gaps. It is L for gap 6, because operators already have the content for free, and M for builders in gap 5 who want clean data.
- **G:** incentive is L for crawlers. Cost is M, and the gateway is already built.

## A possible order

1. **Direction A first.** It is cheap, and what it finds can change the order of the rest.
2. **Directions B and E in parallel.** Neither depends on the outcome of direction A to be useful, and both are cheap to start.
3. **Direction C next,** working with the platform communities.
4. **Direction D only if direction A shows small repositories cannot cope alone.**
5. **Direction F after direction A,** and only if AI operators turn out to cause much of the load.
6. **The gateway stays a testbed for direction G.** No further licence-server features until a bot is seen to use one.

This order is a proposal; the working group decides.

## What would change the ranking

- **Declared AI crawlers cause most load:** the gateway's bulk route and direction F rise.
- **Disguised or residential-proxy traffic dominates:** Directions B, C and D rise; direction G falls.
- **Research crawlers are rare at Dutch repositories:** direction B falls.
- **Serving bots costs repositories little:** the Stay Open scenario through direction C is enough, and direction D falls.
- **The Commission recognises a protocol with terms per use:** direction E moves from advocacy to implementation.
- **The CJEU rules in C-250/25 on training and the TDM exception:** direction E's work on reservations gains or loses weight with the answer.

The gaps with a good incentive fit (gaps 1, 3 and 7 in the [gap analysis](../research/gap-analysis.md#the-gaps)) are those where the party asked to act gains access, figures or relief it lacks today.

## Constraints for any direction

### What the law asks

From the [legal context](../research/context/README.md). Questions that need a lawyer are in [open legal questions](../research/context/open-legal-questions.md).

1. **Never charge for the right.** Research organisations under DSM Art. 3 may mine what they can lawfully access; contracts cannot override that (Art. 7).[^dsm-directive] Conditions attach to a service, not to the right.
2. **Record the claimed legal basis; do not decide it.** No registry a machine can check says who counts as a research organisation (Art. 2(1)).[^dsm-directive]
3. **Publish reservations a court would accept.** The Hamburg appeal court held that a plain-language ban in website terms is not a machine-readable reservation.[^case-law] The Amsterdam court of first instance found no sufficient machine-readable reservation,[^howardshome] but the appeal court found the activity was not TDM and did not rule on the point, so that finding carries little weight now.[^kluwer-howardshome-appeal]
4. **Keep the code that reads opt-outs pluggable.** The Commission's list of protocols has not appeared.[^ec-consultation][^ec-optout-faq]
5. **Do not apply "no AI" clauses or Art. 4 reservations to Art. 3 users by default.** This is a policy choice for the working group ([11](../gateway/11-open-questions-risks-and-decisions.md#legal-questions)).
6. **Say what clearance covers:** at most the act of mining; not outputs, not data protection.
7. **Treat personal data apart.** Copyright clearance does not cover it.[^edpb]

### What no direction may claim

1. That "no training" or "non-commercial only" is enforced once data leaves.
2. That attribution survives into a trained model.
3. That revoking a token makes a model forget.
4. That disguised bots are stopped.
5. That publishing terms or opt-outs makes bots follow them.
6. That give-back buys rights or better service.
7. That a registered domain is a verified organisation.

These follow from [after the download](../research/solutions/technical/after-the-download/README.md#analysis) and the [gap analysis](../research/gap-analysis.md).

[^coar-survey]: [Open repositories are being profoundly impacted by AI bots and other crawlers: results of a COAR survey](https://coar-repositories.org/news-updates/open-repositories-are-being-profoundly-impacted-by-ai-bots-and-other-crawlers-results-of-a-coar-survey/). Study. Checked 2026-10-22.
[^nieman-ia]: [More than 340 local news outlets are limiting the Internet Archive's access (Nieman Lab, 20 May 2026)](https://www.niemanlab.org/2026/05/more-than-340-local-news-outlets-are-limiting-the-internet-archives-access-to-their-journalism/). Secondary. Checked 2026-10-22.
[^mulvany]: [AI bot traffic: a real problem right now (Ian Mulvany, BMJ, 25 March 2025)](https://world.hey.com/ian.mulvany/ai-bot-traffic-a-real-problem-right-now-a6a513a3). Primary. Checked 2026-10-22.
[^cf-signed-agents]: [The age of agents: cryptographically recognizing agent traffic (Cloudflare, 28 August 2025)](https://blog.cloudflare.com/signed-agents/). Primary. Checked 2026-10-22.
[^rsl-home]: [rslstandard.org](https://rslstandard.org/): supporters are CDNs and publishers; no AI company named. Primary. Checked 2026-10-22. No crawler documentation naming RSL or a licence server was found; searched 2026-10-22. Recorded in [RSL licence server](../research/solutions/technical/access-passes/rsl-licence-server.md).
[^lwn-2026]: [An update on the scraper situation (LWN, 10 July 2026)](https://lwn.net/Articles/1081915/). Secondary. Checked 2026-10-22.
[^wmf-2026]: [The cost of "free": how Wikimedia Enterprise protects Wikipedia in the AI era (Wikimedia Foundation, 16 July 2026)](https://wikimediafoundation.org/news/2026/07/16/wikimedia-enterprise-protecting-wikipedia-ai/). Primary. Checked 2026-10-22.
[^irus]: [How IRUS excludes robots and rogue usage (Jisc)](https://irus.jisc.ac.uk/r5/us/about/policies/robots/). Primary. Checked 2026-10-22.
[^edpb]: [EDPB Opinion 28/2024 on AI models (17 December 2024)](https://www.edpb.europa.eu/system/files/2024-12/edpb_opinion_202428_ai-models_en.pdf). Primary. Checked 2026-10-22.
[^sram]: [APIs and tokens, SURF IAM knowledge base](https://servicedesk.surf.nl/wiki/spaces/IAM/pages/74227815/APIs+and+tokens). Primary. Checked 2026-10-22. None of the token types listed registers a machine client.
[^aarc]: [AARC guidelines](https://aarc-community.org/guidelines/). Primary. No guideline on non-human identities found. Searched 2026-10-22.
[^delpher-robots]: [delpher.nl/robots.txt](https://www.delpher.nl/robots.txt). Observation. Checked 2026-10-03.
[^dans-probe]: Probes of DANS Data Stations, 2026-10-03: a browser user agent got the Anubis challenge, an honest bot user agent did not. A few requests, not a test. Observation. Recorded in [proof-of-work challenges](../research/solutions/technical/blocking-and-throttling/proof-of-work-challenges.md).
[^wikimedia-crawlers]: [How crawlers impact the operations of the Wikimedia projects (Wikimedia Diff, 1 April 2025)](https://diff.wikimedia.org/2025/04/01/how-crawlers-impact-the-operations-of-the-wikimedia-projects/). Primary. Checked 2026-10-22.
[^hellman]: [AI bots are destroying Open Access (Go To Hellman, 21 March 2025)](https://go-to-hellman.blogspot.com/2025/03/ai-bots-are-destroying-open-access.html?m=1). Secondary. Checked 2026-10-22.
[^coar-dwb]: [COAR, Dealing with Bots](https://dealing-with-bots.coar-repositories.org/). Primary. Checked 2026-10-22.
[^rtd]: [AI crawlers need to be more respectful (Read the Docs, 25 July 2024)](https://about.readthedocs.com/blog/2024/07/ai-crawlers-abuse/). Primary. Checked 2026-10-22.
[^nl-observation]: Response headers of eleven Pure portals, 2026-10-03. Observation. Recorded in [the Netherlands](../research/landscape/netherlands.md#publications-cris-portals-and-repositories).
[^gpai-1-3]: [GPAI Code of Practice, copyright chapter, Measure 1.3](https://ec.europa.eu/newsroom/dae/redirection/document/118115). Primary. Checked 2026-10-06.
[^ec-consultation]: [Commission consultation on protocols for reserving rights from text and data mining](https://digital-strategy.ec.europa.eu/en/consultations/commission-launches-consultation-protocols-reserving-rights-text-and-data-mining-under-ai-act-and). Primary. Checked 2026-10-22. Ran 1 December 2025 to 23 January 2026; no published list found.
[^counter-ai]: [Best practice on AI usage (COUNTER Metrics)](https://www.countermetrics.org/code-of-practice/best-practice/bp-ai/). Primary. Checked 2026-10-22.
[^register]: [Wikimedia's 25th birthday gift (The Register, 16 January 2026)](https://www.theregister.com/2026/01/16/wikimedia_25_ai_partner_access/). Secondary. Checked 2026-10-22.
[^elsevier-nl]: [Agreement between the Netherlands and Elsevier](https://www.elsevier.com/open-access/agreements/ukb-surf). Primary. Checked 2026-10-22.
[^oaf-sn]: [Agreement registry: Springer Nature, UKB/SURF (OA Forward)](https://oaforward.org/community-resources/agreement-registry/sn2024ukb/). Secondary. Checked 2026-10-22.
[^scoss]: [SCOSS current funding calls](https://scoss.org/how-it-works/current-funding-calls/). Primary. Checked 2026-10-22. No AI company named among funders.
[^dsm-directive]: [Directive (EU) 2019/790, Art. 2(1), 3, 4 and 7 (EUR-Lex)](https://eur-lex.europa.eu/legal-content/EN-FR/TXT/?uri=CELEX:32019L0790). Primary. Checked 2026-10-02.
[^howardshome]: [Rechtbank Amsterdam, ECLI:NL:RBAMS:2024:6563 (HowardsHome)](https://data.rechtspraak.nl/uitspraken/content?id=ECLI:NL:RBAMS:2024:6563), para. 4.33. Primary. Checked 2026-10-22.
[^case-law]: [OLG Hamburg, 10 December 2025, 5 U 104/24 (Kneschke v LAION), reported by Bird & Bird](https://www.twobirds.com/en/insights/2025/germany/higher-regional-court-hamburg-confirms-ai-training-was-permitted-(kneschke-v,-d-,-laion)). Secondary. Checked 2026-10-02. Summary in [case law](../research/context/case-law.md).
[^kluwer-howardshome-appeal]: [Kluwer Copyright Blog on the HowardsHome appeal, 2 Nov 2026](https://legalblogs.wolterskluwer.com/copyright-blog/dpg-media-et-al-vs-howardshome-the-second-instance-dutch-ruling-on-the-press-publishers-right-and-tdm-exceptions/). Secondary. Checked 2026-12-01.
[^pure-ai-bots]: [AI bots and the Pure Portal (Elsevier Pure help, 19 October 2026)](https://pure.helpjuice.com/what-is-shown-on-the-portal/ai-bots-and-the-pure-portal). Primary. Checked 2026-12-07.
[^ukb-gptnl]: [UKB scenarios inzake GPT-NL, deel 2 (UKB Werkgroep Auteursrecht, 16 December 2025)](https://ukb.nl/wp-content/uploads/2026/02/UKB-scenarios-inzake-GPT-NL-deel-2-publieksversie.pdf). Primary. Checked 2026-12-07 (pp. 5–6 and 11); read via a text extract. Whether the UKB plenary adopted the advice is not stated.
[^ec-optout-faq]: [Stakeholder consultation on AI and copyright compliance, FAQ (European Commission)](https://digital-strategy.ec.europa.eu/en/faqs/stakeholder-consultation-ai-and-copyright-compliance). Primary. Checked 2026-12-07; page last updated 1 December 2025. The list follows stakeholder workshops; no date given.
[^iapp-rfi]: [Takeaways for GPAI providers from the AI Office's first requests for information (IAPP, 2 December 2026)](https://iapp.org/news/a/takeaways-for-gpai-providers-from-the-ai-office-s-first-requests-for-information). Secondary. Checked 2026-12-07 by a research agent; not opened here.
[^curia-c250-25]: [Curia, Opinion of Advocate General Szpunar in C-250/25, 3 Nov 2026](https://curia.europa.eu/site/jcms/p1_1000088866/en/). Primary. Checked 2026-12-07; no judgment listed.
[^doaj-2026]: [Open access vs open excess: DOAJ and AI scraper bots (DOAJ blog, 26 January 2026)](https://blog.doaj.org/2026/01/26/open-access-vs-open-excess-doaj-and-ai-scraper-bots). Primary. Checked 2026-12-07.
[^digiday-ilc]: [Yahoo becomes first licensee of Spotify-like collective AI content licensing model (Digiday, 12 November 2026)](https://digiday.com/media/yahoo-becomes-first-licensee-of-spotify-like-collective-ai-content-licensing-model/). Secondary. Checked 2026-12-07.
[^breyer]: [Judgment of the Court in Case C-582/14, Breyer v Bundesrepublik Deutschland, 19 October 2016 (EUR-Lex)](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:62014CJ0582), para. 49 and point 1 of the ruling. Primary. Checked 2026-12-08.
