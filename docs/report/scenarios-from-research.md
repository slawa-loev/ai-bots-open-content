# Scenarios inferred from the research

Date written: 2026-12-07

Where the Dutch open-access landscape could end up as AI bots press on it, inferred from [docs/research/](../research/) alone. It was written **before reading** [the report](report.md) or [directions](directions.md), so it can be used to review the working group's directions without being shaped by them.

Sources read: [problems](../research/problems.md), [gap analysis](../research/gap-analysis.md), [stakeholders](../research/stakeholders.md), [the Netherlands](../research/landscape/netherlands.md), [integrated offerings](../research/landscape/integrated-offerings.md) and the [legal context](../research/context/README.md). Facts come from those files, or from web sources checked on 2026-12-07 and cited as footnotes. The scenarios, ratings and critique are judgements.

## Dimensions

Five dimensions on which outcomes differ:

1. **What the edge lets through, for people and for machines separately.** The edge is the part of a website that answers requests first, often a CDN. For each group it can be open, filtered by behaviour (proof of work, rate limits), gated by identity or terms, or closed (allow-list only). The two need not match. Today's web is open to all and blocks bad bots as the exception; the opposite default, open to people and closed to machines unless admitted, would be the bigger change.
2. **Who sets the rules at the edge:** each host, the sector (SURF, UKB, COAR), a vendor (Cloudflare, Elsevier) or the law.
3. **What tells wanted from unwanted traffic:** nothing, behaviour, declared identity, or a verified organisation plus purpose (DSM Art. 3 research versus Art. 4 general mining; see [EU copyright and TDM](../research/context/eu-copyright-tdm.md)).
4. **What comes back:** nothing, attribution and figures, recovered cost, or money.
5. **Which route content takes:** the website only, bulk channels, or curated supply to chosen model builders (as the KB does with GPT-NL).

Two uncertainties decide most of the outcome. The research says neither is answered:

