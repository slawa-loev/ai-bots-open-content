---
summary: "COUNTER's best practice on AI usage adds an optional access method for reporting content that AI systems accessed."
control: host
effort: run-service
step: specified
effect: untested
acts_on: []
openness: {}
outcomes: []
side_effects: low
---
# COUNTER agent metrics

Family: [Measuring bot traffic](README.md) · Last checked: 2026-12-01
Also in: [Bot lists for statistics](bot-lists-for-statistics.md) (which bots to count out or in)

## What it is
COUNTER is the standard that libraries and publishers use to report usage. Its best practice on AI usage[^counter-ai] applies to Release 5.1.1 of the Code of Practice. It was first published in April 2026 and updated on 30 June 2026. It adds an optional `Access_Method: Agent`, defined as "content and metadata accessed by an AI system". A platform reports it only when a report consumer asks, and must then report it against five AI metric types: `AI_Responses_Generated`, `Total_AI_Investigations`, `Unique_AI_Investigations`, `Total_AI_Requests` and `Unique_AI_Requests`. It applies to the platform, database, title and item reports.

Section 7.8 on robots was revised in 5.1.1. Malicious bots must still be excluded, and AI systems should be included in COUNTER reports as agent use, according to COUNTER's own summary[^counter-bot-repo]. Release 5.1.1[^counter-511] was published on 30 June 2026 (checked 2026-12-01). COUNTER also publishes a section on internet robots and crawlers[^counter-78].

IRUS, the usage statistics service of Jisc for UK repositories, has a policy on how it excludes robots and rogue usage[^irus]. The policy page says "last updated: January 2022" and does not mention `Access_Method: Agent` or AI. IRUS therefore excludes robots; no IRUS agent reporting was found.

## Problems it addresses
- [Losing sight](../../../problems.md#losing-sight): bots distort usage statistics, and a host cannot see how much of its traffic is agents.

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes | COUNTER best practice on AI usage[^counter-ai] adds `Access_Method: Agent` and five AI metric types (release 5.1.1, guidance of April 2026, updated 30 June 2026); best practice on AI usage[^counter-ai] |
| Built | Not found: any platform or repository reporting `Access_Method: Agent`. CASRAI's guide[^casrai-counter] names none (checked 2026-12-01). IRUS applies COUNTER's robot exclusion rules only. | CASRAI[^casrai-counter], IRUS robot policy[^irus], last updated January 2022 |
| Used by hosts | Not found. Searched 2026-10-22. | No COUNTER-style reporting of agent use by Dutch repositories, or anywhere else, was found as of 2026-10-22. |
| Followed by bots | Not applicable. This is the host's own reporting; bots take no part. | |

## Effect

**Untested.** Searched 2026-10-22.

Acts on: no visitors. It is the host's own reporting, and it counts agent use without stopping or changing any request.

Openness: none. It only counts agent use, and it limits nothing.

## Incentives
- **Hosts:** a repository gets numbers on agent use that it lacks today, and can report them in the format its funders and publishers already know. A repository sees user agents and IP addresses; per-client, per-purpose numbers need something that names the client, such as a token. Cost to hosts: Not found.
- **Bot operators:** none found. Bots are the subject of the numbers, not a party to them.

## Limits and side effects
- The numbers are only as good as the bot detection behind them. Disguised bots land in the human count; see [bot lists for statistics](bot-lists-for-statistics.md).
- The metric says how much agent use there is. It does not say who the agent was or for what purpose, unless the platform has that from elsewhere.

## Related
- [Bot lists for statistics](bot-lists-for-statistics.md): COUNTER-Bots, the list that feeds the counting.
- [Crawl-to-refer ratios](crawl-to-refer-ratios.md): the view from the CDN side.
- [Bot registries](../bot-verification/bot-registries.md): the identity side of the same lists.
- [Access records](../after-the-download/access-records.md): receipts and logs that could feed usage reports.

## Further reading
- [COUNTER Code of Practice Release 5.1 (published 5 May 2023, required from January 2025)](https://cop5.countermetrics.org/en/5.1/)
- [COUNTER Code of Practice Release 5.1.0.1, 14 January 2025 (PDF)](https://cop5.countermetrics.org/_/downloads/en/5.1.0.1/pdf/)

[^counter-ai]: [Best Practice on AI usage (COUNTER Metrics)](https://www.countermetrics.org/code-of-practice/best-practice/bp-ai/). Primary. Checked 2026-10-22.
[^counter-bot-repo]: [COUNTER's bot repository (COUNTER Metrics)](https://www.countermetrics.org/counter-bots/). Primary. Checked 2026-10-22.
[^counter-511]: [COUNTER Code of Practice Release 5.1.1](https://cop5.countermetrics.org/en/5.1.1/). Primary. Checked 2026-12-01.
[^counter-78]: [7.8 Internet Robots and Crawlers (COUNTER CoP R5 5.1.1)](https://cop5.countermetrics.org/en/5.1.1/07-processing/08-internet-robots-and-crawlers.html). Primary. Checked 2026-10-22.
[^irus]: [How IRUS excludes robots and rogue usage (Jisc)](https://irus.jisc.ac.uk/r5/us/about/policies/robots/). Primary. Checked 2026-10-22.
[^casrai-counter]: [COUNTER 5.1.1: Access_Method Agent and AI usage reporting (CASRAI)](https://www.casrai.org/guides/counter-5-1-1-access-method-agent-ai-usage-reporting). Secondary. Checked 2026-12-01.
