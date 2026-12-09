# Outcomes inferred from the research

Date written: 2026-12-07

An **outcome** is a situation the Dutch open-access landscape could be in as AI bots make its servers answer far more requests. This document infers the outcomes from [docs/research/](../research/) alone.

Sources read: [problems](../research/problems.md), [gap analysis](../research/gap-analysis.md), [stakeholders](../research/stakeholders.md), [the Netherlands](../research/landscape/netherlands.md), [integrated offerings](../research/landscape/integrated-offerings.md) and the [legal context](../research/context/README.md). Facts come from those files, or from web sources checked on 2026-12-07 and cited as footnotes. The outcomes and ratings are judgements.

## Dimensions

Five dimensions on which outcomes differ:

1. **What the servers in front of the site let through, for people and for machines separately.** These are the servers that answer requests first, often a CDN (a content delivery network, a service such as Cloudflare that stands in front of a website). For each group they can be open, filtered by behaviour (proof of work, which makes a visitor's computer solve a task before the page loads, and rate limits), gated by identity or terms, or closed (allow-list only). The two groups need not be treated alike. Today's web is open to all and blocks bad bots as the exception. The opposite default, open to people and closed to machines unless admitted, would be the bigger change.
2. **Who sets the rules at those servers:** each host, the sector (SURF, COAR (Confederation of Open Access Repositories) or UKB, the partnership of the 13 Dutch university libraries and the KB, the national library), a vendor (Cloudflare, Elsevier) or the law.
3. **What tells wanted from unwanted traffic:** nothing, behaviour, declared identity, or a verified organisation plus purpose (Art. 3 of the EU copyright directive on research mining versus Art. 4 on general mining; see [EU copyright and TDM](../research/context/eu-copyright-tdm.md)).
4. **What comes back:** nothing, attribution and figures, recovered cost, or money.
5. **Which route content takes:** the website only, bulk routes, or curated supply to chosen model builders (as the KB does with GPT-NL, a Dutch language model; [stakeholders](../research/stakeholders.md#libraries-archives-and-museums)).

Two questions largely decide which outcome follows. The research answers neither:

- **Which bots carry a large share of the load: declared crawlers, undeclared scrapers or both** ([gap analysis, gap 2](../research/gap-analysis.md#the-gaps)). LWN finds declared bots mostly identifiable, but Wikimedia reports scrapers on residential proxies. Load from different bots adds up, so both can carry a large share at the same repository.
- **Whether an incentive makes bots cooperate.** An incentive is something outside the repository that rewards bots for following its terms or makes ignoring them costly. The research finds three: a CDN default, a law with a penalty, and a deal with money in it. The research found no measurement of any bot following an opt-out other than robots.txt, and no crawler that calls an RSL (Really Simple Licensing) licence server (searched 2026-10-22; [gap analysis, short version](../research/gap-analysis.md#the-short-version)).

## Lens: three kinds of openness

The outcomes differ in which of three kinds of openness they change: rights, availability or service. [Three kinds of content openness](report.md#three-kinds-of-content-openness) in the report defines them. [Table 2](#table-2), after the outcomes, shows which kind each outcome changes.

## Five outcomes in the grid

Crossing "does the sector coordinate" with "do bots cooperate" gives four outcomes.

Table 1. Four core outcomes
{: #table-1 }

| | **Bots do not cooperate** (scrapers dominate, no incentive) | **Bots cooperate** (an incentive makes it pay) |
|---|---|---|
| **No sector coordination** | Fortress | Outside incentive: Vendor Rules or Legal Rules |
| **The sector coordinates** | Shared Defence | Sector Front Door |

### Fortress {#fortress}

In the Fortress outcome, each repository adds defences on its own: proof of work, deny by default, and allow-lists for Google and Bing. The licence still allows reuse, but bots can no longer get the content. Several Dutch repositories already run such defences ([the Netherlands](../research/landscape/netherlands.md)).

The outcome has costs. Research crawlers and archives are [blocked along with other bots](../research/problems.md#caught-in-the-net). Google decides in practice who gets in, because allow-lists admit its crawler and few others ([the Netherlands](../research/landscape/netherlands.md#research-data)). Usage statistics also do not count the pages that AI agents fetch for people ([losing sight](../research/problems.md#losing-sight)).

Fortress needs no decision. In the report's table, the No Decision scenario leads to the Fortress outcome in three of the four columns ([where each scenario leads](report.md#where-each-scenario-leads)). In the fourth, where an incentive makes polite bots follow terms, it leads to the Vendor Rules outcome, or to the Legal Rules outcome once the law is enforced. Where bots disguise themselves and an incentive exists, Fortress runs under Vendor Rules wherever a vendor runs the servers in front of the site. It is a weak, uncoordinated form of the default described under the first dimension: open to people and closed to machines.

### Outside incentive

A single repository cannot make bots cooperate, because no crawler registers or pays for one small repository's terms. So without sector coordination, cooperation comes only from a party outside the sector that controls one of the three incentives. Two such parties exist. They differ in who has the power.

#### Vendor Rules {#vendor-rules}

Cloudflare, a web infrastructure company, and Elsevier set the rules through defaults: verified bots, Content Signals (a line in robots.txt that states for which uses the content may be taken) and pay per crawl (which charges AI crawlers per request) ([integrated offerings](../research/landscape/integrated-offerings.md#cloudflare)). The Pure Portals of eleven universities, the research portals Elsevier runs for them, follow whatever Elsevier configures ([the Netherlands](../research/landscape/netherlands.md#what-this-means-for-gating)). Commercial publishers receive payments through these defaults. No AI company was found paying open-access repositories through pay per crawl or TollBit (a company that meters AI use and pays publishers) (searched 2026-10-22; [integrated offerings](../research/landscape/integrated-offerings.md), [stakeholders](../research/stakeholders.md)). The sector has made no decision about this, and the vendors' defaults set the rules for the repositories behind them.

This incentive already operates at scale, because Cloudflare writes Content Signals into more than 3.8 million domains by default ([gap analysis](../research/gap-analysis.md#do-they-just-exist-or-are-they-used)).

For the Dutch Pure Portals, the vendor's rules already apply ([the Netherlands](../research/landscape/netherlands.md#what-this-means-for-gating)). Money has also begun to move through a collective. Yahoo is the first licensee of the RSL Collective. The collective is being renamed the Internet Licensing Collective. The fee is undisclosed.[^digiday-ilc] By 2026-12-07 no open-access repository was found receiving such money.

#### Legal Rules {#legal-rules}

The outcome needs three events: the CJEU (the Court of Justice of the European Union) rules in C-250/25, the Commission publishes its list of recognised opt-out protocols, and the AI Act's copyright duties are enforced ([case law](../research/context/case-law.md), [AI Act](../research/context/ai-act.md)). Each repository then publishes an opt-out that the law recognises, and the law does the enforcing. The rules are public, so no vendor sets them.

This incentive is not yet shown to work. On 2026-12-07:

- The Commission had not published its list. Its FAQ says the list follows stakeholder workshops and gives no date.[^ec-optout-faq]
- No copyright enforcement under the AI Act was found. The AI Office's first requests for information (August 2026) were reported to ask about documentation and adherence to the Code of Practice, and not about copyright.[^iapp-rfi]
- C-250/25 had no judgment. Advocate General Szpunar's Opinion is dated 3 November 2026.[^curia-c250-25] Secondary coverage reports that he advised that the questions about training are inadmissible. It also reports that he remarked that training is as a general rule allowed under the TDM exception, subject to the opt-out.[^ipkat-like] The Opinion itself was not read. A reservation also has effect only for content whose rights the repository has (see the first point under [cross-cutting points](#points-that-cut-across-the-outcomes)).

### Sector Front Door {#sector-front-door}

In the Sector Front Door outcome, a sector organisation such as SURF, UKB or COAR runs shared identity for research crawlers, machine-readable terms that allow some uses and refuse others, bulk routes and measurement. Load moves to the bulk routes, and researchers who mine content for research under Art. 3 of the EU copyright directive get a separate way in.

This works only if declared crawlers carry most of the load and an incentive rewards them for registering. The research has no evidence that either condition is met: no crawler calls an RSL licence server ([gap analysis, short version](../research/gap-analysis.md#the-short-version)), and no switch from crawling to a dump has been measured (both searched 2026-10-22; [gap 5](../research/gap-analysis.md#the-gaps)). Admission can test only behaviour, such as request rate, robots.txt and use of the bulk route, as seen at the servers in front of the site. What a bot does with content after the download cannot be tested, because tests of whether a document was used in training do barely better than chance ([problems](../research/problems.md#getting-rules-followed)).

### Shared Defence {#shared-defence}

In the Shared Defence outcome, the sector shares the defences that work whether bots cooperate or not. These are shared bot lists, a shared configuration for the servers in front of the sites and shared measurement ([Peil](../peil/README.md), a tool that repositories run on their access logs). Research gets a way in by allow-listing known institutional harvesters, without a token protocol. Bulk mirrors serve known partners (OpenAIRE, CORE, GPT-NL). Terms are published so that the sector has a legal record of them, without expecting bots to follow them.

Of the five outcomes in the grid, Shared Defence rests on the fewest assumptions that are not yet shown to be right.

## Two outcomes outside the grid

### Selective Supply {#selective-supply}

The open web closes, and content goes by agreement to chosen public-interest builders, as the KB already does with GPT-NL, a Dutch language model ([stakeholders](../research/stakeholders.md#libraries-archives-and-museums)). Access depends on who asks, and the use does not matter. The risk is that "open access" comes to mean "access for approved parties". That meaning conflicts with CC BY and with FAIR (the principles that data should be findable, accessible, interoperable and reusable).

### Open at Own Cost {#open-at-own-cost}

AI is treated as another reader. Repositories add caching, static rendering and capacity, and funders pay for these. The research does not present this as an option. Its own numbers call for a costing, though: Read the Docs put abusive crawler traffic at about $1,500 a month ([problems, cost](../research/problems.md#cost)). The evidence of harm consists mostly of incident reports, with few ongoing cost figures. A web search on 2026-12-07 found no research repository that has published what crawler traffic costs it (searched for Zenodo, arXiv, OAPEN, DOAB, Dataverse and DSpace sites, and for results of COAR's Dealing with Bots pilot; [cost](../research/problems.md#cost)). This outcome should be priced before it is dismissed. The first step is to ask repositories for their bills.

## What each outcome changes

Table 2. What each outcome changes
{: #table-2 }

| Outcome | Openness changed | Who sets the rules | Cost and who pays | Who gets caught ([P3](report.md#4-what-the-scenarios-rely-on)) | Comment |
|---|---|---|---|---|---|
| [Fortress](#fortress) | Service, availability | Each repository, in practice the platform's defaults; Google becomes the de facto gatekeeper through allow-lists | Each repository pays for its own defences | Research harvesters, archives, and people who fail a challenge (about 12 a week at Duke; [caught in the net](../research/problems.md#caught-in-the-net)) | Changes service for bots, and availability for bots with no other route. |
| [Vendor Rules](#vendor-rules) | Service, rights | The vendor: Elsevier for the Pure Portals, Cloudflare at the servers it runs in front of sites | Part of the vendor contract. Commercial publishers receive payments. By 2026-12-07 no open-access repository was found receiving any | Any bot the vendor has not verified | The vendor sets service, and rights statements too (the Pure TDMRep (W3C TDM Reservation Protocol) header and footer). |
| [Legal Rules](#legal-rules) | Rights | The law (the Commission's list, the CJEU) | Each repository publishes a recognised opt-out | Few at the website itself. The [AI Act's duties](../research/context/ai-act.md) cover only providers of general-purpose AI models, so other scrapers are not covered | Opt-outs the law recognises. |
| [Sector Front Door](#sector-front-door) | Service, rights | A sector organisation: SURF, UKB or COAR | The sector runs the shared way in | Bots that do not register, and so meet the website's own defences | Service through a separate way in for bots, plus terms per use. |
| [Shared Defence](#shared-defence) | Service | The sector pools bot lists, a configuration for the servers in front of the sites, and measurement; a sector organisation would run them | Shared by the repositories | Fewer: known harvesters are allow-listed, unknown research crawlers can still be caught | Rights and availability stay as they are. |
| [Selective Supply](#selective-supply) | Rights, availability | Whoever signs the agreements or runs the login: SURF (SURFconext) under the Federation Login scenario, the KB for GPT-NL | The protected environment and the agreements | Readers who cannot log in through the federation, and every bot outside an agreement | Rights set by the agreements. Availability is lost for everyone outside them. |
| [Open at Own Cost](#open-at-own-cost) | None | Each repository, as now | The repository or its funder pays for capacity; the amount is unknown | Nobody | Service capacity goes up. Nothing is removed. |

The UKB working group's GPT-NL advice (see [signs](#signs-that-tell-the-outcomes-apart)) changes rights and availability: rights reserved in the terms of use, and theses possibly taken offline.

## Points that cut across the outcomes

- **For CC BY content, a repository can control access but not use.** So the outcomes built on [terms per use](report.md#terms-per-use) (Vendor Rules, Legal Rules, Sector Front Door) have less effect on open publications than on in-copyright heritage. The evidence is in assumption P9 of [What the scenarios rely on](report.md#4-what-the-scenarios-rely-on).
- **The outcome will probably differ by content type.** Each repository knows what kind of content it keeps and who has the rights to it, and these two facts decide which outcome applies. For publications in Pure, the Pure Portals of eleven universities are behind servers that Elsevier runs ([the Netherlands](../research/landscape/netherlands.md#what-this-means-for-gating)), so the No Decision scenario has already led to the Vendor Rules outcome there. Research data at DANS, DataverseNL and 4TU.ResearchData is under the sector's control. SURF runs the infrastructure of DANS and DataverseNL ([the Netherlands](../research/landscape/netherlands.md#research-data)), so SURF can still choose a scenario for them, and the Shared Defence or Sector Front Door outcome can happen there. Heritage at the KB is in copyright, so terms per use would have effect there. The KB's agreement with GPT-NL is already a case of the Selective Supply outcome, and Delpher's and DBNL's allow-lists already exclude every other bot ([the Netherlands](../research/landscape/netherlands.md#heritage)), as in the Fortress outcome. A single national outcome would therefore not describe the situation.
- **A sector operator is a gatekeeper too.** The Sector Front Door and Shared Defence outcomes move control from Cloudflare to a sector organisation. The governance and neutrality questions apply to that organisation as well ([open legal questions](../research/context/open-legal-questions.md), question 7, on data-intermediary status).
- **A login for people, with a separate route for bots.** One way to keep bots off a website is to ask people to show a credential. A credential can be an institutional login or, in future, a digital proof that the holder is a person. Bots get a route of their own, such as a bulk download or an API. The Fortress, Sector Front Door and Shared Defence outcomes could each use this arrangement. Of the three kinds of openness, the arrangement changes only service. The content therefore stays open access as long as three conditions are met: the licence stays open, machines still have a route to the content, and most readers never see a login. Two statements of what open access means are consistent with this. The Budapest Open Access Initiative includes use by machines and allows no technical barriers beyond access to the internet.[^boai] Plan S, the open-access plan of a group of research funders, strongly recommends that repositories keep access free of barriers for most users.[^plan-s-advice] So a login asked only of heavy or bulk users fits open access, and a login asked of every reader does not. [Personhood credentials](../research/solutions/technical/bot-verification/personhood-credentials.md) covers which credentials could prove someone is a person, and what limits each has.

## Signs that tell the outcomes apart

Table 3. Signs that tell the outcomes apart
{: #table-3 }

| Sign | Points to outcome | State |
|------|-----------|-------|
| Share of load from declared versus undeclared bots | Sector Front Door if declared; Fortress or Shared Defence if undeclared | No measurement for repositories or libraries found by 2026-12-07. The research's own sources disagree ([gap 2](../research/gap-analysis.md#the-gaps)). Peil can answer it per repository. |
| A crawler calling an RSL or token endpoint | Sector Front Door | None found ([gap analysis](../research/gap-analysis.md#the-short-version)) |
| AI money paid to open-access hosts | Vendor Rules, Sector Front Door | Yahoo pays the RSL Collective.[^digiday-ilc] No open-access repository was found among recipients |
| Elsevier changing the Pure bot or TDMRep settings | Vendor Rules | Settings are vendor-only. Only Cloudflare-verified bots pass[^pure-ai-bots] |
| A Dutch sector statement on AI crawlers | Sector Front Door, Shared Defence | None from UKB, Universiteiten van Nederland or SURF found by 2026-12-07 (searched in English and Dutch). UKB's copyright working group advised on GPT-NL (16 December 2025): no permission except for public-domain content, rights reserved in the terms of use, and for theses one option is taking them offline. That advice leans towards the Selective Supply and Fortress outcomes and does not address crawlers. The sources do not state whether the plenary adopted it.[^ukb-gptnl] |
| SRAM adding machine clients | Sector Front Door, Shared Defence | No announcement found by 2026-12-07; none of the SRAM (SURF Research Access Management) token types registers a machine client ([organisation credentials](../research/solutions/technical/bot-verification/organisation-credentials.md#adoption)) |
| Commission list of opt-out protocols; AI Act copyright enforcement | Legal Rules | Neither yet[^ec-optout-faq][^iapp-rfi] |
| C-250/25 judgment | Legal Rules | Advocate General's Opinion only (3 November 2026)[^curia-c250-25] |
| An anonymous "is a person" credential, for example in the EU wallets | Fortress, Sector Front Door, Shared Defence (a strict gate becomes possible) | None found by 2026-12-07. The Dutch wallet has no launch date.[^nl-wallet] A strict gate is an option for 2028 at the earliest, if the wallets offer such a credential ([personhood credentials](../research/solutions/technical/bot-verification/personhood-credentials.md)) |
| Repositories publishing what crawlers cost them | Open at Own Cost | Not found by 2026-12-07 |

The State column is as checked on 2026-12-07.

[^pure-ai-bots]: [AI bots and the Pure Portal (Elsevier Pure help, 19 October 2026)](https://pure.helpjuice.com/what-is-shown-on-the-portal/ai-bots-and-the-pure-portal). Primary. Checked 2026-12-07. The page also says Cloudflare lets human traffic pass.
[^digiday-ilc]: [Yahoo becomes first licensee of Spotify-like collective AI content licensing model (Digiday, 12 November 2026)](https://digiday.com/media/yahoo-becomes-first-licensee-of-spotify-like-collective-ai-content-licensing-model/). Secondary. Checked 2026-12-07.
[^ec-optout-faq]: [Stakeholder consultation on AI and copyright compliance, FAQ (European Commission)](https://digital-strategy.ec.europa.eu/en/faqs/stakeholder-consultation-ai-and-copyright-compliance). Primary. Checked 2026-12-07; page last updated 1 December 2025.
[^iapp-rfi]: [Takeaways for GPAI providers from the AI Office's first requests for information (IAPP, 2 December 2026)](https://iapp.org/news/a/takeaways-for-gpai-providers-from-the-ai-office-s-first-requests-for-information). Secondary. Checked 2026-12-07 by a research agent; not opened here.
[^curia-c250-25]: [Curia, Opinion of Advocate General Szpunar in C-250/25, 3 Nov 2026](https://curia.europa.eu/site/jcms/p1_1000088866/en/). Primary. Checked 2026-12-07; no judgment listed.
[^ipkat-like]: [AG Szpunar's Opinion in Like Company (IPKat, November 2026)](https://ipkitten.blogspot.com/2026/11/ag-szpunars-opinion-in-like-company-is.html). Secondary. Checked 2026-12-07 by a research agent; not opened here.
[^nl-wallet]: [ID wallet (NL Digital Government, updated 5 November 2026)](https://www.nldigitalgovernment.nl/overview/identity/id-wallet/). Primary. Checked 2026-12-07 by a research agent; not opened here.
[^boai]: [Read the Budapest Open Access Initiative](https://www.budapestopenaccessinitiative.org/read/). Primary. Checked 2026-12-07.
[^plan-s-advice]: [Plan S practical advice (cOAlition S)](https://www.coalition-s.org/plan-s-practical-advice/). Primary. Checked 2026-12-07; row "Open API" under "Strongly recommended additional criteria".
[^ukb-gptnl]: [UKB scenarios inzake GPT-NL, deel 2 (UKB Werkgroep Auteursrecht, 16 December 2025)](https://ukb.nl/wp-content/uploads/2026/02/UKB-scenarios-inzake-GPT-NL-deel-2-publieksversie.pdf). Primary. Checked 2026-12-07 (pp. 5–6 and 11); read via a text extract.