- **Who causes the load: declared crawlers or undeclared scrapers** ([gap analysis, gap 2](../research/gap-analysis.md#the-gaps)). LWN finds declared bots mostly identifiable; Wikimedia reports scrapers on residential proxies.
- **Whether a lever makes bots cooperate.** The research finds three levers: a CDN default, a law with a penalty, and a deal with money in it. It found no measurement of any bot following an opt-out other than robots.txt, and no crawler that calls an RSL licence server ([gap analysis, short version](../research/gap-analysis.md#the-short-version)).

## Lens: three kinds of openness

Open access used to treat three things as one, because serving a reader was cheap:

- *Rights*: what you may do with the content. The licence sets them.
- *Availability*: whether you can get the content somewhere: this host, a mirror or a bulk channel.
- *Service*: whether this host's server answers you, how fast, and who pays for it.

They are independent of each other: CC BY content can be offline, and in-copyright content can be served to anyone. Bots strain the service, because they make servers answer far more requests. A measure that changes only service leaves the content open; one that changes availability or rights changes what open access means. Wikimedia shows the first kind: free content and free dumps, plus a paid tier for heavy machine use ([Wikimedia Enterprise](../research/solutions/agreements/give-back-schemes/wikimedia-enterprise.md)). After the scenarios, a table shows [which kind each one changes](#what-each-scenario-changes).

## Four core scenarios

Crossing "does the sector coordinate" with "do bots cooperate" gives four end states:

| | **Bots do not cooperate** (scrapers dominate, no lever) | **Bots cooperate** (a lever makes it pay) |
|---|---|---|
| **No sector coordination** | 1. Fortress by default | 2. Outside lever: vendor (2a) or law (2b) |
| **The sector coordinates** | 4. Shared defence | 3. Sector front door |

### 1. Fortress by default {#fortress}

Each host hardens on its own: proof of work, deny by default, allow-lists for Google and Bing. The licence still allows reuse, but bots can no longer get the content. The landscape is already moving this way: DataverseNL denies by default, Delpher and DBNL run an allow-list, SURFsharekit's robots.txt says `Disallow: /` ([the Netherlands](../research/landscape/netherlands.md)).

Its costs are easy to miss. Research crawlers and archives are [caught in the net](../research/problems.md#caught-in-the-net). Google decides in practice who gets in, because allow-lists admit its crawler and few others. And usage statistics do not count the pages that AI agents fetch for people. It needs no decision, so it is the outcome unless someone chooses otherwise. It is a weak, uncoordinated form of "open to humans, closed to machines".

### 2. Outside lever

A single host cannot make bots cooperate: no crawler checks in or pays for one small repository's terms. So without sector coordination, cooperation comes only from a party outside the sector that has one of the three levers. Two such parties exist, and they differ in who has the power.

#### 2a. Vendor-run market {#vendor-market}

Cloudflare and Elsevier set the rules through defaults: verified bots, Content Signals, pay per crawl. Eleven university Pure portals follow whatever Elsevier configures; today they send `tdm-reservation: 0` ([the Netherlands](../research/landscape/netherlands.md#what-this-means-for-gating)). Commercial publishers take the money. Open-access hosts get almost none: no AI company was found paying through pay per crawl or TollBit ([integrated offerings](../research/landscape/integrated-offerings.md)). The sector loses control without having decided anything.

This lever already works at scale: Cloudflare writes Content Signals into more than 3.8 million domains by default ([gap analysis](../research/gap-analysis.md#do-they-just-exist-or-are-they-used)).

For the Dutch Pure portals it is already the case. Elsevier's help page says "Only Cloudflare-verified bots can access the Portal", and that TDMRep "is a vendor-only setting": a library has to ask support to change it.[^pure-ai-bots] Money has begun to move through a collective too: Yahoo is the first licensee of the RSL Collective, which is being renamed the Internet Licensing Collective, at an undisclosed fee.[^digiday-ilc] No such money goes to open-access hosts.

#### 2b. Law-driven {#law}

The CJEU rules in C-250/25, the Commission publishes its list of recognised opt-out protocols, and AI Act enforcement bites ([case law](../research/context/case-law.md), [AI Act](../research/context/ai-act.md)). Each host then publishes a recognised opt-out, and the law does the enforcing. The rules are public rather than a vendor's.

This lever is not yet shown to work. On 2026-12-07:

- The Commission had not published its list; its FAQ says the list follows stakeholder workshops, with no date.[^ec-optout-faq]
- No copyright enforcement under the AI Act was found. The AI Office's first requests for information (August 2026) were reported to ask about documentation and Code of Practice adherence, not copyright.[^iapp-rfi]
- C-250/25 had no judgment. Advocate General Szpunar's Opinion is dated 3 November 2026.[^curia-c250-25] Secondary coverage reports that he advised the training questions are inadmissible, and remarked that training is as a general rule allowed under the TDM exception, subject to the opt-out.[^ipkat-like] The Opinion itself was not read. And a reservation carries weight only for content whose rights the host has (see the first point under [cross-cutting points](#points-that-cut-across-the-scenarios)).

### 3. Sector front door {#front-door}

SURF, UKB or COAR run shared identity for research crawlers, machine-readable terms that differ by use, bulk channels and measurement. Load moves to the bulk routes, and researchers who mine content for research under Art. 3 of the EU copyright directive get a separate way in.

This works only if declared crawlers cause most of the load and a lever rewards them for checking in. The research has no evidence for either: no crawler calls an RSL licence server, and no switch from crawling to a dump has been measured ([gap analysis, gap 5](../research/gap-analysis.md#the-gaps)). Admission can test only behaviour at the edge, such as request rate, robots.txt and use of the bulk route. What a bot does with content after the download cannot be tested: tests of whether a document was used in training do barely better than chance ([problems](../research/problems.md#getting-rules-followed)).
### 4. Shared defence {#shared-defence}

The sector shares the defences that work whether bots cooperate or not: shared bot lists, a shared edge kit, shared measurement ([Peil](../peil/README.md)), and a way in for research made by allow-listing known institutional harvesters rather than through a token protocol. Bulk mirrors serve known partners (OpenAIRE, CORE, GPT-NL). Terms are published so that they are on record legally, without expecting bots to follow them.

Of the four, it rests on the fewest assumptions that are not yet shown to be right.

## Two end states outside the grid

### 5. Selective supply {#selective-supply}

The open web closes, and content goes by agreement to chosen public-interest builders, as the KB already does with GPT-NL ([stakeholders](../research/stakeholders.md#libraries-archives-and-museums)). Who gets the content depends on who asks, whatever they use it for. The risk is that "open access" comes to mean "access for approved parties", which conflicts with CC BY and with FAIR.

### 6. Absorb the cost and stay open {#absorb}

AI is treated as another reader. Hosts add caching, static rendering and capacity; funders pay for it. The research does not frame this as an option, but its own numbers ask for a costing: Read the Docs put abusive crawler traffic at about $1,500 a month ([problems, cost](../research/problems.md#cost)). The evidence of harm is mostly incident reports, not ongoing cost figures. A web search on 2026-12-07 found no research repository that has published what crawler traffic costs it (searched for Zenodo, arXiv, OAPEN, DOAB, Dataverse and DSpace sites, and for results of COAR's Dealing with Bots pilot). DOAJ reports traffic up 419% in the second half of 2025 over a year earlier, and says its fixes "increased our server spend significantly", without an amount.[^doaj-2026] This scenario should be priced before it is dismissed, and the first step is asking hosts for their bills.

## What each scenario changes

| Scenario | Openness changed | Comment |
|---|---|---|
| [1. Fortress](#fortress) | Service, availability | Service for bots. Bots with no other route lose availability too. |
| [2a. Vendor-run market](#vendor-market) | Service, rights | The vendor sets service, and rights statements too (the Pure TDMRep header and footer). |
| [2b. Law-driven](#law) | Rights | Opt-outs the law recognises. |
| [3. Sector front door](#front-door) | Service, rights | Service through a separate way in for bots, plus terms per use. |
| [4. Shared defence](#shared-defence) | Service | Rights and availability stay as they are. |
| [5. Selective supply](#selective-supply) | Rights, availability | Rights set by the agreements. Availability is lost for everyone outside them. |
| [6. Absorb the cost](#absorb) | None | Service capacity goes up; nothing is taken away. |

The UKB working group's GPT-NL advice (see [signs](#signs-that-tell-the-scenarios-apart)) changes rights and availability: rights reserved in the terms of use, and theses possibly taken offline.

## Points that cut across the scenarios

- **For CC BY content the host controls access, not use.** An open licence already permits text and data mining, and a robots.txt line cannot take that back. Authors Alliance says CC licences "are not designed to limit or restrict AI training" ([stakeholders](../research/stakeholders.md#authors-and-data-subjects)). So scenarios built on terms that differ by use (2a, 2b, 3) have less effect on open publications than on in-copyright heritage. This is reasoning, supported by the sources.
- **Convergence is unlikely; divergence by content type is likely.** Publications in Pure are behind Elsevier's edge and are moving towards scenario 2. Research data at DANS and 4TU is reachable by the sector, so scenarios 4 or 3 can happen there. Heritage at the KB is already scenario 5. One national scenario would hide this.
- **A sector operator is a gatekeeper too.** Scenarios 3 and 4 move control from Cloudflare to SURF. The governance and neutrality questions apply to SURF as well ([open legal questions](../research/context/open-legal-questions.md), question 7, on data-intermediary status).
- **A login for people, with a separate route for bots.** One way to keep bots off a website is to ask people to show a credential, such as an institutional login or, in future, a digital proof that they are a person, and to give bots a route of their own, such as a bulk download or an API. Scenarios 1, 3 and 4 could each use it. Of the three kinds of openness, it changes only service, so the content stays open access as long as the licence stays open, machines still have a route to the content, and most readers never see a login. Two statements of what open access means point the same way. The Budapest Open Access Initiative includes use by machines and allows no technical barriers beyond access to the internet.[^boai] Plan S, the open-access plan of a group of research funders, strongly recommends that repositories keep access free of barriers for most users.[^plan-s-advice] So a login asked only of heavy or bulk users fits open access, and a login asked of every reader does not. Which credentials could prove someone is a person, and what limits each has, is in [personhood credentials](../research/solutions/technical/bot-verification/personhood-credentials.md).

## Questions for reviewing the working group's directions

1. Is the default path (fortress) one of the directions, with its costs spelled out?
2. Is "stay open and absorb the cost" treated as a real option?
3. Does each direction that needs bots to cooperate say which lever it needs and the evidence that the lever works?
4. Do the directions separate access control from use control, given that most content is CC BY?
5. Do they deal with Elsevier controlling the portal edge for 11 universities?
6. Do they treat each type of content separately: publications, research data, heritage?
7. Do they say how the ranking changes with what Peil finds about who causes the load?
8. Do they show who becomes the gatekeeper in each direction, SURF included?
9. Does the gateway PoC get the benefit of the doubt in any direction because it has already been built?
10. Do the directions treat humans and machines separately at the edge, and say which kind of openness (rights, availability, service) each one changes?

## Signs that tell the scenarios apart

State as checked on 2026-12-07.

| Sign | Points to | State |
|------|-----------|-------|
| Share of load from declared versus undeclared bots | 3 if declared, 1 or 4 if undeclared | No measurement for repositories or libraries found by 2026-12-07; the research's own sources disagree ([gap 2](../research/gap-analysis.md#the-gaps)). Peil can answer it per host. |
| A crawler calling an RSL or token endpoint | 3 | None found ([gap analysis](../research/gap-analysis.md#the-short-version)) |
| AI money paid to open-access hosts | 2a, 3 | Yahoo pays the Internet Licensing Collective;[^digiday-ilc] no open-access host found among recipients |
| Elsevier changing the Pure bot or TDMRep settings | 2a | Settings are vendor-only; only Cloudflare-verified bots pass[^pure-ai-bots] |
| A Dutch sector statement on AI crawlers | 3, 4 | None from UKB, Universiteiten van Nederland or SURF found by 2026-12-07 (searched in English and Dutch). UKB's copyright working group advised on GPT-NL (16 December 2025): no permission except for public-domain content, rights reserved in the terms of use, and for theses one option is taking them offline. That leans to 5 and 1, and is silent on crawlers; whether the plenary adopted it is not stated.[^ukb-gptnl] |
| SRAM adding machine clients | 3, 4 | No announcement found by 2026-12-07; the SRAM tokens documented (TU Delft) are personal |
| Commission list of opt-out protocols; AI Act copyright enforcement | 2b | Neither yet[^ec-optout-faq][^iapp-rfi] |
| C-250/25 judgment | 2b | Advocate General's Opinion only (3 November 2026)[^curia-c250-25] |
| An anonymous "is a person" credential in the wallets | Personhood gate | Not offered; the Dutch wallet has no launch date[^nl-wallet] |
| Hosts publishing what crawlers cost them | 6 | Not found by 2026-12-07 |
| An anonymous "is a person" credential, for example in the EU wallets | 1, 3, 4 (a strict gate becomes possible) | None found by 2026-12-07; 2028 at the earliest ([personhood credentials](../research/solutions/technical/bot-verification/personhood-credentials.md)) |

[^pure-ai-bots]: [AI bots and the Pure Portal (Elsevier Pure help, 19 October 2026)](https://pure.helpjuice.com/what-is-shown-on-the-portal/ai-bots-and-the-pure-portal). Primary. Checked 2026-12-07. The page also says Cloudflare lets human traffic pass.
[^digiday-ilc]: [Yahoo becomes first licensee of Spotify-like collective AI content licensing model (Digiday, 12 November 2026)](https://digiday.com/media/yahoo-becomes-first-licensee-of-spotify-like-collective-ai-content-licensing-model/). Secondary. Checked 2026-12-07.
[^ec-optout-faq]: [Stakeholder consultation on AI and copyright compliance, FAQ (European Commission)](https://digital-strategy.ec.europa.eu/en/faqs/stakeholder-consultation-ai-and-copyright-compliance). Primary. Checked 2026-12-07; page last updated 1 December 2025.
[^iapp-rfi]: [Takeaways for GPAI providers from the AI Office's first requests for information (IAPP, 2 December 2026)](https://iapp.org/news/a/takeaways-for-gpai-providers-from-the-ai-office-s-first-requests-for-information). Secondary. Checked 2026-12-07 by a research agent; not opened here.
[^curia-c250-25]: [Curia, Opinion of Advocate General Szpunar in C-250/25, 3 Nov 2026](https://curia.europa.eu/site/jcms/p1_1000088866/en/). Primary. Checked 2026-12-07; no judgment listed.
[^ipkat-like]: [AG Szpunar's Opinion in Like Company (IPKat, November 2026)](https://ipkitten.blogspot.com/2026/11/ag-szpunars-opinion-in-like-company-is.html). Secondary. Checked 2026-12-07 by a research agent; not opened here.
[^doaj-2026]: [Open access vs open excess: DOAJ and AI scraper bots (DOAJ blog, 26 January 2026)](https://blog.doaj.org/2026/01/26/open-access-vs-open-excess-doaj-and-ai-scraper-bots). Primary. Checked 2026-12-07.
[^nl-wallet]: [ID wallet (NL Digital Government, updated 5 November 2026)](https://www.nldigitalgovernment.nl/overview/identity/id-wallet/). Primary. Checked 2026-12-07 by a research agent; not opened here.
[^boai]: [Read the Budapest Open Access Initiative](https://www.budapestopenaccessinitiative.org/read/). Primary. Checked 2026-12-07.
[^plan-s-advice]: [Plan S practical advice (cOAlition S)](https://www.coalition-s.org/plan-s-practical-advice/). Primary. Checked 2026-12-07; row "Open API" under "Strongly recommended additional criteria".
[^ukb-gptnl]: [UKB scenarios inzake GPT-NL, deel 2 (UKB Werkgroep Auteursrecht, 16 December 2025)](https://ukb.nl/wp-content/uploads/2026/02/UKB-scenarios-inzake-GPT-NL-deel-2-publieksversie.pdf). Primary. Checked 2026-12-07 (pp. 5–6 and 11); read via a text extract.
