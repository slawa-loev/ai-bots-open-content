# Directions

Date updated: 2026-12-08
Stack layers: L0–L9
Builds on the [gap analysis](../research/gap-analysis.md)

This doc compares seven directions that could act on the [gaps](../research/gap-analysis.md#the-gaps). It starts from the problems. Direction G, Issue Licences, is therefore one option among seven, and the gateway built in the PoC is one implementation of it. The ratings are judgements drawn from the cited evidence. Which direction to take is for the working group.

## Short version

- **Load is the most pressing problem.** Over 90% of repositories in the COAR survey report aggressive bots.[^coar-survey] Blocking cuts the load but also excludes archives and institutional users.[^nieman-ia][^mulvany]
- **Cooperation appears to work only where the cooperating party profits.** Agents sign their requests because signed traffic is admitted where unsigned traffic is blocked.[^cf-signed-agents] No comparable benefit was found for crawlers that read terms or fetch a licence token.[^rsl-home] One operator, Anthropic, says it recognises a "no AI training" line in robots.txt. Whether it follows that line is untested ([claims](../research/claims.md), U13 and U62).
- **Which bots carry a large share of the load at Dutch repositories is not known.** The crawlers of large AI companies appear identifiable and mostly follow robots.txt.[^lwn-2026] Scrapers on residential proxies are reported as well.[^wmf-2026] Load from the two adds up, so both can carry a large share at the same repository. The share each carries determines which direction is worth its cost.
- **The most to gain appears to lie in three directions.** Direction A (Measure Bots), direction B (Register Research Crawlers) and direction C (Strengthen Platforms) head the list, with direction E (Shape the Rules) alongside at low cost.
- **Direction G rests on three premises that lack evidence:** declared bots carry much of the load, a bulk route moves bots off the site, and bots will request tokens. No crawler was found that calls a licence server.[^rsl-home] Several parts of the gateway carry over to other directions.
- **Without a choice, the sector is already on three paths.** Repositories harden one by one, Elsevier sets the rules for the Pure portals, and content goes by agreement to chosen model builders. Each of them excludes some readers or bots. Which path is under way differs by type of content.

## What happens without a choice

These paths are under way and needed no decision ([outcomes](outcomes.md)). The directions below are judged by what they change about these paths.

- **Each repository hardens on its own.** Several Dutch repositories already deny most bots or run a challenge (a test the visitor's browser must pass before the page is served) ([the Netherlands](../research/landscape/netherlands.md)). Defences catch research crawlers and archives ([caught in the net](../research/problems.md#caught-in-the-net)). The search bots that are admitted decide who finds the content, and usage statistics do not count agents ([losing sight](../research/problems.md#losing-sight)). This path changes service, and availability for bots with no other route.
- **The vendor sets the rules.** Elsevier runs the servers in front of the Pure portals and sets their bot and TDM settings ([the Netherlands](../research/landscape/netherlands.md#what-this-means-for-gating)). This path changes service and rights. The libraries decide neither.
- **Content goes by agreement.** The KB gives its royalty-free texts to GPT-NL ([stakeholders](../research/stakeholders.md#libraries-archives-and-museums)). UKB's copyright working group advised reserving rights in the terms of use and, for theses, taking them offline as one option.[^ukb-gptnl] This path changes rights, and the agreements set them. It also changes availability for everyone outside the agreements.

The paths differ by type of content, and so do the directions that can act on them.

Table 1. Paths under way and directions that apply, by type of content
{: #table-1 }

| Content | Who runs the servers in front of the site | Path under way | Directions that apply directly |
|---|---|---|---|
| Publications (Pure portals, DSpace, OJS) | Elsevier for Pure; the university or its host for DSpace and OJS | The vendor sets the rules | A, with Elsevier supplying the figures for the Pure Portals; C in the platforms' own code, and through UKB for Pure; E |
| Research data (DANS Data Stations, DataverseNL, 4TU.ResearchData) | DANS on SURF's infrastructure; TU Delft Library for 4TU | Each hardens on its own | A, B, C, D |
| Heritage (Delpher, DBNL) | KB | Each hardens on its own; content by agreement | A, E, F |

Who runs the servers in front of each site is taken from [the Netherlands](../research/landscape/netherlands.md).

Most publications are CC BY, and an open licence already permits mining, so [terms per use](report.md#terms-per-use) (directions E and G) have less effect there than on heritage that is still in copyright ([outcomes](outcomes.md#points-that-cut-across-the-outcomes)).

## How directions are judged

Each direction is rated on the five criteria that head the columns of the [comparison](#comparison). The [gap analysis](../research/gap-analysis.md#where-acting-would-do-most) rates each gap on the same five. The ratings are judgements drawn from the cited evidence; none has been measured.

1. **Harm:** how large the underlying problem is, and how well evidenced, for open-access repositories and research.
2. **Incentive fit:** whether the party that must change its behaviour gains from doing so. The evidence in the [gap analysis](../research/gap-analysis.md#incentives) suggests this criterion predicts uptake best: tools that need nothing from bots are used, and tools that ask bots for something unrewarded are not.
3. **Position:** whether a sector organisation such as SURF, or the Dutch research and education sector as a whole, is well placed to act.
4. **Left open:** how much of the problem other parties leave open, that is, whether CDNs (content delivery networks, services such as Cloudflare that stand in front of websites), the law or sector bodies are unlikely to close the gap anyway.
5. **Cost:** the effort and money to act, and how hard the step is to reverse. A rating of L means cheap.

Whether others already cover a problem has no column of its own, because every gap is a problem that stays unaddressed for someone.

The Gaps line under each direction lists the gaps it addresses, by their number in the [gap analysis](../research/gap-analysis.md#the-gaps):

1. Load is cut only by defences that also exclude wanted users.
2. Which bots cause the load is not known per repository.
3. Research reusers cannot show who they are, so repository teams cannot admit them.
4. Hosts cannot say "yes for research, on terms for training" in a form bots act on.
5. Bulk routes do not draw scrapers off the site.
6. Non-commercial hosts get nothing back from AI use.
7. Usage figures hide agent use.
8. Hosts depend on vendors for the servers in front of their site and for the list of good bots.
9. Open data with personal data in it carries no machine-readable data-protection condition.

## The directions

The [report](report.md#the-scenarios) sets out five scenarios the working group can choose from: No Decision, Stay Open, Access on Conditions, Machine Channel and Federation Login. Each direction serves one or more of these scenarios. Direction A is the exception: it serves the choice between them. No direction serves the Federation Login scenario or the No Decision scenario. The No Decision scenario is there to compare the others with.

### A. Measure Bots

- **What.** Measure which bots visit a few Dutch repositories and what serving them costs. Divide the traffic at these repositories (DANS Data Stations, DataverseNL and 4TU.ResearchData) by bot class and request type. The questions are which bots cause load, on which paths, and whether they declare themselves. Ask the same repository teams what serving bots costs them, so that the Stay Open scenario and paying for the load can be priced.

- **Scenario.** None of the [scenarios](report.md#the-scenarios). Direction A serves choosing between them, because which bots carry a large share of the load and what staying open costs decide where each scenario leads.

- **Gaps.** 2 directly; it decides the weight of 1, 3, 5 and 6.

- **Evidence.** No public load figures for Dutch research repositories were found (searched 2026-10-22; [gap 2](../research/gap-analysis.md#the-gaps)). Usage statistics remove robots rather than count them.[^irus] The two readings of the load, declared crawlers or disguised scrapers, lead to different remedies.[^lwn-2026][^wmf-2026] Repository teams want the figures. The cost is analyst time and log access. No research repository was found that publishes what crawler traffic costs it (searched 2026-12-07; [cost](../research/problems.md#cost)).

- **Risks.** IP addresses in logs can be personal data,[^breyer] so access needs a legal basis and a retention limit. A few repositories may not represent the sector.

- **Carries over from the PoC.** [Peil](../peil/README.md) and its [design](../peil/design.md), with the [pilot plan](../gateway/15-bot-groups-and-crawl-scale.md#what-to-measure-in-a-pilot).

### B. Register Research Crawlers

- **What.** Give research crawlers a registered identity that repositories can admit. A researcher or institution registers a crawler or pipeline as a machine client under the research federation (SURF Research Access Management, SRAM, and eduGAIN, the link between the research and education federations of many countries). The client is tied to the institution's ROR ID (its identifier in the Research Organization Registry) and has a Web Bot Auth key (a key with which a bot signs each request). Repository teams and CDN rules can then let such clients through challenges and blocks.

- **Scenario.** [Machine Channel](report.md#the-scenarios). Direction B gives research crawlers and pipelines that sign their requests a separate way in. People continue to read without a login.

- **Gaps.** 3 and 1; in part 8, because the list of good bots would not be a vendor's.

- **Evidence.** No SRAM flow registers a machine client.[^sram] No AARC guideline on non-human identities was found.[^aarc] Defences catch wanted reusers. Over 340 local news outlets limit the Internet Archive,[^nieman-ia] and Delpher admits a fixed list of search and social bots[^delpher-robots] ([caught in the net](../research/problems.md#caught-in-the-net)). Both sides profit. The reuser gets through, and the repository team can admit it without admitting all bots. Some agents already sign their requests for the same reason.[^cf-signed-agents] SURF runs SRAM.

- **Risks.** No count of research crawlers was found (searched 2026-12-08; [claims](../research/claims.md), U65). If their number is small, so is the benefit. At DANS today an honest bot user agent passes the challenge anyway, so a separate way in matters there only if repository teams tighten their rules.[^dans-probe] Registration must stay free and fast, or it becomes a gate.

- **Carries over from the PoC.** Check-in, key registration, the directory, the revocation list and the edge kit (the nginx configuration a repository puts in front of its content).

### C. Strengthen Platforms

- **What.** Change the defaults of the platforms Dutch repositories run (Dataverse, DSpace, OJS, Djehuty, Pure; [the Netherlands](../research/landscape/netherlands.md)), so that serving bots costs the repositories less. The changes are to cache the long tail of pages, where bots cost most, cap faceted search, and offer bulk routes: machine endpoints, dumps and ResourceSync feeds. Make the changes in the platforms' own code, with the people who build them, so the repositories that run them benefit. This lets a repository stay open and carry the load itself. The costs found under direction A show whether funders need to pay for more capacity.

- **Scenario.** [Stay Open](report.md#the-scenarios), because the platforms carry the load themselves. The machine endpoints and dumps of direction C can also be the bulk routes of the Machine Channel scenario.

- **Gaps.** 1 and 5, for all bots, declared or not.

- **Evidence.** At Wikimedia, bots are about 35% of pageviews but at least 65% of the most costly traffic, because they read pages that are not in any cache.[^wikimedia-crawlers] Eric Hellman reported[^hellman] that he can no longer offer more than two facets. Elsevier says it is adding an update timestamp to Pure pages, aiming for bots to fetch each page at most once a day.[^pure-ai-bots] No guidance specific to DSpace or EPrints and no measured effect of such design changes was found (searched 2026-10-22). COAR's guidance says there is "no silver bullet".[^coar-dwb] This change asks nothing of bots. That fits the incentive finding. The load and cost figures are in [cost](../research/problems.md#cost).

- **Risks.** A change reaches repositories only after the projects that build these platforms release it and the repositories upgrade. Pure is Elsevier's product and its bot and TDM settings are vendor-only, so for Pure the route is UKB asking Elsevier.[^pure-ai-bots] The effect is unmeasured, and disguised scrapers may still find the expensive paths.

- **Carries over from the PoC.** The bulk channel and the collection index, as a reference for bulk routes.

### D. Defend Together

- **What.** A defence that a sector organisation could run in front of Dutch repositories. It cuts scraper load and admits research reusers (combined with direction B).

- **Scenario.** [Access on Conditions and Machine Channel](report.md#the-scenarios). Both scenarios lead to the Shared Defence outcome ([where each scenario leads](report.md#where-each-scenario-leads)) where bots ignore terms or disguise themselves. Direction D is the shared monitoring and the shared servers in front of the repositories that this outcome asks for.

- **Gaps.** 1 and 8.

- **Evidence.** Blocking AI crawlers cut Read the Docs' download bandwidth by 75%.[^rtd] Eleven Dutch Pure portals are already behind Elsevier's Cloudflare account.[^nl-observation] The account admits only Cloudflare-verified bots.[^pure-ai-bots] Whether small repositories have the staff to tune defences has not been measured. Direction A can measure it.

- **Risks.** A sector organisation becomes a gatekeeper for the sector's open content. Cost is high and hard to reverse. Whether it is needed depends on direction A.

- **Carries over from the PoC.** The edge kit and the nginx rules.

### E. Shape the Rules

- **What.** Take part where the rules for bots and AI reuse are set. These are the Commission's list of opt-out protocols, the IETF aipref group, AARC guidelines for machine identities, COUNTER agent metrics, and a sector statement on AI reuse of open content. Where this work leads to reservations, it changes the rights to use the content, and so what open access means.

- **Scenario.** [Access on Conditions](report.md#the-scenarios). Its terms per use have effect only where an incentive exists: something outside the repository, such as the law, that gives bots a reason to follow terms. The AARC work of direction E prepares direction B, and so the Machine Channel scenario. A sector statement on AI crawlers could also create an incentive. That would change which column of [table 3.2 in the report](report.md#table-3-2) applies.

- **Gaps.** 4 and 7; it also prepares direction B (AARC).

- **Evidence.** AI providers in the GPAI Code (the voluntary EU code of practice for providers of general-purpose AI models) commit to robots.txt only and to a list of other protocols that the Commission has not published.[^gpai-1-3][^ec-consultation] COUNTER defines `Access_Method: Agent`, reported only when a report consumer asks for it.[^counter-ai] No statement on AI crawlers from UKB, UNL (Universiteiten van Nederland, the association of the 14 Dutch universities) or SURF was found (searched 2026-12-07). UKB's copyright working group did advise on GPT-NL: no permission except for public-domain content, rights reserved in the terms of use, and taking theses offline as one option.[^ukb-gptnl] The cost is staff time, and the incentive is the law. That incentive is not yet shown to work. The Commission has not published its list and gives no date.[^ec-optout-faq] The AI Office's first requests for information (August 2026) were reported to ask about documentation and not about copyright.[^iapp-rfi] Case C-250/25 has an Advocate General's Opinion but no judgment.[^curia-c250-25]

- **Risks.** Direction E is slow. Publishers and CDNs also work on the outcome and pursue their own aims.

- **Carries over from the PoC.** The terms registry, as an example of terms per use in machine-readable form.

### F. Negotiate with AI Operators

- **What.** The sector negotiates, as one party, a service tier for AI operators that rely on Dutch open content: feeds, support, uptime.

- **Scenario.** [Access on Conditions and Machine Channel](report.md#the-scenarios). The tier offers AI operators a service on stated conditions, with feeds as a bulk route. A deal with money in it is one of the incentives the research found.

- **Gaps.** 6, and 5 if the tier includes a bulk route.

- **Evidence.** Five of nine named Wikimedia Enterprise partners are AI operators.[^register] Wikimedia ties the tier to protecting its servers.[^wmf-2026] Dutch institutions already negotiate as a consortium with publishers.[^elsevier-nl][^oaf-sn] No AI company was found among SCOSS funders.[^scoss] Money has begun to move through a collective: Yahoo is the first licensee of the RSL Collective (the non-profit that runs Really Simple Licensing, RSL, a vocabulary for AI licensing terms) at an undisclosed fee. The collective is being renamed the Internet Licensing Collective. No open-access host was found among the recipients.[^digiday-ilc]

- **Risks.** Operators would pay only for service, since they can already crawl open content. Research organisations may mine under DSM Art. 3, and contracts cannot override that (Art. 7), so a deal may never charge for the right.[^dsm-directive] The direction needs evidence from direction A that AI operators' bots carry a large share of the load.

- **Carries over from the PoC.** The ledger and the give-back records.

### G. Issue Licences

- **What.** The repository publishes its terms per use in machine-readable form (RSL). A bot that accepts the terms gets a licence token and sends it with each request, and the servers in front of the site check the token. The gateway built in the PoC is one implementation: a terms registry with RSL output, bot check-in, a licence server with DPoP-bound tokens (DPoP binds a token to the bot's key, so a copied token is of no use), a directory, a ledger, an edge kit and a bulk channel ([gateway design](../gateway/09-target-architecture.md)). The token changes the service a bot gets. The terms per use that the gateway publishes are the provider's own (design principles P2 and P6 in the [gateway design](../gateway/09-target-architecture.md#design-principles)). Where those terms reserve uses, they change the rights to use the content, and so what open access means.

- **Scenario.** [Machine Channel and Access on Conditions](report.md#the-scenarios). Direction G gives bots that sign their requests and accept the terms in RSL a separate way in. Licence headers and keys tie each request to the terms.

- **Gaps.** Aims at 1, 3, 4, 5 and 7 for bots that register.

- **Premises and evidence.**

    1. *Declared bots carry much of the load.* Unknown for Dutch repositories (no load figures were found by 2026-10-22). Elsewhere both readings have support ([gap 2](../research/gap-analysis.md#the-gaps)).
    2. *The gateway's bulk route moves bots off the site.* No measured switch from crawling to a dump was found (searched 2026-10-22; [gap 5](../research/gap-analysis.md#the-gaps)).
    3. *Bots will request licence tokens.* No crawler was found that calls a licence server ([gap analysis](../research/gap-analysis.md#the-short-version)). No AI company is named as supporting RSL.[^rsl-home] Yahoo licenses content through the RSL Collective,[^digiday-ilc] but that is a contract with a collective and gives no evidence about crawlers fetching tokens.

- **Risks.** The direction depends on a step that no crawler was found taking by 2026-10-22: requesting a licence token ([RSL licence server](../research/solutions/technical/access-passes/rsl-licence-server.md)). The gateway's licence server and DPoP binding implement that step. Built further without evidence, the gateway may serve bots that carry little of the load.

- **Carries over.** Most of the gateway is reusable: check-in and keys (direction B), the edge kit (directions B and D), the bulk channel and collection index (direction C), the terms registry (direction E), the ledger (direction F). Peil, the tool direction A uses, is separate from the gateway.

## Comparison

Tables 2 and 3 compare the directions. The cells are judgements; none has been measured.

Table 2. Ratings of the directions on the five criteria
{: #table-2 }

| Direction | Harm | Incentive | Position | Left open | Cost |
|-----------|:----:|:---------:|:--------:|:---------:|:----:|
| A. Measure Bots | H* | H* | H | H | L |
| B. Register Research Crawlers | M–H | H* | H* | H | M |
| C. Strengthen Platforms | H | H* | M | M | M |
| D. Defend Together | H | M | M | L* | H |
| E. Shape the Rules | M | L* | M | M | L |
| F. Negotiate with AI Operators | M | L–M* | M | H | M |
| G. Issue Licences | Unknown | L* | M | H | M* |

The ratings H, M and L are used as in the gap analysis. The column Incentive is incentive fit. The column Left open is how much of the problem other parties leave open.

Table 3. What each direction changes, and whether it depends on direction A
{: #table-3 }

| Direction | Openness | Needs A |
|-----------|----------|:-------:|
| A. Measure Bots | None | (is A) |
| B. Register Research Crawlers | Service | Partly |
| C. Strengthen Platforms | Service | No |
| D. Defend Together | Service | Yes |
| E. Shape the Rules | Rights* | No |
| F. Negotiate with AI Operators | Service | Yes |
| G. Issue Licences | Service and rights | Yes |

Openness says which of the [three kinds of openness](report.md#three-kinds-of-content-openness) a direction changes: the rights to use the content, its availability or the service a repository's server gives. Needs A says whether the direction depends on direction A.

Notes on the starred cells in tables 2 and 3:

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
5. **Direction F after direction A,** and only if AI operators' bots prove to carry much of the load.
6. **The gateway stays a testbed for direction G.** No further licence-server features until a bot is seen to use one.

This order is a proposal; the working group decides.

## What would change the ranking

Each row is a finding that would change the order above. Four of them can be measured at Dutch repositories. The other two depend on the European Commission and the Court of Justice of the EU (CJEU), so the working group can only watch for them.

Table 4. Findings that would change the order
{: #table-4 }

| Condition | How to find out | Rises | Falls |
|---|---|---|---|
| Declared AI crawlers carry a large share of the load | Measure: Peil on the pilot repositories' logs (direction A) | The gateway's bulk route; direction F | |
| Disguised or residential-proxy traffic carries a large share of the load | Measure: Peil on the pilot repositories' logs, then tests of how clients behave (direction A) | Directions B, C and D | Direction G |
| Research crawlers are rare at Dutch repositories | Measure: Peil on the pilot repositories' logs (direction A) | | Direction B |
| Serving bots costs repositories little | Measure: the pilot repositories' hosting bills (direction A) | Direction C, which is then enough for the Stay Open scenario | Direction D |
| The Commission recognises a protocol with terms per use | Watch: the Commission's list of opt-out protocols | Direction E, which moves from advocacy to implementation | |
| The CJEU rules in C-250/25 on training and the TDM exception | Watch: the judgment in C-250/25 | Direction E's work on reservations, with one answer | The same work, with the other answer |

The gaps with a good incentive fit (gaps 1, 3 and 7 in the [gap analysis](../research/gap-analysis.md#the-gaps)) are those where the party asked to act gains access, figures or relief it lacks today.

## Constraints for any direction

### What the law asks

From the [legal context](../research/context/README.md). Questions that need a lawyer are in [open legal questions](../research/context/open-legal-questions.md).

1. **Never charge for the right.** Research organisations under DSM Art. 3 may mine what they can lawfully access; contracts cannot override that (Art. 7).[^dsm-directive] Conditions attach only to a service.
2. **Record the claimed legal basis; do not decide it.** No registry a machine can check says who counts as a research organisation (Art. 2(1)).[^dsm-directive]
3. **Publish reservations a court would accept.** The Hamburg appeal court held that a plain-language ban in website terms is not a machine-readable reservation.[^case-law] The Amsterdam court of first instance found no sufficient machine-readable reservation.[^howardshome] On appeal, the court found the activity was not TDM and did not rule on the point,[^kluwer-howardshome-appeal] so the first finding carries little weight now.
4. **Keep the code that reads opt-outs pluggable.** The Commission's list of protocols has not appeared.[^ec-consultation][^ec-optout-faq]
5. **Do not apply "no AI" clauses or Art. 4 reservations to Art. 3 users by default.** This is a policy choice for the working group ([11](../gateway/11-open-questions-risks-and-decisions.md#legal-questions)).
6. **Say what clearance covers:** at most the act of mining. It covers neither outputs nor data protection.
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
[^dans-probe]: Probes of DANS Data Stations, 2026-10-03: a browser user agent got the Anubis challenge, an honest bot user agent did not. The probes were a few requests and do not amount to a test. Observation. Recorded in [proof-of-work challenges](../research/solutions/technical/blocking-and-throttling/proof-of-work-challenges.md).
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
[^digiday-ilc]: [Yahoo becomes first licensee of Spotify-like collective AI content licensing model (Digiday, 12 November 2026)](https://digiday.com/media/yahoo-becomes-first-licensee-of-spotify-like-collective-ai-content-licensing-model/). Secondary. Checked 2026-12-07.
[^breyer]: [Judgment of the Court in Case C-582/14, Breyer v Bundesrepublik Deutschland, 19 October 2016 (EUR-Lex)](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:62014CJ0582), para. 49 and point 1 of the ruling. Primary. Checked 2026-12-08.
