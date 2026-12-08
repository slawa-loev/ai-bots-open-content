---
summary: "COAR, the body of the open access repository community, surveyed bot problems and published advice on defences."
control: host
effort: change-config
step: built
effect: untested
acts_on: []
openness: {}
outcomes: []
side_effects: low
---
# Repository community: COAR

Family: [Sector positions](README.md) · Last checked: 2026-12-01

## What it is
COAR (Confederation of Open Access Repositories) is the main body of the repository community. It ran a survey in April 2025 and published the report[^coar-survey-report] on 3 June 2025. It received 66 responses, and "over 90% of survey respondents indicated their repository is encountering aggressive bots, usually more than once a week" (checked against the PDF on 2026-10-22). COAR launched an AI Bots and Repositories Task Force[^coar-taskforce] in July 2025. Its output is the Dealing with Bots[^coar-dwb] site, a "resource-in-development" that says there is "no silver bullet". Its strategies page[^dealing-strategies] lists nine strategies: robots.txt, terms of service, monitoring traffic, repository system upgrade, network firewall, web application firewall, infrastructure upgrade, rate limiting and proof of work (checked 2026-12-01). The site states no launch date; a CNI notice[^cni-coar] places its announcement in January 2026 (secondary; seen only through a search summary). It does not mention RSL, aipref or TDMRep. So the community treats bots as a load problem and sets no machine-readable terms signals. It notes that robots.txt is "being circumvented or ignored by a growing number of bots".

A pilot of protective measures was announced in a COAR news item of 19 January 2026[^coar-pilot]: the pilot is announced, with no sign that it started (site checked 2026-12-01). The Dealing with Bots site shows no pilot, recruitment or log sharing. Earlier notes dated the site's launch to September 2026 from its footer date, but that is a build time, not a launch date ([U55](../../../claims.md)).

Repositories already swap blocking rules informally, an early form of a shared bot list. As of 2026-10-03 the task force has published no bot registry or trust-marker standard.

## Problems it addresses
- [Load](../../../problems.md#load): shared advice on defences.
- [Losing sight](../../../problems.md#losing-sight).

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Advice on a website; no standard | Dealing with Bots[^coar-dwb] |
| Built | The site is live; it states no launch date. The pilot was announced in January 2026; no sign it started (site checked 2026-12-01) | COAR, 19 Jan 2026[^coar-pilot] |
| Used by hosts | Not found: no count of repositories applying the advice | |
| Followed by bots | Not applicable | |

## Effect

**Untested.** We found no written source on whether it reduces load.

Acts on: no visitors. The site is advice to hosts, and it stops or changes no request by itself.

Openness: none. The site is advice to repositories, and it sets no terms and no limits by itself.

## Incentives
- **Hosts:** a shared answer to a common load problem.
- **Bot operators:** not addressed. The site is advice to hosts only.

## Limits and side effects
- It does not cover machine-readable terms or signals, apart from advice to publish terms of service.

## Related
- [Blocking and throttling](../../technical/blocking-and-throttling/README.md): the defences the site covers.
- [Library positions](library-positions.md).

## Further reading
- [COAR AI bots topic page](https://coar-repositories.org/topic/ai-bots/)
- [Are Bots Re-Shaping Open Access? (OS Policy Observatory, UVic)](https://ospolicyobservatory.uvic.ca/ai-bots-open-access/)
- [Dealing with bots (Digital Repository of Ireland summary)](https://dri.ie/news/dealing-with-bots/)

[^coar-survey-report]: [Report of the COAR Survey on AI Bots, June 2025 (PDF)](https://coar-repositories.org/wp-content/uploads/2025/06/Report-of-the-COAR-Survey-on-AI-Bots-June-2025-1.pdf). Study. Checked 2026-10-03, not rechecked (the date and the 90% figure were confirmed from COAR's topic page, 2026-10-22).
[^coar-taskforce]: [COAR launches AI Bots and Repositories Task Force](https://coar-repositories.org/news-updates/coar-launches-ai-bots-and-repositories-task-force/). Primary. Checked 2026-10-03, not rechecked (COAR's topic page dates it 16 July 2025; earlier notes said 15 July).
[^coar-dwb]: [Dealing With Bots: A COAR Resource for Repository Managers](https://dealing-with-bots.coar-repositories.org/) and its [strategies page](https://dealing-with-bots.coar-repositories.org/strategies/). Primary. Checked 2026-12-01.
[^dealing-strategies]: [Dealing With Bots, strategies page (COAR)](https://dealing-with-bots.coar-repositories.org/strategies/). Primary. Checked 2026-10-22.
[^cni-coar]: [Dealing with AI bots: COAR website (CNI news)](https://www.cni.org/news/dealing-with-ai-bots-coar-website). Secondary. Checked 2026-12-02, page not reachable.
[^coar-pilot]: [Mitigating the impact of AI bots (COAR)](https://coar-repositories.org/news-updates/mitigating-the-impact-of-ai-bots/). Primary. Checked 2026-12-01.
