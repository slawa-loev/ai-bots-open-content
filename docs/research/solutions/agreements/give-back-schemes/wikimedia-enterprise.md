---
summary: A paid service from the Wikimedia Foundation that gives large users of Wikipedia data a service level and high volume.
control: needs-bots
effort: sign-contract
step: followed-by-bots
effect: stated
acts_on: [polite]
openness: {service: shifts}
outcomes: []
side_effects: low
---
# Wikimedia Enterprise

Family: [Give-back schemes](README.md) · Last checked: 2026-10-22
Also in: [Data dumps](../../technical/bulk-downloads/data-dumps.md) (the free dumps and the Kaggle copy)

## What it is
A paid service from the Wikimedia Foundation for big users of Wikipedia data. The Enterprise API comes in forms (on demand, snapshots, streams) with a service level and high volume. Small users keep free dumps under fair use. The Foundation urges AI firms to stop scraping and use the paid API[^alternativeto-wikimedia] and explains the cost of "free"[^wmf-2026]. Partners named by The Register[^register] (16 Jan 2026): Amazon, Google and Meta as existing partners, and Ecosia, Microsoft, Mistral AI, Perplexity, Pleias and ProRata as new ones, signed "in the last year". Fees are not disclosed. The Foundation's July 2026 post[^wmf-2026] names no customers and says income from Enterprise is capped at 30% of the Foundation's annual revenue. Nonprofits, volunteers and smaller commercial reusers get free access. In April 2025 structured Wikipedia JSON also went to Kaggle to discourage scraping[^siliconangle].

## Problems it addresses
- [Cost](../../../problems.md#cost): big users pay for the load they cause.
- [Nothing comes back](../../../problems.md#nothing-comes-back).
- [Load](../../../problems.md#load): the paid service is built to keep AI traffic off the reader site.

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes: a documented service | Meta-Wiki[^wme-meta], FAQ[^wme-faq] |
| Built | Yes | Same |
| Used by hosts | Yes, by choice. Wikimedia runs it | Same |
| Followed by bots | Yes, they say so. Nine AI and search companies are named as partners (see above), as of January 2026. The rest of the AI crawl: Not found. In July 2026 the Foundation said it "has begun rate-limiting large-scale reusers" | The Register[^register], Wikimedia Foundation[^wmf-2026] |

## Effect

**Stated.** The Foundation says "it's working" and that Enterprise "has fully repaid its initial investment" (its own claim, 16 Jul 2026[^wmf-2026]). It reports no measured drop in scraping and no load figures. Wikimedia and Read the Docs (by blocking) are the only cases with reported success that were found.

Acts on: bots that take the paid service. The nine named partners pay for the API, and the Foundation urges AI firms to stop scraping and use it. Whether scrapers that do not pay behave differently is not reported.

Openness: shifts service. Heavy machine use goes to a paid API, so who pays for the server's answers changes. Rights and availability stay as they are.

## Incentives
- **Hosts:** money for the largest users, free access for everyone else.
- **Bot operators:** a service level, volume and a stable feed instead of scraping, and "preferential access". The program was designed for "a very small handful of heavy for-profit users" (source not found).

## Limits and side effects
- It fits a host with a large brand and a large load.
- A bulk file alone did not stop scraping elsewhere (Project Gutenberg). The Wikimedia case combines free dumps, a paid tier and discouragement.

## Related
- [Data dumps](../../technical/bulk-downloads/data-dumps.md).
- [GPT-NL compensation](gpt-nl-compensation.md) and [requester pays and metered access](requester-pays-and-metered-api.md).

## Further reading
- [How crawlers impact the operations of the Wikimedia projects (Wikimedia Diff)](https://diff.wikimedia.org/2025/04/01/how-crawlers-impact-the-operations-of-the-wikimedia-projects/)
- [Wikimedia Enterprise brings Amazon, Meta and Microsoft into paid access (TechInformed)](https://techinformed.com/wikimedia-enterprise-brings-amazon-meta-and-microsoft-into-paid-wikipedia-data-access/). Secondary. Checked 2026-10-02, not rechecked.

[^alternativeto-wikimedia]: [Wikimedia urges AI firms to stop scraping and use paid Enterprise API (AlternativeTo)](https://alternativeto.net/news/2025/11/wikimedia-urges-ai-firms-to-stop-scraping-its-content-and-to-use-its-paid-enterprise-api). Secondary. Checked 2026-10-02, not rechecked.
[^wmf-2026]: [The cost of 'free': How Wikimedia Enterprise protects Wikipedia in the AI era](https://wikimediafoundation.org/news/2026/07/16/wikimedia-enterprise-protecting-wikipedia-ai/). Primary. Checked 2026-10-22.
[^register]: [Wikimedia's 25th birthday gift (The Register)](https://www.theregister.com/2026/01/16/wikimedia_25_ai_partner_access/). Secondary. Checked 2026-10-22.
[^siliconangle]: [Wikipedia offers AI developers its article data on Kaggle to stop automated scraping (SiliconANGLE)](https://siliconangle.com/2025/04/17/wikipedia-offers-ai-developers-article-data-kaggle-stop-automated-scraping/). Secondary. Checked 2026-10-02, not rechecked.
[^wme-meta]: [Wikimedia Enterprise (Meta-Wiki)](https://meta.wikimedia.org/wiki/Wikimedia_Enterprise). Primary. Checked 2026-10-02, not rechecked.
[^wme-faq]: [Wikimedia Enterprise FAQ (Meta-Wiki)](https://meta.wikimedia.org/wiki/Wikimedia_Enterprise/FAQ). Primary. Checked 2026-10-02, not rechecked.
