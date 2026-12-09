---
summary: "Lists of the user agents and addresses of bots let a host count bot traffic and exclude it from usage numbers."
control: host
effort: change-config
step: used-by-hosts
effect: untested
acts_on: []
openness: {}
outcomes: []
side_effects: low
---
# Bot lists for statistics

Family: [Measuring bot traffic](README.md) · Last checked: 2026-10-22
Also in: [Bot registries](../bot-verification/bot-registries.md) (identity: is this bot who it claims to be)

## What it is
To count bot traffic, a host needs a list of which user agents and addresses are bots. Three lists are in use or on offer. This file is about using them to count. Using them to check identity is the aspect of [bot registries](../bot-verification/bot-registries.md).

- **COUNTER-Bots[^counter-bots]** is a GitHub repository run by COUNTER. As of 1 July 2026 it lives in COUNTER's own GitHub account, as part of release 5.1.1, and includes a much larger set of bots drawn from `ai.robots.txt`, whatever their purpose. It serves two uses: to exclude bots from usage numbers, and to spot AI use. See also COUNTER's page on its bot repository[^counter-bot-repo].
- **ai.robots.txt[^ai-robots-txt]** is a community list of AI crawlers and robots to block. It ships ready-made files for robots.txt, Apache, Nginx, Caddy, HAProxy and lighttpd, and is built from `robots.json`. Its page shows about 4.2k stars and does not count users. COUNTER-Bots draws on it.
- **Known Agents[^known-agents]** (formerly Dark Visitors, renamed on 3 February 2026) is a bot registry that generates robots.txt rules and has a WordPress plugin[^known-agents-plugin]. It is one vendor's list.
- **Shared white-lists.** In an April 2025 survey[^coar-survey-tagteam], 66 COAR members reported using "a mix of approaches such as rate-limiting, firewall rules, robots.txt rules and shared white-lists". The survey summary does not say how the lists are shared. This is an early form of a shared bot list.

## Problems it addresses
- [Losing sight](../../../problems.md#losing-sight): usage statistics need to know which requests are bots.
- [Knowing who is there](../../../problems.md#knowing-who-is-there): the same lists serve identity checks.

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Partly. COUNTER's robot rules are specified; the lists are community or vendor files. | COUNTER 7.8[^counter-78] |
| Built | Yes. | COUNTER-Bots[^counter-bots]; Known Agents[^known-agents] |
| Used by hosts | Yes, by choice. Some repositories use shared white-lists (COAR survey, April 2025, 66 respondents, as reported by COAR). COUNTER-Bots is meant for any COUNTER-reporting platform; how many use it is Not found. | COAR survey report[^coar-survey-tagteam] |
| Followed by bots | Not applicable for counting. | |

## Effect

**Untested.** Lists catch declared bots; disguised bots are outside them.

Acts on: no visitors. A list matches the names bots declare, so it recognises bots that say who they are, and it stops or changes no request.

Openness: none. A list only helps to count bots, and it limits nothing.

## Incentives
- **Hosts:** a ready list saves each host from keeping its own. Not found beyond that.
- **Bot operators:** Not found.

## Limits and side effects
- A list is a list of names. Anyone can send any user-agent string, so a declared name proves nothing about who sent the request.
- Known Agents is run by one company. What counts as a bot there is that company's call.
- No neutral, community-run bot registry was found; see [bot registries](../bot-verification/bot-registries.md).

## Related
- [COUNTER agent metrics](counter-agent-metrics.md): the reporting that these lists feed.
- [Bot registries](../bot-verification/bot-registries.md): the identity aspect.

## Further reading
- [What Is Dark Visitor? User Agent & Robots.txt Blocking (Known Agents)](https://knownagents.com/agents/dark-visitor)
- [Dealing With Bots: A COAR Resource for Repository Managers](https://dealing-with-bots.coar-repositories.org/)

[^counter-bots]: [COUNTER-Bots GitHub repository](https://github.com/COUNTERMetrics/COUNTER-Bots). Primary. Checked 2026-10-02, not rechecked.
[^counter-bot-repo]: [COUNTER's bot repository (COUNTER Metrics)](https://www.countermetrics.org/counter-bots/). Primary. Checked 2026-10-22.
[^ai-robots-txt]: [ai.robots.txt (GitHub)](https://github.com/ai-robots-txt/ai.robots.txt). Primary. Checked 2026-10-22.
[^known-agents]: [Known Agents (formerly Dark Visitors)](https://darkvisitors.com/). Primary. Checked 2026-10-02, not rechecked.
[^known-agents-plugin]: [Known Agents plugin page (WordPress)](https://wordpress.org/plugins/dark-visitors/). Secondary. Checked 2026-10-02, not rechecked.
[^coar-survey-tagteam]: [Open repositories are being profoundly impacted by AI bots: results of a COAR survey (COAR, via TagTeam)](https://tagteam.harvard.edu/hub_feeds/119/feed_items/13712567). Secondary copy of a primary report. Checked 2026-10-22.
[^counter-78]: [7.8 Internet Robots and Crawlers (COUNTER CoP R5 5.1.1)](https://cop5.countermetrics.org/en/5.1.1/07-processing/08-internet-robots-and-crawlers.html). Primary. Checked 2026-10-22.
