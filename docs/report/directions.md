# Directions

Date updated: 2026-10-22
Stack layers: L0–L9
Builds on the [gap analysis](../research/gap-analysis.md)

This doc compares seven directions that could act on the [gaps](../research/gap-analysis.md#the-gaps). It starts from the problems, not from the PoC: the current gateway is direction G, one option among seven. The ratings are judgements drawn from the cited evidence. Which direction to take is for the working group.

## Short version

- **Load is the most pressing problem, and the usual answer costs the mission.** Over 90% of repositories in the COAR survey report aggressive bots.[^coar-survey] Blocking cuts the load but also shuts out archives and institutional users.[^nieman-ia][^mulvany]
- **Cooperation appears to work only where the cooperating party gains.** Agents sign their requests because signed traffic is let through where unsigned traffic is blocked.[^cf-signed-agents] No comparable gain was found for crawlers that read terms or fetch a licence token.[^rsl-home]
- **Who causes the load at Dutch repositories is not known.** The crawlers of large AI companies appear identifiable and mostly follow robots.txt;[^lwn-2026] scrapers on residential proxies are reported as well.[^wmf-2026] The answer decides which direction pays off.
- **The highest leverage appears to lie in A (measure), B (a lane for research machines) and C (platform defaults), with E (policy) alongside at low cost.**
- **G rests on premises that lack evidence:** that declared bots cause much of the load, that a bulk route moves them, and that bots will request tokens. No crawler was found that calls a licence server.[^rsl-home] Several parts of G carry over to other directions.

## How directions are judged

The criteria follow the [leverage criteria](../research/gap-analysis.md#where-the-leverage-is) in the gap analysis:

1. **Harm addressed:** the size and evidence of the problems it acts on.
2. **Unaddressed:** whether others already cover it.
3. **Incentive fit:** whether the party that must change gains from the change.
4. **Position:** whether SURF or the Dutch research and education sector is well placed to act.
5. **Counterfactual:** whether CDNs, the law or sector bodies would close the gap anyway.
6. **Cost and reversibility.**

## The directions

### A. Measure first

**What.** Split the traffic at a few Dutch repositories by bot class and request type: DANS Data Stations, DataverseNL and 4TU.ResearchData. Which bots cause load, on which paths, and do they declare themselves?

**Gaps.** 2 directly; it decides the weight of 1, 3, 5 and 6.

**Evidence for leverage.** No public load figures for Dutch research repositories were found.[^nl-absent] Usage statistics remove robots rather than count them.[^irus] The two readings of the load, declared crawlers or disguised scrapers, lead to different remedies.[^lwn-2026][^wmf-2026] Repository teams want the figures; the cost is analyst time and log access.

**Risks.** IP addresses in logs are personal data, so access needs a legal basis and a retention limit.[^edpb] A few repositories may not stand for the sector.

**Carries over from the PoC.** [Peil](../peil/README.md) and the pilot plan in [15](../gateway/15-bot-groups-and-crawl-scale.md#what-to-measure-in-a-pilot). [Peil design](../peil/design.md) works this out: an instrument with behaviour probes, and how to choose pilot partners among Dutch research and heritage repositories.

### B. A lane for research machines

**What.** Let a researcher or institution register a crawler or pipeline as a machine client, under the research federation (SRAM, eduGAIN) and tied to the institution's ROR ID, with a Web Bot Auth key. Repository teams and CDN rules can then let such clients through challenges and blocks.

**Gaps.** 3 and 1; in part 8, because the list of good bots would not be a vendor's.

**Evidence for leverage.** No SRAM flow registers a machine client.[^sram] No AARC guideline on non-human identities was found.[^aarc] Defences catch wanted reusers: news outlets limit the Internet Archive,[^nieman-ia] Delpher admits a fixed list of search and social bots,[^delpher-robots] and BMJ's bot protection broke institutional access.[^mulvany] Both sides gain: the reuser gets through, the repository team can admit it without opening the door to all. Signing is already done by some agents for the same reason.[^cf-signed-agents] SURF runs SRAM.

**Risks.** The number of research crawlers is not measured; if it is small, so is the gain. At DANS today an honest bot user agent passes the challenge anyway, so the lane matters there only if repository teams tighten their rules.[^dans-probe] Registration must stay free and fast, or it becomes a gate.

**Carries over from the PoC.** Check-in, key registration, the directory, the revocation list and the edge kit.

### C. Bot-robust platform defaults

**What.** Change the defaults of the platforms Dutch repositories run (Dataverse, DSpace, OJS, Djehuty, Pure): cache the long tail, cap faceted search, offer machine endpoints, and publish dumps and ResourceSync feeds. Work upstream, so every repository gains.

**Gaps.** 1 and 5, for all bots, declared or not.

**Evidence for leverage.** At Wikimedia, bots are about 35% of pageviews but at least 65% of the most costly traffic, because they read pages no cache holds.[^wikimedia-crawlers] Hellman can no longer offer more than two facets.[^hellman] Elsevier adds an update timestamp to Pure so bots fetch at most once a day.[^pure] No guidance specific to DSpace or EPrints was found, and no measured effect of such design changes.[^site-design-absent] COAR's guidance says there is "no silver bullet".[^coar-dwb] The change asks nothing of bots, which fits the incentive finding.

**Risks.** Upstream projects move slowly. The effect is unmeasured, and disguised scrapers may still find the expensive paths.

**Carries over from the PoC.** The bulk channel and the collection index, as a reference for machine endpoints.

### D. Shared defence that spares research

**What.** A defence that a national operator such as SURF could run in front of Dutch repositories that cuts scraper load and lets research reusers through (combined with B).

**Gaps.** 1 and 8.

**Evidence for leverage.** Blocking AI crawlers cut Read the Docs' download bandwidth by 75%;[^rtd] eleven Dutch Pure portals already sit behind Cloudflare with its defaults.[^nl-observation] Small repositories lack the staff to tune defences.

**Risks.** SURF becomes a gatekeeper for the sector's open content. Cost is high and hard to reverse. Whether it is needed depends on A.

**Carries over from the PoC.** The edge kit and the nginx rules.

### E. Policy and standards

**What.** Take part where the rules are set: the Commission's list of opt-out protocols, the IETF aipref group, AARC guidelines for machine identities, COUNTER agent metrics, and a sector statement on AI reuse of open content.

**Gaps.** 4 and 7; it also prepares B (AARC).

**Evidence for leverage.** AI providers in the GPAI Code commit to robots.txt only and to a list of other protocols that the Commission has not published.[^gpai-1-3][^ec-consultation] COUNTER defines `Access_Method: Agent`, reported only when a report consumer asks for it.[^counter-ai] No AI statement from UKB, UNL or SURF was found.[^sector-absent] The cost is staff time; the lever is the law, not the bots' goodwill.

**Risks.** Slow, and the outcome is shared with publishers and CDNs that push their own aims.

**Carries over from the PoC.** The terms registry, as an example of a use split in machine-readable form.

### F. Collective give-back negotiation

**What.** The sector negotiates, as one party, a service tier for AI operators that rely on Dutch open content: feeds, support, uptime.

**Gaps.** 6, and 5 if the tier includes a bulk route.

**Evidence for leverage.** Five of nine named Wikimedia Enterprise partners are AI operators,[^register] and Wikimedia ties the tier to protecting its servers.[^wmf-2026] Dutch institutions already negotiate as a consortium with publishers.[^elsevier-nl][^oaf-sn] No AI company was found among SCOSS funders.[^scoss]

**Risks.** Operators pay for service, not for open content they can already crawl. Research organisations may mine under DSM Art. 3, and contracts cannot override that (Art. 7), so the deal may never charge for the right.[^dsm-directive] Needs evidence from A that AI operators cause the load.

**Carries over from the PoC.** The ledger and the give-back records.

### G. The current gateway

**What.** Terms registry with RSL output, bot check-in, a licence server with DPoP-bound tokens, a directory, a ledger, an edge kit and a bulk channel ([09](../gateway/09-target-architecture.md)).

**Gaps.** Aims at 1, 3, 4, 5 and 7 for bots that check in.

**Premises and evidence.**

1. *Declared bots cause much of the load.* Unknown for Dutch repositories.[^nl-absent] Elsewhere both readings have support.[^lwn-2026][^wmf-2026]
2. *A bulk route moves bots off the site.* No measured switch was found; Project Gutenberg still gets "a million requests" beside its bulk feeds.[^hellman][^dumps-absent]
3. *Bots will request licence tokens.* No crawler was found that calls a licence server, and no AI company is named as supporting RSL.[^rsl-home]

**Risks.** The licence server and DPoP address a step no crawler is known to take. Built further without evidence, G may serve bots that cause little load.

**Carries over.** Most of G is reusable: check-in and keys (B), the edge kit (B, D), the bulk channel and collection index (C), the terms registry (E), the ledger (F), Peil (A).

## Comparison

Judgements, not measurements. H, M, L as in the gap analysis.

| Direction | Harm | Incentive fit | Position | Left open by others | Cost | Depends on A |
|-----------|:----:|---------------|----------|---------------------|:----:|:------------:|
| A. Measure | H, indirectly | H: repository teams want figures | H | H | L | — |
| B. Research lane | M–H | H: both sides gain | H: SRAM | H | M | Partly |
| C. Platform defaults | H | H: asks nothing of bots | M | M | M | No |
| D. Shared defence | H | M | M | L: CDNs sell this | H | Yes |
| E. Policy | M | L for bots; lever is law | M | M | L | No |
| F. Negotiation | M | L–M | M | H | M | Yes |
| G. Current gateway | Unknown | L for crawlers | M | H | M (built) | Yes |

## A possible order

1. **A first.** It is cheap and its answer reorders the rest.
2. **B and E in parallel.** Neither depends on A's outcome to be useful, and both are cheap to start.
3. **C next,** working with the platform communities.
4. **D only if A shows small repositories cannot cope alone.**
5. **F after A,** and only if AI operators turn out to cause much of the load.
6. **G stays a testbed.** No further licence-server features until a bot is seen to use one.

This order is a proposal, not a decision.

## What would change the ranking

- **Declared AI crawlers cause most load:** G's bulk route and F rise.
- **Disguised or residential-proxy traffic dominates:** C and D rise; G falls.
- **Research crawlers are rare at Dutch repositories:** B falls.
- **The Commission names a protocol with a use split:** E moves from advocacy to implementation.

## Constraints for any direction

### What the law asks

From the [legal context](../research/context/README.md). Questions that need a lawyer are in [open legal questions](../research/context/open-legal-questions.md).

1. **Never charge for the right.** Research organisations under DSM Art. 3 may mine what they can lawfully access; contracts cannot override that (Art. 7).[^dsm-directive] Conditions attach to a service, not to the right.
2. **Record the claimed legal basis; do not decide it.** No registry a machine can check says who counts as a research organisation (Art. 2(1)).[^dsm-directive]
3. **Publish reservations a court would accept.** Courts in Amsterdam and Hamburg did not accept the reservations before them as sufficient machine-readable reservations.[^howardshome][^case-law]
4. **Keep readers of signals pluggable.** The Commission's list of protocols has not appeared.[^ec-consultation]
5. **Do not apply "no AI" clauses or Art. 4 reservations to Art. 3 users by default.** This is a policy choice for the working group ([11](../gateway/11-open-questions-risks-and-decisions.md#legal-questions)).
6. **Say what clearance covers:** at most the act of mining; not outputs, not data protection.
7. **Treat personal data apart.** Copyright clearance does not cover it.[^edpb]

### What no direction may claim

1. That "no training" or "non-commercial only" is enforced once data leaves.
2. That attribution survives into a trained model.
3. That revoking a token makes a model forget.
4. That disguised bots are stopped.
5. That publishing signals makes bots follow them.
6. That give-back buys rights or better service.
7. That a checked-in domain is a verified organisation.

These follow from [after the download](../research/solutions/technical/after-the-download/README.md#analysis) and the [gap analysis](../research/gap-analysis.md).

[^coar-survey]: [Open repositories are being profoundly impacted by AI bots and other crawlers: results of a COAR survey](https://coar-repositories.org/news-updates/open-repositories-are-being-profoundly-impacted-by-ai-bots-and-other-crawlers-results-of-a-coar-survey/). Study. Checked 2026-10-22.
[^nieman-ia]: [More than 340 local news outlets are limiting the Internet Archive's access (Nieman Lab, 20 May 2026)](https://www.niemanlab.org/2026/05/more-than-340-local-news-outlets-are-limiting-the-internet-archives-access-to-their-journalism/). Secondary. Checked 2026-10-22.
[^mulvany]: [AI bot traffic: a real problem right now (Ian Mulvany, BMJ, 25 March 2025)](https://world.hey.com/ian.mulvany/ai-bot-traffic-a-real-problem-right-now-a6a513a3). Primary. Checked 2026-10-22.
[^cf-signed-agents]: [The age of agents: cryptographically recognizing agent traffic (Cloudflare, 28 August 2025)](https://blog.cloudflare.com/signed-agents/). Primary. Checked 2026-10-22.
[^rsl-home]: [rslstandard.org](https://rslstandard.org/): supporters are CDNs and publishers; no AI company named. Primary. Checked 2026-10-22. No crawler documentation naming RSL or a licence server was found; searched 2026-10-22. Recorded in [RSL licence server](../research/solutions/technical/access-passes/rsl-licence-server.md).
[^lwn-2026]: [An update on the scraper situation (LWN, 10 July 2026)](https://lwn.net/Articles/1081915/). Secondary. Checked 2026-10-22.
[^wmf-2026]: [The cost of "free": how Wikimedia Enterprise protects Wikipedia in the AI era (Wikimedia Foundation, 16 July 2026)](https://wikimediafoundation.org/news/2026/07/16/wikimedia-enterprise-protecting-wikipedia-ai/). Primary. Checked 2026-10-22.
[^nl-absent]: Not found. Searched 2026-10-22. Recorded in [blocking and throttling](../research/solutions/technical/blocking-and-throttling/README.md#analysis).
[^irus]: [How IRUS excludes robots and rogue usage (Jisc)](https://irus.jisc.ac.uk/r5/us/about/policies/robots/). Primary. Checked 2026-10-22.
[^edpb]: [EDPB Opinion 28/2024 on AI models (17 December 2024)](https://www.edpb.europa.eu/system/files/2024-12/edpb_opinion_202428_ai-models_en.pdf). Primary. Checked 2026-10-22.
[^sram]: [APIs and tokens, SURF IAM knowledge base](https://servicedesk.surf.nl/wiki/spaces/IAM/pages/74227815/APIs+and+tokens). Primary. Checked 2026-10-22. None of the token types listed registers a machine client.
[^aarc]: [AARC guidelines](https://aarc-community.org/guidelines/). Primary. No guideline on non-human identities found. Searched 2026-10-22.
[^delpher-robots]: [delpher.nl/robots.txt](https://www.delpher.nl/robots.txt). Observation. Checked 2026-10-03.
[^dans-probe]: Probes of DANS Data Stations, 2026-10-03: a browser user agent got the Anubis challenge, an honest bot user agent did not. A few requests, not a test. Observation. Recorded in [proof-of-work challenges](../research/solutions/technical/blocking-and-throttling/proof-of-work-challenges.md).
[^wikimedia-crawlers]: [How crawlers impact the operations of the Wikimedia projects (Wikimedia Diff, 1 April 2025)](https://diff.wikimedia.org/2025/04/01/how-crawlers-impact-the-operations-of-the-wikimedia-projects/). Primary. Checked 2026-10-22.
[^hellman]: [AI bots are destroying Open Access (Go To Hellman, 21 March 2025)](https://go-to-hellman.blogspot.com/2025/03/ai-bots-are-destroying-open-access.html?m=1). Secondary. Checked 2026-10-22.
[^pure]: [AI bots and the Pure Portal (Pure Help Center)](https://helpcenter.pure.elsevier.com/en_US/what-is-shown-on-the-portal/ai-bots-and-the-pure-portal). Primary. Checked 2026-10-22.
[^site-design-absent]: Not found. Searched 2026-10-22. Recorded in [site design](../research/solutions/technical/blocking-and-throttling/site-design.md).
[^coar-dwb]: [COAR, Dealing with Bots](https://dealing-with-bots.coar-repositories.org/). Primary. Checked 2026-10-22.
[^rtd]: [AI crawlers need to be more respectful (Read the Docs, July 2024)](https://about.readthedocs.com/blog/2024/07/ai-crawlers-abuse/). Primary. Checked 2026-10-22.
[^nl-observation]: Response headers of eleven Pure portals, 2026-10-03. Observation. Recorded in [the Netherlands](../research/landscape/netherlands.md#publications-cris-portals-and-repositories).
[^gpai-1-3]: [GPAI Code of Practice, copyright chapter, Measure 1.3](https://ec.europa.eu/newsroom/dae/redirection/document/118115). Primary. Checked 2026-10-06.
[^ec-consultation]: [Commission consultation on protocols for reserving rights from text and data mining](https://digital-strategy.ec.europa.eu/en/consultations/commission-launches-consultation-protocols-reserving-rights-text-and-data-mining-under-ai-act-and). Primary. Checked 2026-10-22. Ran 1 December 2025 to 23 January 2026; no published list found.
[^counter-ai]: [Best practice on AI usage (COUNTER Metrics)](https://www.countermetrics.org/code-of-practice/best-practice/bp-ai/). Primary. Checked 2026-10-22.
[^sector-absent]: Not found. Searched 2026-10-22. Recorded in [sector positions](../research/solutions/rules-and-norms/sector-positions/README.md).
[^register]: [Wikimedia's 25th birthday gift (The Register, 16 January 2026)](https://www.theregister.com/2026/01/16/wikimedia_25_ai_partner_access/). Secondary. Checked 2026-10-22.
[^elsevier-nl]: [Agreement between the Netherlands and Elsevier](https://www.elsevier.com/open-access/agreements/ukb-surf). Primary. Checked 2026-10-22.
[^oaf-sn]: [Agreement registry: Springer Nature, UKB/SURF (OA Forward)](https://oaforward.org/community-resources/agreement-registry/sn2024ukb/). Secondary. Checked 2026-10-22.
[^scoss]: [SCOSS current funding calls](https://scoss.org/how-it-works/current-funding-calls/). Primary. Checked 2026-10-22. No AI company named among funders.
[^dsm-directive]: [Directive (EU) 2019/790, Art. 2(1), 3, 4 and 7 (EUR-Lex)](https://eur-lex.europa.eu/legal-content/EN-FR/TXT/?uri=CELEX:32019L0790). Primary. Checked 2026-10-02.
[^howardshome]: [Rechtbank Amsterdam, ECLI:NL:RBAMS:2024:6563 (HowardsHome)](https://data.rechtspraak.nl/uitspraken/content?id=ECLI:NL:RBAMS:2024:6563), para. 4.33. Primary. Checked 2026-10-22.
[^case-law]: [OLG Hamburg, 10 December 2025, 5 U 104/24 (Kneschke v LAION), reported by Bird & Bird](https://www.twobirds.com/en/insights/2025/germany/higher-regional-court-hamburg-confirms-ai-training-was-permitted-(kneschke-v,-d-,-laion)). Secondary. Checked 2026-10-02. Summary in [case law](../research/context/case-law.md).
[^dumps-absent]: Not found. Searched 2026-10-22. Recorded in [bulk downloads](../research/solutions/technical/bulk-downloads/README.md#analysis).
