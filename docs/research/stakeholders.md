# Stakeholders

Date updated: 2026-12-02

Who wants what from AI bots and open content, and why. Each group has a short entry: what it wants, the levers it holds, and what it does today. The matrix at the end shows who cares about which [problem](problems.md). Facts carry a footnote with their source. The "Want" and "Why" lines are judgements of this research, not sourced facts.

## Repository teams

### Open-access repositories and research data services

Examples: institutional repositories, DANS, Zenodo, OAPEN, arXiv.

- **Want:** a service that stays up for people, honest usage figures, and content that is reused with attribution. Most are not looking for money from AI; they want the load to stop and the reuse to be visible.
- **Why:** their budgets come from institutions and funders that pay for human users, and usage figures go back to those funders.
- **Levers:** rate limits, proof-of-work challenges, robots.txt, terms of use, bulk dumps. No commercial product to withhold, and an open licence that already allows much reuse.
- **Today:** they treat bots as a load problem. COAR's guidance lists robots.txt, monitoring, blocking, rate limits and proof of work, and no machine-readable terms signal ([repository community](solutions/rules-and-norms/sector-positions/repository-community.md)).[^coar-dwb] DANS Data Stations and DataverseNL run proof-of-work challenges ([proof of work](solutions/technical/blocking-and-throttling/proof-of-work-challenges.md); [The Netherlands](landscape/netherlands.md#research-data)).

### Libraries, archives and museums

Examples: KB, university libraries, GLAM institutions.

