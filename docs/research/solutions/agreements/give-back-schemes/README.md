# Give-back schemes

Category: [Agreements](../README.md) · Last checked: 2026-10-22

## What this family does
Give-back schemes say what a user returns for using open content: money, credit, a contribution, or hosting. They are about reciprocity, not about access control. Some are run by a host, some by a model builder, and one is a framework from Creative Commons.

## Solutions
| Solution | Problems | Highest step reached | Where it is used |
|----------|----------|----------------------|------------------|
| [GPT-NL compensation tracks](gpt-nl-compensation.md) | [Nothing comes back](../../../problems.md#nothing-comes-back) | Built (first release Feb 2026)[^gptnl-release] | GPT-NL, with KB and NDP Nieuwsmedia as contributors |
| [Wikimedia Enterprise](wikimedia-enterprise.md) | [Cost](../../../problems.md#cost), nothing comes back, [load](../../../problems.md#load) | Followed by bots (nine AI and search companies named as partners, Jan 2026)[^register] | Wikimedia |
| [CC Signals as a give-back scheme](cc-signals-reciprocity.md) | Nothing comes back, [setting the rules](../../../problems.md#setting-the-rules) | Used by hosts (two pilots, no adoption figures)[^cc-implementations][^cc-may-2026] | Creative Commons pilots with Mozilla Data Collective and the RSL Collective |
| [SCOSS and pooled funds](scoss-funds.md) | Nothing comes back, cost | Built | SCOSS funding calls[^scoss] |
| [Hosting a mirror](in-kind-mirrors.md) | Cost, nothing comes back | Built | Wikimedia dump mirrors[^wmf-dumps] |
| [Requester pays and metered access](requester-pays-and-metered-api.md) | Cost, nothing comes back | Used by hosts | arXiv,[^arxiv-s3] OpenAlex[^openalex-pricing] |

## Analysis
- **Who uses it.** All by choice of the host or model builder. None is a default set by a vendor. Only Wikimedia shows paying AI customers (Amazon, Google, Meta, Microsoft, Mistral, Perplexity and others, January 2026).[^register]
- **Do bots follow it?** Only where the bot operator is a party: GPT-NL's contributors and Wikimedia Enterprise customers. No evidence that any crawler reads CC Signals (checked 2026-10-22 against operator pages).[^cc-bots-not-found] CC Signals is still in design and pilot.[^cc-may-2026]
- **What is the effect?** GPT-NL has not yet paid out and no revenue figures were found.[^gptnl-no-revenue] Wikimedia says Enterprise has repaid its investment and is "working", but reports no measured drop in scraping (its own claims, July 2026).[^wmf-2026]
- **Incentives.** Hosts want money or credit. Operators give back where it buys service (Wikimedia) or clean data (GPT-NL). A share of net revenue only pays if the model earns.[^annex6] This is a judgement, not a measurement.
- **Missing.** A way for a host to ask for credit or contribution that any bot can read and that can be checked. RSL has `attribution` and `contribution` types[^rsl] and CC Signals names the same ideas;[^cc-intro] neither is shown to be followed.[^rsl-bots-not-found]

## For the gateway
Give-back is configurable per provider and collection: free, attribution, contribution, fee or in kind. It is recorded in the ledger and buys no rights and no technical advantage ([doc 09](../../../../gateway/09-target-architecture.md)). Research organisations under DSM Art. 3 need no give-back, because their right does not depend on it (Art. 7). Contribution scales with volume. SURF's channel costs can be covered by give-back or by making the largest downloaders pay transfer costs, as arXiv does.

## Further reading
- [Reciprocity in the Age of AI (Creative Commons)](https://creativecommons.org/2025/04/02/reciprocity-in-the-age-of-ai/)

[^gptnl-release]: [Netherlands moves GPT-NL from lab to live (Computer Weekly)](https://www.computerweekly.com/news/366642524/Netherlands-moves-GPT-NL-from-lab-to-live-first-pilots-under-way). Secondary. Checked 2026-10-02, not rechecked.
[^register]: [Wikimedia's 25th birthday gift (The Register, 16 Jan 2026)](https://www.theregister.com/2026/01/16/wikimedia_25_ai_partner_access/). Secondary. Checked 2026-10-22.
[^cc-implementations]: [CC Signals Implementations (Creative Commons)](https://creativecommons.org/cc-signals/cc-signals-implementations/). Primary. Checked 2026-10-22.
[^cc-may-2026]: [From Signals to Infrastructure (Creative Commons, 13 May 2026)](https://creativecommons.org/2026/05/13/from-signals-to-infrastructure-strengthening-the-commons-for-the-ai-era/). Primary. Checked 2026-10-22.
[^cc-intro]: [Introducing CC Signals: A New Social Contract for the Age of AI (Creative Commons, 25 June 2025)](https://creativecommons.org/2025/06/25/introducing-cc-signals-a-new-social-contract-for-the-age-of-ai/). Primary. Checked 2026-10-22.
[^scoss]: [SCOSS current funding calls](https://scoss.org/how-it-works/current-funding-calls/). Primary. Checked 2026-10-22.
[^wmf-dumps]: [Wikimedia dump mirrors (Meta-Wiki)](https://meta.wikimedia.org/wiki/Mirroring_Wikimedia_project_XML_dumps). Primary. Checked 2026-10-22.
[^arxiv-s3]: [bulk_data_s3 (arXiv info)](https://info.arxiv.org/help/bulk_data_s3.html). Primary. Checked 2026-10-22.
[^openalex-pricing]: [OpenAlex pricing (OpenAlex help, 11 Aug 2026)](https://help.openalex.org/hc/en-us/articles/24397762024087-Pricing). Primary. Checked 2026-10-22.
[^wmf-2026]: [The cost of 'free': How Wikimedia Enterprise protects Wikipedia in the AI era (Wikimedia Foundation, 16 Jul 2026)](https://wikimediafoundation.org/news/2026/07/16/wikimedia-enterprise-protecting-wikipedia-ai/). Primary. Checked 2026-10-22.
[^annex6]: [Annex 6 Revenue Sharing Mechanism (GPT-NL)](https://gpt-nl.nl/publish/pages/7064/annex_6_revenue_sharing_mechanism.pdf). Primary. Checked 2026-10-02, not rechecked.
[^rsl]: [Really Simple Licensing (RSL) 1.0 Specification (RSL Collective)](https://rslstandard.org/rsl). Primary. Checked 2026-10-22.
[^gptnl-no-revenue]: Not found. Searched 2026-10-22. Recorded in [GPT-NL compensation tracks](gpt-nl-compensation.md).
[^cc-bots-not-found]: Not found. Searched 2026-10-22. Recorded in [CC Signals as a give-back scheme](cc-signals-reciprocity.md).
[^rsl-bots-not-found]: Not found. Searched 2026-10-22. Recorded in [RSL payment terms](../paid-access/rsl-payment-terms.md).
