# Integrated offerings: who bundles what

Date updated: 2026-12-07

CDN and security vendors bundle bot verification, blocking and measurement, and most now add a way to be paid through a partner, mainly TollBit. Open-infrastructure providers bundle bulk access with a keyed API and some form of give-back. No offering found bundles terms, bot identity and a bulk route for open content, and the one that comes closest, RSL, has no bot verification of its own and one AI licensee on record (Yahoo, since November 2026).

## The matrix

✓ = bundled, ~ = partial, announced or via a partner, blank = no. Column headers link to the solution families: [Verify](../solutions/technical/bot-verification/README.md), [Signals](../solutions/technical/usage-signals/README.md), [Pass](../solutions/technical/access-passes/README.md), [Block](../solutions/technical/blocking-and-throttling/README.md), [Bulk](../solutions/technical/bulk-downloads/README.md), [Measure](../solutions/technical/measuring-bot-traffic/README.md), [Pay](../solutions/agreements/paid-access/README.md), [Give-back](../solutions/agreements/give-back-schemes/README.md).

| Offering | Run by | Verify | Signals | Pass | Block | Bulk | Measure | Pay | Give-back | Uptake (as of) |
|----------|--------|:------:|:-------:|:----:|:-----:|:----:|:-------:|:---:|:---------:|----------------|
| [Cloudflare](#cloudflare) | Cloudflare | ✓ | ✓ | ~ | ✓ | | ✓ | ~ | | 3.8M domains with managed robots.txt (2025-09-24)[^cf-signals] |
| [Akamai](#akamai) | Akamai | ✓ | | | ✓ | | ~ | ~ | | Vendor figures only (2025-09-17)[^akamai-tollbit] |
| [Fastly](#fastly) | Fastly | ~ | | | ✓ | | ~ | ~ | | None published |
| [AWS WAF Bot Control](#aws-waf-bot-control) | Amazon | ✓ | | | ✓ | | ~ | | | None published |
| [DataDome](#datadome) | DataDome | ✓ | | | ✓ | | ✓ | ~ | | None published |
| [HUMAN Security](#human-security) | HUMAN | ✓ | | | ✓ | | ~ | ~ | | None published |
| [TollBit](#tollbit) | TollBit | ~ | ~ | ✓ | ~ | | ✓ | ✓ | | 7,000+ sites (2026-04-14)[^pg-tollbit] |
| [Human Native](#human-native) | Cloudflare | | | ~ | | | | ~ | | Being integrated (2026-01)[^hn-siliconangle] |
| [ProRata / Gist](#prorata-and-gist) | ProRata | | | | | | ✓ | ✓ | | Unverified |
| [Microsoft PCM](#microsoft-publisher-content-marketplace) | Microsoft | | | ~ | | | ✓ | ✓ | | Pilot (2026-02-03)[^msft-pcm] |
| [RSL Collective](#rsl-collective) | RSL Collective (non-profit) | | ✓ | ✓ | ~ | | | ✓ | ~ | Backers self-reported, see [RSL terms](../solutions/technical/usage-signals/rsl-terms.md#adoption) |
| [Wikimedia Enterprise](#wikimedia-enterprise) | Wikimedia Foundation | | | ~ | | ✓ | | ✓ | ✓ | Named partners: see [Wikimedia Enterprise](../solutions/agreements/give-back-schemes/wikimedia-enterprise.md) |
| [OpenAlex](#openalex) | OurResearch | | | ✓ | | ✓ | ~ | ✓ | ✓ | Price list public, see [requester pays](../solutions/agreements/give-back-schemes/requester-pays-and-metered-api.md) |
| [CORE](#core) | Open University / Jisc | | | ✓ | | ✓ | | ~ | ~ | Not found |
| [Common Crawl](#common-crawl) | Common Crawl Foundation | ✓ | ✓ | | | ✓ | | | ~ | Widely used corpus; no count |
| [Europeana](#europeana) | Europeana Foundation | | | ✓ | ✓ | ✓ | ~ | | | Not found |
| [arXiv](#arxiv) | arXiv (Cornell) | | | | ~ | ✓ | | | | Not found |
| [Datenraum Kultur](#datenraum-kultur) | Fraunhofer FIT, acatech | ~ | ✓ | ✓ | | ✓ | | | | Programme, not bots |
| [Language Data Space](#language-data-space-and-eosc) | European Commission | | ✓ | ✓ | | ✓ | | | | Beta since 2025-02[^lds] |
| [EOSC Federation](#language-data-space-and-eosc) | EOSC Association | | | ~ | | ~ | | | | Production by end 2026[^eosc] |
| [COAR "Dealing with Bots"](#coar-dealing-with-bots) | COAR | | | | ~ | | ~ | | | Guidance only |
| [GPT-NL](#gpt-nl) | TNO, NDP Nieuwsmedia, KB | | | ✓ | | | | ✓ | ✓ | Named partners (2025-07)[^tno-gptnl] |

Examined and dropped because they bundle fewer than two elements: Created by Humans (a rights marketplace for authors, payment only)[^created-by-humans], Spawning (an opt-out registry, signals only) (source not found), Internet Archive (rate limiting and monitoring on the Wayback Machine, no other element found)[^ia-faq] and Jisc IRUS (a filter for usage statistics, measurement only)[^irus]. Notes are in [Analysis](#analysis).

## CDN and security vendors

These sit in front of the site, so they can see and enforce. Blocking is already covered in [CDN bot management](../solutions/technical/blocking-and-throttling/cdn-bot-management.md). The entries below cover what else each one adds.

### Cloudflare

- **Bundled.** AI Crawl Control is available on all plans[^cf-aicc] and combines allow and block rules per crawler, robots.txt tracking and an analytics dashboard.[^cf-aicc] Verification uses Web Bot Auth[^cf-wba]: an operator publishes an Ed25519 key directory and registers it in a bot submission form.[^cf-wba] Pay per crawl[^cf-ppc] adds a flat per-request price per site, with Cloudflare as merchant of record.[^cf-ppc] The Content Signals Policy[^cf-signals] adds usage signals in robots.txt.[^cf-signals] See [Web Bot Auth](../solutions/technical/bot-verification/web-bot-auth.md), [Content Signals](../solutions/technical/usage-signals/content-signals.md) and [pay per crawl](../solutions/agreements/paid-access/pay-per-crawl.md).

- **Who controls it.** Cloudflare. The key directory, the price and the billing all run through Cloudflare accounts. Content Signals is released under CC0[^cf-signals], so the text is open and the enforcement is not.[^cf-signals]

- **Who it serves.** Any site behind Cloudflare, free plans included. Pay per crawl was a private beta at launch and its page still says so. Enterprise customers go through an account executive (Cloudflare blog[^cf-ppc]).[^cf-ppc]

- **Uptake.** Over 3.8 million domains had the managed robots.txt enabled as of 2025-09-24.[^cf-signals] That is a default that the sites did not set: the policy is served to free zones that have no robots.txt[^cf-signals] and can be switched off.[^cf-signals] Cloudflare changed the default to block AI crawlers unless they pay[^cf-default] on 2025-07-01.[^cf-default] No count of sites that set a price was found. The "1 billion 402s a day" figure in the [pay-per-crawl file](../solutions/agreements/paid-access/pay-per-crawl.md) is secondary.[^leadgen]

- **AI operators.** Signing is real: OpenAI says ChatGPT's cloud browser signs requests with Web Bot Auth[^openai-wba] and that Cloudflare lists it as a signed agent.[^openai-wba] No source naming an AI company that pays under pay per crawl was found. Cloudflare's own post names none.[^cf-ppc]

- **Cost.** Free for the block and the signals. Pay per crawl takes a share that could not be found stated.

- **Fit for an open-access host.** Free and easy if already on Cloudflare. A price is the wrong tool for a host that wants to give content away, and a flat site-wide price has no way to say "free for research, paid for training".

### Akamai

- **Bundled.** Bot detection and enforcement, with redirects to partners. On 2025-09-17 Akamai announced alliances with TollBit and Skyfire[^akamai-tollbit]: TollBit for terms and payment, Skyfire for verified agent identity and tokens. The release gives no pricing, dates or eligibility.[^akamai-tollbit] OpenAI's page[^openai-wba] says Akamai verifies ChatGPT cloud-browser signatures automatically.[^openai-wba]

- **Control and audience.** Akamai's enterprise customers. Uptake figures are vendor claims in the release: more than 150 billion bot requests a day, 450 million redirected a quarter.[^akamai-tollbit] No count of customers using the monetisation route was found.

- **Fit.** Relevant to universities that already run Akamai. Nothing in the release is aimed at non-commercial hosts, and cost is by quote.

### Fastly

- **Bundled.** AI Bot Management classifies bots and redirects them with a 302 to a TollBit paywall subdomain[^fastly-tollbit] (2025-07-01).[^fastly-tollbit] The "AI Bot Signals" list was in beta, and Fastly gives no price for AI Bot Management.[^fastly-tollbit] TollBit is free to websites.[^amo] On 2026-06-10 Fastly announced a partnership with Skyfire[^fastly-press] for verified identity at the edge.[^fastly-press]

- **Fit.** Same shape as Akamai: a paid product with a partner for payment. Uptake: none published.

### AWS WAF Bot Control

- **Bundled.** Labelling and filtering of bots, plus Web Bot Auth signature checks[^aws-waf] (announced 2025-11-21), with labels for verified, invalid, expired and unknown.[^aws-waf] Detail in [CDN bot management](../solutions/technical/blocking-and-throttling/cdn-bot-management.md). No payment route and no uptake figure were found. Billed as usage on a service the host already pays for.

### DataDome

- **Bundled.** Bot protection with Web Bot Auth support[^dd-wba] and an intake form for AI agents to apply for verification[^dd-verify]. Payment is through partners: TollBit[^dd-tollbit] (2025) and Arc XP for publishers[^dd-arc].[^dd-wba][^dd-verify][^dd-tollbit][^dd-arc] Its own post[^dd-gartner] claims that 79.7% of about 698,000 sites let a spoofed ChatGPT-style user agent through; that is a vendor measurement of its own market.[^dd-gartner] Sold by quote to commercial sites.

### HUMAN Security

- **Bundled.** AgenticTrust[^human-at] verifies agents by HTTP Message Signatures and classifies them by trust level.[^human-at] HUMAN and TollBit announced[^human-tollbit] a joint bot-management and paywall offer on 2025-01-07.[^human-tollbit] It could not be checked whether the TollBit link is still live in 2026. By quote, for commercial sites.

## Licensing intermediaries and marketplaces

Market overview and the Brookings critique are in [licensing marketplaces](../solutions/agreements/paid-access/licensing-marketplaces.md).

### TollBit

- **Bundled.** A paywall subdomain with token checks (Pass), a rate card set by the publisher (Pay) and an analytics dashboard (Measure). Verification is by token rather than a published scheme, and blocking depends on a CDN partner: Akamai, Fastly, DataDome, HUMAN and Arc XP. TollBit says[^tb-index] its platform offers "standard licenses" for retrieval, grounding and full-article display so that publishers need not renegotiate with each AI partner.[^tb-index]

- **Who controls it.** TollBit, a company. Publishers set rates; TollBit charges a transaction fee to AI companies[^amo] (secondary).[^amo]

- **Uptake.** More than 3,000 publishers and websites[^akamai-tollbit] (Akamai release, 2025-09-17)[^akamai-tollbit] and "more than 7,000 publisher websites"[^pg-tollbit] (Press Gazette, 2026-04-14, hedged as "said to be")[^pg-tollbit]. Installs are opt-in. TollBit's co-founder told Press Gazette the revenue from bots "is not going to make their year this year"[^pg-tollbit]. The article names no paying AI company, and neither does TollBit's page.[^pg-tollbit][^tb-index]

- **Cost and fit.** Free to websites. For an open-access host it is a measurement tool first (the bot index[^tb-index] separates AI from human traffic)[^tb-index] and a payment tool second. The rate card assumes content is for sale.

### Human Native

Cloudflare bought Human Native[^hn-siliconangle] on 2026-01-15 (price not disclosed; trade press, as no Cloudflare post was found). It is a UK marketplace that turns content into licensed datasets.[^hn-siliconangle] Cloudflare says it will [build a payment model for AI training data](../solutions/agreements/paid-access/pay-per-crawl.md).[^hn-siliconangle] Nothing integrated yet was found, so the row is marked "announced".

### ProRata and Gist

ProRata measures how much each source contributes to an AI answer and shares revenue by that score. Its site[^prorata] describes contribution scores and says that "rights, licenses, and commercial agreements" set the payment terms. It states no revenue share, publisher count or partner list.[^prorata] It closed a $40 million Series B[^prorata-b] in 2025-09.[^prorata-b] Uptake: unverified. Serves publishers whose content an AI answer cites, which favours news.

### Microsoft Publisher Content Marketplace

Announced 2026-02-03[^msft-pcm], in pilot. Publishers set licensing and usage terms and get usage-based reporting. Microsoft Copilot was the first buyer; Yahoo is being onboarded. Publishers of all sizes may join; AP, Condé Nast, Hearst, Vox Media and others co-designed it. The post does not mention bot verification and gives no rates.[^msft-pcm] The buyer side is one company's products, so it is a licensing route to Microsoft rather than to AI operators in general.

### RSL Collective

- **Bundled.** RSL[^rsl-home] puts terms in machine-readable form ([terms](../solutions/technical/usage-signals/rsl-terms.md)), points to a licence server that issues tokens ([Open Licensing Protocol](../solutions/technical/access-passes/rsl-licence-server.md)) and states payment models ([payment terms](../solutions/agreements/paid-access/rsl-payment-terms.md)). The Collective is a non-profit that publishers can join for free[^rsl-home] and that negotiates collective terms. Enforcement is left to a CDN: Akamai, Cloudflare and Fastly are listed supporters on the RSL site.[^rsl-home]

- **Uptake.** For the supporters and the self-reported total, see [RSL terms](../solutions/technical/usage-signals/rsl-terms.md#adoption). A December 2025 secondary report[^rsl-aihola] says no major AI company had committed to follow it.[^rsl-aihola] The RSL page names no licensing AI company either.[^rsl-home] In November 2026 Yahoo became the first licensee of the Collective, which is being renamed the Internet Licensing Collective; the fee was not disclosed (Digiday, 12 November 2026[^digiday-ilc]). That is a deal with the Collective. No sign was found that Yahoo's crawlers read RSL files or call a licence server.

- **Fit.** The closest published design to this project's gateway, and the only one run by a non-profit. Open to an open-access host at no cost. What it lacks is the bot operator on the other side, and identity of its own.

## Open-infrastructure providers

These host content for the public and, so far, bundle by necessity: they have to serve bulk users somewhere other than the website.

### Wikimedia Enterprise

- **Bundled.** Bulk and real-time access through a keyed, structured API (Pass, Bulk), paid for by large commercial users (Pay), with income going to the Foundation (Give-back). Details in [the solution file](../solutions/agreements/give-back-schemes/wikimedia-enterprise.md).

- **Control.** The Wikimedia Foundation. Income, free access and results are in [Wikimedia Enterprise](../solutions/agreements/give-back-schemes/wikimedia-enterprise.md).

- **AI operators.** The named partners are in [Wikimedia Enterprise](../solutions/agreements/give-back-schemes/wikimedia-enterprise.md).

- **Fit.** The best-documented bundle for content that is free to read. It works because Wikipedia has a brand, a huge audience and a large load. It has no bot verification: the free reader site is protected by other means.

### OpenAlex

- **Bundled.** Free data under CC0, a keyed API, and a public price list (see [requester pays and metered API](../solutions/agreements/give-back-schemes/requester-pays-and-metered-api.md)). The model is "free data, paid services": revenue comes from serving, freshness and support. Run by OurResearch (non-profit). Uptake figures: none found. For a host this is a reference point, not a template: it shows what bulk plus metered access plus membership costs a non-profit to run.

### CORE

- **Bundled.** CORE aggregates open-access full text and serves it by API and dataset. Its terms[^core-terms] tie access to a licence: many users get a free one, and CORE asks for contact[^core-terms] before any product that might be monetised.[^core-terms] The page could not be opened (HTTP 403), so this reading comes from a search summary and needs checking. CORE members get a non-commercial API licence. No AI-specific term and no uptake figure was found.

### Common Crawl

- **Bundled.** A crawler that can be checked by operator IP ranges and reverse DNS[^cc-faq], that reads robots.txt and Crawl-delay, and that releases the data free in bulk on S3.[^cc-faq] It also names an opt-out registry; the FAQ page does not say how it works.[^cc-faq] The Foundation took funding from AI companies: secondary sources report OpenAI and Anthropic gave $250,000 each in 2023[^cc-aol] and that more than 60% of donated funds in 2024 came from AI-linked donors (from a News/Media Alliance letter citing its Form 990; unverified).[^cc-aol] Publishers have also said removal requests were not followed in the archive[^cc-aol].[^cc-aol] For a host, Common Crawl is a reason to publish robots.txt rules, and it is the one place where the bulk route for the open web already exists. See [data dumps](../solutions/technical/bulk-downloads/data-dumps.md).

### Europeana

- **Bundled.** API keys (personal and project), a fair use policy[^europeana-fair] with request limits and key revocation, and bulk alternatives (dataset downloads and OAI-PMH).[^europeana-fair] The terms[^europeana-terms] say that Europeana logs API use.[^europeana-terms] No text on AI was found. The structure is the one an open-access host could copy: identity by key, a limit, and a bulk route that is off the API.

### arXiv

- **Bundled.** Bulk routes[^arxiv-bulk] (OAI-PMH for metadata, S3 and Kaggle for full text) next to guidance: use `export.arxiv.org`, about four requests a second, and do not download the corpus programmatically. The page calls mass downloading "a financial burden".[^arxiv-bulk] The control is advice, not enforcement. No uptake figure.

### Internet Archive (dropped)

Its FAQ[^ia-faq] says that it uses "rate limiting, filtering, and monitoring" and does not address bulk access.[^ia-faq] It is on the list because publishers are blocking it, not because it bundles: that is a signal about what a host's blocking can hit (see [caught in the net](../problems.md#caught-in-the-net)).

## Sector and dataspace initiatives

### Datenraum Kultur

Terms (ODRL), contract negotiation and transfer on Eclipse Dataspace Components, with a broker for one catalogue across holders. Detail in [dataspace connectors](../solutions/technical/access-passes/dataspace-connectors.md). It serves partners in the cultural sector, funded by the German government.[^datenraum] It does not address crawlers: a bot would need a connector and a wallet. Uptake could not be measured.

### Language Data Space and EOSC

The Language Data Space[^lds] has been in beta since February 2025, with published General Terms and Conditions.[^lds] The EOSC Federation[^eosc] is moving to production by the end of 2026.[^eosc] Both are dataspaces: terms, access and transfer for known parties. Whether the final LDS version shipped is unverified. Neither is built for anonymous bots.

### COAR "Dealing with Bots"

A website for repository managers[^coar-dwb] from a COAR task group: background, a way to characterise bots, a process and strategies. It names no tools, and says nothing on verification, signals, bulk access or payment. It calls itself a "resource-in-development".[^coar-dwb] It bundles advice, not a service. For the launch date and the pilot, see [repository community](../solutions/rules-and-norms/sector-positions/repository-community.md).

### GPT-NL

TNO, the Dutch news publishers (NDP Nieuwsmedia, ANP) and the KB. Publishers contribute archives[^tno-gptnl] under agreements and are promised payment on release; the KB supplied public-domain content in exchange for a say in the model (secondary).[^tno-gptnl] A bundle of access agreement, payment and give-back with one named buyer. See [GPT-NL compensation](../solutions/agreements/give-back-schemes/gpt-nl-compensation.md). It is bilateral, so it does not scale to thousands of hosts.

## Analysis

### What gets bundled, and by whom

The expectation held for the CDNs. Verification and blocking come together everywhere, and payment arrives through a partner: TollBit at Akamai, Fastly, DataDome and HUMAN, Skyfire at Akamai and Fastly.[^akamai-tollbit][^fastly-press] Only Cloudflare runs its own pay-per-crawl, in private beta. Measurement comes free with blocking. Open infrastructure bundles bulk with a keyed API, and Wikimedia and OpenAlex add payment and give-back. That also held.

### Where the expectation was wrong

First, Common Crawl bundles verification (IP ranges and reverse DNS), robots.txt signals and bulk. It is a crawler bundle, not a host bundle. Second, RSL does bundle terms, a licence server and payment, which nobody was expected to do, but identity is the missing piece and so is bulk. Third, Cloudflare already runs signals (Content Signals) next to enforcement, so "CDNs only do enforcement" is wrong.

### Who controls the bundle

Every bundle with a way to be paid is controlled by a company that stands between host and bot: the CDN (Cloudflare, Akamai, Fastly), the broker (TollBit, ProRata, Microsoft) or the host itself (Wikimedia, OpenAlex). Cloudflare is at once the default blocker, the identity registrar, the merchant of record and, with Human Native, a marketplace. A host that wants to be paid by AI operators must in practice use one of them. That is the [gatekeeping](../problems.md#gatekeeping) risk, and the Brookings argument[^brookings] applies to it.[^brookings] RSL Collective and the open projects are the exceptions.

### Opt-in against default

The biggest figure here is a default: 3.8 million Cloudflare domains with a managed robots.txt. Opt-in figures are small by comparison: TollBit's 7,000 sites, RSL's self-reported backers (see [RSL terms](../solutions/technical/usage-signals/rsl-terms.md#adoption)). Money flowing is small too: TollBit's own co-founder says so,[^pg-tollbit] and no payer was found named under Cloudflare's pay per crawl.

### Who takes part on the bot side

Signing is the part that works: OpenAI signs, and Cloudflare, Akamai and Vercel recognise it.[^openai-wba] (Vercel: source not found) Paying is the part that could not be found: the paying AI customers found are Wikimedia's (reported) and Microsoft's own (PCM). For no offering was a measurement found of how many AI operators follow its signal.

### What is open to a non-commercial open-access host, and at what cost

| Option | Cost to host | What it gives | Catch |
|--------|--------------|---------------|-------|
| Cloudflare free plan | Free | Block, signals, analytics | Edge belongs to Cloudflare |
| TollBit | Free | Analytics, paywall | Rate card assumes content for sale |
| RSL (own server or Collective) | Free to join | Terms and licence server | One AI licensee of the Collective (Yahoo, fee undisclosed); enforcement needs a CDN |
| COAR resource | Free | Advice | No tool |
| Common Crawl rules | Free | Robots.txt for one big crawler | Past releases cannot be recalled |
| Akamai, Fastly, DataDome, HUMAN | By quote | Verification, scoring | Aimed at commercial sites |
| Own bulk route | The host's own running cost | Takes load off the website | Nobody pays for it unless the host adds Pay |

### What is missing

- No offering ties terms, identity and a bulk route together for open content. CDNs have identity but no bulk route. Open infrastructure has bulk but no identity. RSL has terms and a licence server but no identity. That the combination is missing does not show that it is needed; the [gap analysis](../gap-analysis.md#the-gaps) counts only problems that stay unaddressed.
- No offering gives an open-access host a free-to-research, paid-for-training distinction with bot identity behind it. Pay per crawl and TollBit price by request; RSL can state use categories but nobody checks who asks.
- No offering has a give-back scheme for non-commercial hosts apart from Wikimedia and OpenAlex, which depend on brand or on a paying member base.
- Measurement is only offered as a by-product of blocking or payment, and the COUNTER bot list (moved to its own GitHub and expanded from the ai.robots.txt list in July 2026[^counter-bots-news])[^counter-bots-news] is not tied to any of them. See [bot lists for statistics](../solutions/technical/measuring-bot-traffic/bot-lists-for-statistics.md).
- The data-space route (Datenraum Kultur, LDS, EOSC) bundles terms and transfer well but for known partners. How an unknown bot would join is not described.

## Further reading

- [Introducing AI Crawl Control (Cloudflare)](https://blog.cloudflare.com/introducing-ai-crawl-control/)
- [Fastly and TollBit partnership (TollBit)](https://tollbit.com/blog/fastly-partnership/)
- [HUMAN and TollBit partnership (TollBit)](https://tollbit.com/blog/human-partnership/)
- [Akamai: from scraping to paying](https://www.akamai.com/blog/security/2025/sep/from-scraping-paying-monetizing-ai-bots-edge)
- [News publishers limit Internet Archive access (Nieman Lab)](https://www.niemanlab.org/2026/01/news-publishers-limit-internet-archive-access-due-to-ai-scraping-concerns)

[^cf-aicc]: [AI Crawl Control (Cloudflare docs)](https://developers.cloudflare.com/ai-crawl-control/). Primary. Checked 2026-10-22.
[^cf-wba]: [Web Bot Auth (Cloudflare docs)](https://developers.cloudflare.com/bots/concepts/bot/verified-bots/web-bot-auth/). Primary. Checked 2026-10-22.
[^cf-ppc]: [Introducing pay per crawl (Cloudflare blog)](https://blog.cloudflare.com/introducing-pay-per-crawl/). Primary. Checked 2026-10-22.
[^cf-signals]: [Content Signals Policy (Cloudflare blog)](https://blog.cloudflare.com/content-signals-policy/). Primary. Checked 2026-10-22.
[^cf-default]: [Content Independence Day (Cloudflare blog)](https://blog.cloudflare.com/content-independence-day-no-ai-crawl-without-compensation/). Primary. Checked 2026-10-22.
[^leadgen]: [Cloudflare's 1 Billion 402s a Day (leadgen-economy.com)](https://www.leadgen-economy.com/blog/cloudflare-ai-crawl-control-publisher-economics/). Secondary. Checked 2026-10-02, not rechecked. Cited in the [pay-per-crawl file](../solutions/agreements/paid-access/pay-per-crawl.md).
[^hn-siliconangle]: [Cloudflare buys Human Native (SiliconANGLE)](https://siliconangle.com/2026/01/15/cloudflare-buys-human-native-strengthen-licensed-data-access-ai-developers/). Secondary. Checked 2026-10-22.
[^openai-wba]: [ChatGPT cloud browser allowlisting (OpenAI help)](https://help.openai.com/en/articles/11845367). Primary. Checked 2026-10-22 (via search summary).
[^akamai-tollbit]: [No Free Crawls: Akamai, TollBit and Skyfire (Akamai)](https://www.akamai.com/newsroom/press-release/no-free-crawls-akamai-tollbit-and-skyfire-turn-traffic-into-revenue). Primary. Checked 2026-10-22.
[^fastly-tollbit]: [How to control and monetize AI bot traffic using Fastly and TollBit (Fastly)](https://www.fastly.com/blog/how-to-control-and-monetize-ai-bot-traffic-using-fastly-and-tollbit). Primary. Checked 2026-10-22.
[^fastly-press]: [Fastly press releases](https://www.fastly.com/press/press-releases). Primary. Checked 2026-10-22; index page only.
[^aws-waf]: [AWS WAF announces Web Bot Auth support](https://aws.amazon.com/about-aws/whats-new/2025/11/aws-waf-web-bot-auth-support). Primary. Checked 2026-10-06, not rechecked.
[^dd-wba]: [DataDome: Web Bot Auth changelog](https://datadome.co/changelog/web-bot-auth-verifying-user-identity-ensuring-agent-trust/). Primary. Checked 2026-10-22 (via search summary).
[^dd-verify]: [DataDome: AI agent verification](https://datadome.co/resources/ai-agent-verification/). Primary. Checked 2026-10-22 (via search summary).
[^dd-gartner]: [DataDome: Gartner Hype Cycle post](https://datadome.co/agent-trust-management/datadome-recognized-in-gartner-hype-cycle-for-application-security-2026/). Primary (vendor data). Checked 2026-10-22 (via search summary).
[^dd-tollbit]: [DataDome and TollBit (Silicon UK)](https://www.silicon.co.uk/press-release/datadome-brings-real-time-control-monetization-of-ai-agents-in-new-partnership-with-tollbit-at-black-hat-usa-2025). Secondary (press release). Checked 2026-10-22.
[^dd-arc]: [DataDome and Arc XP (BusinessWire)](https://www.businesswire.com/news/home/20250717090029/en/DataDome-Arc-XP-Partner-to-Help-Publishers-Protect-and-Monetize-AI-Agent-Traffic). Primary (press release). Checked 2026-10-22.
[^human-at]: [HUMAN AgenticTrust](https://www.humansecurity.com/learn/resources/human-agentictrust). Primary. Checked 2026-10-22 (via search summary).
[^human-tollbit]: [HUMAN and TollBit (GlobeNewswire)](https://www.globenewswire.com/news-release/2025/01/07/3005503/0/en/HUMAN-and-TollBit-Empower-Websites-with-Robust-Bot-Management-and-Content-Monetization-Solutions-for-AI-Agents.html). Primary (press release). Checked 2026-10-22.
[^tb-index]: [TollBit bot index](https://tollbit.com/bot-index/). Primary. Checked 2026-10-22.
[^pg-tollbit]: [Publishers urged to embrace a future where bot readers provide the majority of revenue (Press Gazette)](https://pressgazette.co.uk/platforms/publishers-urged-to-embrace-future-where-bot-readers-provide-majority-of-revenue/). Secondary. Checked 2026-10-22.
[^amo]: [Publishers tackle AI scraping (A Media Operator)](https://www.amediaoperator.com/analysis/publishers-tackle-ai-scraping-its-not-going-well/). Secondary. Checked 2026-10-22 (via search summary).
[^prorata]: [ProRata](https://www.prorata.ai/). Primary. Checked 2026-10-22.
[^prorata-b]: [ProRata closes $40 million Series B (BusinessWire)](https://www.businesswire.com/news/home/20250905771340/en/ProRata-Closes-%252440-Million-Series-B-Financing-and-Launches-Gist-Answers-Creating-New-Revenue-Opportunities-for-Publishers-in-the-AI-Era). Primary (press release). Checked 2026-10-06, not rechecked.
[^msft-pcm]: [Building toward a sustainable content economy for the agentic web (Microsoft Advertising)](https://about.ads.microsoft.com/en/blog/post/february-2026/building-toward-a-sustainable-content-economy-for-the-agentic-web). Primary. Checked 2026-10-22.
[^rsl-home]: [RSL Collective](https://rslstandard.org/). Primary. Checked 2026-10-22.
[^rsl-aihola]: [RSL 1.0 licensing standard (aihola)](https://aihola.com/article/rsl-1-0-ai-licensing-standard). Secondary. Checked 2026-10-22 (via search summary).
[^digiday-ilc]: [Yahoo becomes first licensee of Spotify-like collective AI content licensing model (Digiday, 12 November 2026)](https://digiday.com/media/yahoo-becomes-first-licensee-of-spotify-like-collective-ai-content-licensing-model/). Secondary. Checked 2026-12-07.
[^core-terms]: [CORE terms](https://core.ac.uk/terms). Primary. Page returned HTTP 403; read through a search summary only. Checked 2026-10-22.
[^cc-faq]: [Common Crawl FAQ](https://commoncrawl.org/faq). Primary. Checked 2026-10-22.
[^cc-aol]: [Common Crawl accused of feeding paywalled content to AI companies (AOL)](https://www.aol.com/articles/common-crawl-accused-feeding-paywalled-184021524.html). Secondary. Checked 2026-10-22 (via search summary).
[^europeana-fair]: [Europeana fair use policy](https://europeana.atlassian.net/wiki/spaces/EF/pages/2704146433). Primary. Checked 2026-10-22.
[^europeana-terms]: [Europeana terms of use](https://www.europeana.eu/rights/terms-of-use). Primary. Checked 2026-10-22 (via search summary).
[^arxiv-bulk]: [arXiv bulk data access](https://info.arxiv.org/help/bulk_data.html). Primary. Checked 2026-10-22.
[^ia-faq]: [FAQ: Publishers blocking the Wayback Machine (Internet Archive)](https://help.archive.org/help/faq-publishers-blocking-the-wayback-machine/). Primary. Checked 2026-10-22.
[^coar-dwb]: [Dealing With Bots (COAR)](https://dealing-with-bots.coar-repositories.org/). Primary. Checked 2026-10-22.
[^tno-gptnl]: [Large dataset from news organisations for GPT-NL (TNO)](https://www.tno.nl/en/newsroom/2025/07/large-dataset-news-organizations-dutch/). Primary. Checked 2026-10-22 (via search summary).
[^lds]: [European Language Data Space](https://language-data-space.ec.europa.eu/about_en). Primary. Checked 2026-10-02, not rechecked.
[^eosc]: [EOSC Federation](https://eosc.eu/building-the-eosc-federation). Primary. Checked 2026-10-02, not rechecked.
[^brookings]: [Same gatekeepers, new tollbooths (Brookings)](https://www.brookings.edu/articles/same-gatekeepers-new-tollbooths-in-the-ai-content-licensing-market/). Study. Checked 2026-10-02, not rechecked.
[^counter-bots-news]: [COUNTER bot list update (COUNTER)](https://www.countermetrics.org/?p=3763). Primary. Checked 2026-10-22 (via search summary).
[^created-by-humans]: [Created by Humans launches AI rights platform for authors (Publishers Weekly)](https://www.publishersweekly.com/pw/print/20250120/96846-created-by-humans-launches-ai-rights-platform-for-authors.html). Secondary. Listed earlier under Further reading without a check date.
[^irus]: [How IRUS excludes robots and rogue usage (Jisc)](https://irus.jisc.ac.uk/r5/us/about/policies/robots/). Primary. Checked 2026-10-22. Cited in [COUNTER agent metrics](../solutions/technical/measuring-bot-traffic/counter-agent-metrics.md).
[^datenraum]: [Datenraum Kultur, Fraunhofer FIT](https://www.fit.fraunhofer.de/en/business-areas/human-centered-engineering-and-design/HCED_Research/datenraum-kultur.html). Primary. Checked 2026-10-02, not rechecked.