- **Want:** to keep their mission of open access while not becoming free raw material for commercial AI. Some want to support national or public-interest AI.
- **Why:** collections are often digitised with public money, and some include in-copyright or personal material.
- **Levers:** terms of use, robots.txt, the database right, and choosing whom to give collections to.
- **Today:** the KB blocks every crawler except a list of search and social bots on Delpher and DBNL, and gives its royalty-free texts to GPT-NL ([library positions](solutions/rules-and-norms/sector-positions/library-positions.md); [The Netherlands](landscape/netherlands.md#heritage); [GPT-NL](solutions/agreements/give-back-schemes/gpt-nl-compensation.md)). It splits by who asks and what comes back. ICOLC calls no-AI clauses in licences "fundamentally unenforceable" ([contract clauses](solutions/agreements/licensing-deals/contract-clauses.md)).[^liber-icolc]

### Commercial publishers

Examples: Elsevier, Wiley, Taylor & Francis, Oxford University Press; news publishers.

- **Want:** payment for AI use, and control over which uses are allowed.
- **Why:** content is their product. Visits lost to AI answers are lost revenue.
- **Levers:** contracts, paywalls, CDN rules, TDMRep and robots.txt reservations, lawsuits.
- **Today:** they sign bilateral AI deals ([publisher AI deals](solutions/agreements/licensing-deals/publisher-ai-deals.md)) and use marketplaces such as TollBit ([licensing marketplaces](solutions/agreements/paid-access/licensing-marketplaces.md)).[^wiley][^tollbit] Elsevier's Pure portals, used by most Dutch universities, set TDMRep and Cloudflare by default ([site design](solutions/technical/blocking-and-throttling/site-design.md); [The Netherlands](landscape/netherlands.md#publications-cris-portals-and-repositories)). News publishers also block the Internet Archive ([problems](problems.md#caught-in-the-net)).[^ia-faq]

### Open knowledge infrastructure

Examples: Wikimedia, OpenAlex, CORE, Common Crawl, Europeana.

- **Want:** reuse at scale, through routes that do not break the service, with some return from the largest users.
- **Why:** reuse is their mission; cost is their limit.
- **Levers:** bulk dumps, keyed APIs, paid service tiers, rate limits on the free tiers.
- **Today:** Wikimedia sells Enterprise access to large users ([Wikimedia Enterprise](solutions/agreements/give-back-schemes/wikimedia-enterprise.md)). OpenAlex sells paid plans ([requester pays](solutions/agreements/give-back-schemes/requester-pays-and-metered-api.md)).

## Bot operators

### Frontier AI labs

Examples: OpenAI, Anthropic, Google, Meta, Mistral.

- **Want:** as much good data as they can get, at low cost and low legal risk.
- **Why:** model quality depends on data, and the EU AI Act now asks general-purpose model providers to respect rights reservations.[^ai-act]
- **Levers:** they decide what their crawlers read and honour. Some sign deals.
- **Today:** their crawler pages name robots.txt as the control and little else ([crawler operator policies](solutions/rules-and-norms/codes-of-conduct/crawler-operator-policies.md)).[^openai-bots][^anthropic-bots][^google-crawlers] 22 providers signed the GPAI Code of Practice,[^gpai-signatories] whose copyright chapter commits them to robots.txt ([GPAI Code](solutions/rules-and-norms/codes-of-conduct/gpai-code-of-practice.md)).[^gpai-1-3] Their training crawlers do not sign requests as far as was found ([Web Bot Auth](solutions/technical/bot-verification/web-bot-auth.md)).[^no-training-sign] Creative Commons reports that labs read a conditional "yes, if" as "no" ([CC position](solutions/rules-and-norms/sector-positions/creative-commons-position.md)),[^cc-sands] which suggests that they skip conditions rather than meet them (a judgement).

### AI search and answer services, and user-driven agents

Examples: Perplexity, ChatGPT search and agent, assistants that fetch a page for a user.

- **Want:** fresh pages at the moment a user asks.
- **Why:** answers must be current, and a blocked page is a worse answer.
- **Levers:** they decide whether a fetch counts as a crawler or as a user.
- **Today:** OpenAI, Perplexity, Meta and Amazon say fetches started by a user may not follow robots.txt ([user-driven agents](solutions/technical/bot-verification/user-driven-agents.md)).[^openai-bots][^perplexity-bots][^meta-crawlers][^amazonbot] Some of these agents sign their requests, because Cloudflare presents signing as the way to be told apart from scrapers ([Cloudflare verified bots](solutions/technical/bot-verification/cloudflare-verified-bots.md)).[^cf-signed-agents]

### Open and public-interest model builders

Examples: GPT-NL, the Common Pile and Common Corpus projects, AI2.

- **Want:** clean, documented, legally sound data, and a reason for repository teams to trust them.
- **Why:** their value is in being the trustworthy option; a licence problem costs them more than it costs a big lab.
- **Levers:** they can offer attribution, compensation tracks or open release in return.
- **Today:** GPT-NL has compensation tracks with KB and NDP Nieuwsmedia ([GPT-NL](solutions/agreements/give-back-schemes/gpt-nl-compensation.md)). Ready-made open corpora exist ([ready-made corpora](solutions/technical/bulk-downloads/ready-made-corpora.md)).[^common-corpus]

### Researchers and research crawlers

Examples: text-and-data-mining projects, web archives, aggregators such as CORE and OpenAIRE.

- **Want:** reliable bulk access under clear terms, without being treated as a scraper.
- **Why:** EU law gives research organisations a text-and-data-mining exception that a rights holder cannot reserve against ([EU copyright and TDM](context/eu-copyright-tdm.md)),[^dsm-directive] but a blocked crawler cannot use it.
- **Levers:** few. They can ask, use harvesting protocols, or identify themselves.
- **Today:** they are [caught in the net](problems.md#caught-in-the-net): allow-lists and CDN rules do not tell them apart from AI crawlers.

### Unknown scrapers

- **Want:** data, without being seen.
- **Today:** Reported scrapers spoof user agents and use residential proxies, and may not be the frontier labs ([problems](problems.md#knowing-who-is-there)). No signal or pass reaches them; only blocking does.

## Go-betweens

### CDNs and bot-management vendors

Examples: Cloudflare, Akamai, Fastly, AWS WAF, DataDome, HUMAN.

- **Want:** to sell protection, and to own the place where hosts and bots meet.
- **Why:** bot management is a product line, and payment for crawling is a new one.
- **Levers:** defaults. A setting changed at Cloudflare changes millions of sites at once.
- **Today:** Cloudflare writes Content Signals into over 3.8 million domains' robots.txt by default,[^cf-signals] blocks known AI crawlers by default,[^cf-default] runs the verified-bots list[^cf-verified] and a pay-per-crawl beta ([integrated offerings](landscape/integrated-offerings.md#cloudflare)).[^cf-ppc] From 15 September 2026, new Cloudflare domains block training and agent crawlers on pages with ads by default ([pay per crawl](solutions/agreements/paid-access/pay-per-crawl.md)).[^cf-july] The others bundle verification and blocking, and buy in payment through TollBit or Skyfire.[^akamai-tollbit][^fastly-press]

### Marketplaces and collectives

Examples: TollBit, ProRata, Human Native, Microsoft Publisher Content Marketplace, RSL Collective, Copyright Clearance Center.

- **Want:** to be the place where AI use is priced and paid for.
- **Why:** a commission on each deal, or for collectives a mandate from their members.
- **Levers:** a rate card, a standard licence, and a crowd of sites that AI operators cannot license one by one.
- **Today:** TollBit reports 7,000+ sites;[^pg-tollbit] no AI company was found named as paying through it.[^no-tollbit-payer] The RSL Collective has no AI deal on record ([integrated offerings](landscape/integrated-offerings.md)).[^no-rsl-ai] CCC sells a collective licence that reaches Dutch university libraries ([collective licences](solutions/agreements/licensing-deals/collective-licences.md)).[^ccc]

### Standards and sector bodies

Examples: IETF (aipref, Web Bot Auth), W3C TDMRep group, COUNTER, COAR, LIBER, Creative Commons, STM, SCOSS.

- **Want:** a shared way of doing things that their members can adopt.
- **Why:** members ask for it; a common standard is cheaper than many deals.
- **Levers:** specifications and guidance. No enforcement.
- **Today:** many specifications, little uptake on the bot side (see [gap analysis](gap-analysis.md)). Creative Commons is moving from a preference signal to a legal tool for bulk access ([CC Signals](solutions/technical/usage-signals/cc-signals.md)).[^cc-sands] COUNTER published agent metrics[^counter-ai] that no platform uses yet ([COUNTER agent metrics](solutions/technical/measuring-bot-traffic/counter-agent-metrics.md)).[^no-counter-use]

### National research infrastructure

Example: SURF.

- **Want (a judgement):** to protect member institutions' services, and to give research and public-interest AI a clean route to Dutch open content.
- **Levers:** shared infrastructure, contracts with members, and a position between repositories and reusers that is not commercial.
- **Today:** no shared bot-facing service exists (source not found); the gateway PoC explores one ([doc 09](../gateway/09-target-architecture.md)).

## Rule-makers

### EU institutions and national legislators

- **Want:** AI development in the EU that respects copyright and data protection.
- **Levers:** law with penalties. The AI Act's obligations for general-purpose models apply, and the Commission's enforcement powers start on 2 August 2026 ([AI Act](context/ai-act.md)).[^ai-act]
- **Today:** the GPAI Code of Practice names robots.txt only; the Commission's list of other machine-readable opt-outs has not been published ([GPAI Code](solutions/rules-and-norms/codes-of-conduct/gpai-code-of-practice.md)).[^no-list]

### Courts

- **Today:** a Dutch court has ruled on a publishers' reservation that was not machine-readable enough (HowardsHome; [case law](context/case-law.md)); a Munich court found against OpenAI on song lyrics (GEMA);[^gema] the Court of Justice has a pending TDM case, C-250/25 ([case law](context/case-law.md)).[^c-250-25]

### Data protection authorities

- **Want:** a lawful basis for processing personal data in training data.
- **Today:** the EDPB says legitimate interest is not a default basis for training ([personal data](context/personal-data.md)).[^edpb]

## Authors and data subjects

- **Authors** want credit, and some want a say over AI use. Under an open licence they have already given much of that say away, and Creative Commons licences "are not designed to limit or restrict AI training" (Authors Alliance, 8 October 2025[^authors-alliance]).[^authors-alliance]
- **People in the data** want their personal data not to end up in models. No copyright tool speaks for them ([problems](problems.md#personal-data)).

## Who cares about what

● = a main concern, ◐ = some concern, blank = little or none. This is a judgement of this research from the entries above, not a measured result.

| Stakeholder | Load | Cost | Setting the rules | Getting rules followed | Knowing who is there | Losing sight | Nothing comes back | No clean route | Caught in the net | Gatekeeping | Personal data |
|-------------|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|
| Open-access repositories | ● | ● | ◐ | ◐ | ◐ | ● | ◐ | | ◐ | ◐ | ◐ |
| Libraries, archives, museums | ● | ● | ● | ● | ◐ | ◐ | ◐ | | ◐ | ◐ | ◐ |
| Commercial publishers | ◐ | ◐ | ● | ● | ● | ● | ● | | | ◐ | |
| Open knowledge infrastructure | ● | ● | ◐ | ◐ | ● | ◐ | ● | | | ◐ | |
| Frontier AI labs | | | ◐ | | | | | ● | | ◐ | ◐ |
| AI search and agents | | | ◐ | | ◐ | | | ◐ | ● | ◐ | |
| Open model builders | | | ● | | ◐ | | ◐ | ● | ◐ | ● | ● |
| Researchers and research crawlers | | | ◐ | | ◐ | | | ● | ● | ◐ | ◐ |
| CDNs and bot vendors | ● | | ◐ | ● | ● | ● | ◐ | | | | |
| Marketplaces and collectives | | | ● | ● | ◐ | ◐ | ● | ◐ | | | |
| Standards and sector bodies | ◐ | | ● | ◐ | ◐ | ● | ◐ | ● | ◐ | ◐ | |
| EU institutions and legislators | | | ● | ● | | | ◐ | ◐ | | ◐ | ● |
| Data protection authorities | | | | ◐ | | | | | | | ● |

**What the matrix shows.**

- **Repository teams care about load and cost first; bot operators care about a clean route.** The two meet only where a clean route also takes load off the repository, which is what bulk channels promise (see [bulk downloads](solutions/technical/bulk-downloads/README.md)).
- **Nobody on the bot side has "getting rules followed" as their own concern.** It is the repository teams', the vendors' and the regulators' problem. That is why signals go unhonoured unless a vendor default or a law stands behind them.
- **"Knowing who is there" is wanted by repository teams and vendors, and by operators who are being blocked.** AI search and agent services have a reason to sign; mass training crawlers have none yet.
- **Gatekeeping worries those without a vendor deal**: open model builders, researchers and small repositories.

[^coar-dwb]: [Dealing With Bots: A COAR Resource for Repository Managers](https://dealing-with-bots.coar-repositories.org/) and its [strategies page](https://dealing-with-bots.coar-repositories.org/strategies/). Primary. Checked 2026-10-22.
[^liber-icolc]: [LIBER Endorses ICOLC Statement on AI in Licensing](https://libereurope.eu/article/liber-endorses-icolc-statement-on-ai-in-licensing/). Primary. Checked 2026-10-22.
[^wiley]: [Wiley and OUP confirm AI partnerships, CUP offers opt-in (Info Docket, 2024-08-04)](https://www.infodocket.com/2024/08/04/report-wiley-oup-confirm-ai-partnerships/). Secondary. Checked 2026-10-22.
[^tollbit]: [TollBit](https://tollbit.com/). Primary. Checked 2026-10-22.
[^ia-faq]: [FAQ: Publishers blocking the Wayback Machine (Internet Archive)](https://help.archive.org/help/faq-publishers-blocking-the-wayback-machine/). Primary. Checked 2026-10-22.
[^ai-act]: [European Commission, guidelines for GPAI providers (enforcement from 2 August 2026)](https://digital-strategy.ec.europa.eu/en/policies/guidelines-gpai-providers). Primary. Checked 2026-10-22.
[^openai-bots]: [OpenAI crawlers](https://developers.openai.com/api/docs/bots). Primary. Checked 2026-10-22.
[^anthropic-bots]: [Does Anthropic crawl data from the web (Anthropic support)](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler). Primary. Checked 2026-10-22.
[^google-crawlers]: [Google common crawlers](https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers). Primary. Checked 2026-10-22.
[^gpai-signatories]: [The General-Purpose AI Code of Practice (European Commission)](https://digital-strategy.ec.europa.eu/en/policies/contents-code-gpai). Primary. Checked 2026-10-22.
[^gpai-1-3]: [GPAI Code of Practice, copyright chapter, Measure 1.3](https://ec.europa.eu/newsroom/dae/redirection/document/118115). Primary. Checked 2026-10-06, not rechecked.
[^no-training-sign]: Not found. Searched 2026-10-22. Recorded in [Web Bot Auth](solutions/technical/bot-verification/web-bot-auth.md).
[^cc-sands]: [A Principled Approach as the Sands Shift (Creative Commons, 21 Sep 2026)](https://creativecommons.org/2026/09/21/a-principled-approach-as-the-sands-shift/). Primary. Checked 2026-10-22.
[^perplexity-bots]: [Perplexity bots](https://docs.perplexity.ai/guides/bots). Primary. Checked 2026-10-22.
[^meta-crawlers]: [Meta web crawlers](https://developers.facebook.com/docs/sharing/webmasters/web-crawlers). Primary. Checked 2026-10-06, not rechecked.
[^amazonbot]: [Amazonbot (Amazon)](https://developer.amazon.com/amazonbot). Primary. Checked 2026-10-22.
[^cf-signed-agents]: [The age of agents: cryptographically recognizing agent traffic (Cloudflare blog, 28 Aug 2025)](https://blog.cloudflare.com/signed-agents/). Primary. Checked 2026-10-22.
[^common-corpus]: [Common Corpus (Pleias, Hugging Face)](https://huggingface.co/datasets/PleIAs/common_corpus). Primary. Checked 2026-10-22.
[^dsm-directive]: [Directive (EU) 2019/790, consolidated text (EUR-Lex)](https://eur-lex.europa.eu/legal-content/EN-FR/TXT/?uri=CELEX:32019L0790). Primary. Checked 2026-10-02, not rechecked.
[^cf-signals]: [Content Signals Policy (Cloudflare blog)](https://blog.cloudflare.com/content-signals-policy/). Primary. Checked 2026-10-22.
[^cf-default]: [Content Independence Day (Cloudflare blog)](https://blog.cloudflare.com/content-independence-day-no-ai-crawl-without-compensation/). Primary. Checked 2026-10-22.
[^cf-verified]: [Verified bots, Cloudflare bot solutions docs](https://developers.cloudflare.com/bots/concepts/bot/verified-bots/). Primary. Checked 2026-10-22.
[^cf-ppc]: [Introducing pay per crawl (Cloudflare blog)](https://blog.cloudflare.com/introducing-pay-per-crawl/). Primary. Checked 2026-10-22.
[^cf-july]: [Your site, your rules: new AI traffic options for all customers (Cloudflare, 2026-07-01)](https://blog.cloudflare.com/content-independence-day-ai-options/). Primary. Checked 2026-10-22.
[^akamai-tollbit]: [No Free Crawls: Akamai, TollBit and Skyfire (Akamai)](https://www.akamai.com/newsroom/press-release/no-free-crawls-akamai-tollbit-and-skyfire-turn-traffic-into-revenue). Primary. Checked 2026-10-22.
[^fastly-press]: [Fastly press releases](https://www.fastly.com/press/press-releases). Primary. Checked 2026-10-22; index page only.
[^pg-tollbit]: [Publishers urged to embrace a future where bot readers provide the majority of revenue (Press Gazette)](https://pressgazette.co.uk/platforms/publishers-urged-to-embrace-future-where-bot-readers-provide-majority-of-revenue/). Secondary. Checked 2026-10-22.
[^no-tollbit-payer]: Not found. Searched 2026-10-22. Recorded in [integrated offerings](landscape/integrated-offerings.md#tollbit).
[^no-rsl-ai]: Not found. Searched 2026-10-22. Recorded in [RSL licence server](solutions/technical/access-passes/rsl-licence-server.md).
[^ccc]: [CCC Expands Annual Copyright License for Higher Education to Include Internal-Use AI Reuse Rights](https://www.copyright.com/media-press-releases/ccc-copyright-clearance-center-expands-annual-copyright-license-for-higher-education-to-include-internal-use-ai-reuse-rights/). Primary. Checked 2026-10-02, not rechecked.
[^counter-ai]: [Best Practice on AI usage (COUNTER Metrics)](https://www.countermetrics.org/code-of-practice/best-practice/bp-ai/). Primary. Checked 2026-10-22.
[^no-counter-use]: Not found. Searched 2026-10-22. Recorded in [COUNTER agent metrics](solutions/technical/measuring-bot-traffic/counter-agent-metrics.md).
[^no-list]: Not found. Searched 2026-10-22. Recorded in [AI Act](context/ai-act.md).
[^gema]: [GEMA, "Landmark ruling against OpenAI"](https://www.gema.de/en/w/landmark-ruling-gema-against-openai). Primary (a party). Checked 2026-10-22.
[^c-250-25]: [DDG on C-250/25](https://www.ddg.fr/actualite/first-ai-related-reference-to-the-cjeu-preliminary-questions-in-case-c-250-25-like-company-v-google-ireland). Secondary. Checked 2026-10-02, not rechecked.
[^edpb]: [EDPB, Opinion 28/2024, full text](https://www.edpb.europa.eu/system/files/2024-12/edpb_opinion_202428_ai-models_en.pdf). Primary. Checked 2026-10-22.
[^authors-alliance]: [Institutional Repositories and AI Scraping (Authors Alliance, 8 October 2025)](https://www.authorsalliance.org/2025/10/08/institutional-repositories-and-ai-scraping). Secondary. Checked 2026-10-22.
