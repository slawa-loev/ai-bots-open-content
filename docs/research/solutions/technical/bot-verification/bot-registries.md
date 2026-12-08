---
summary: "A bot registry is a list of known bots with their names, user agents, operators and blocking rules, which a host uses to cross-check who a request claims to be."
control: host
effort: run-service
step: used-by-hosts
effect: untested
acts_on: [polite, disguised]
openness: {}
outcomes: [shared-defence]
side_effects: low
---
# Bot registries

Family: [Bot verification](README.md) · Last checked: 2026-10-22
Also in: [Bot lists for statistics](../measuring-bot-traffic/bot-lists-for-statistics.md) (using lists to exclude bots from usage numbers)

## What it is

A registry is a list of known bots: names, user agents, operators and the rules for blocking them. A host uses it to cross-check who a request claims to be. This file covers the identity use. The statistics use is in the file linked above.

Two registries are in use:

- **Known Agents** (called Dark Visitors until 3 Feb 2026, Known Agents announcement[^known-agents-rename]). A bot registry that also generates robots.txt rules. See Known Agents[^known-agents] and its plugin page[^known-agents-plugin].
- **Cloudflare's verified-bots list**. A list of bots that Cloudflare treats as verified. See [cloudflare-verified-bots.md](cloudflare-verified-bots.md) and the verified bots documentation[^cf-verified].

## Problems it addresses

- [Knowing who is there](../../../problems.md#knowing-who-is-there): a list to cross-check claimed identities.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | No. Each list has its own format. | |
| Built | Yes | Known Agents and Cloudflare's list, above. |
| Used by hosts | Yes, by choice and by vendor default. By choice for Known Agents users. By vendor default for Cloudflare customers. | No counts of hosts found for either (searched 2026-10-22). |
| Followed by bots | Not applicable. The registry is a host-side tool. | |

## Effect

**Untested.** No measurement of how accurate either list is. Searched 2026-10-22.

Acts on: polite bots and bots that disguise themselves. A host cross-checks a claimed identity against the list, so it can tell a bot that says who it is from an impostor using a listed bot's name. A list of names says nothing about behaviour.

Openness: none. A list of names only helps check who a bot is. Any limit comes from the blocking rule that uses the list.

## Incentives

- **Hosts:** a ready-made list saves each host from building its own. COAR's Dealing With Bots[^coar-dwb] resource is aimed at repository managers. It was not checked whether it records rule-swapping between repositories, so that claim is unverified.
- **Bot operators:** being listed as verified can mean being let through. What it takes to be listed at Cloudflare: honest self-identification and non-abusive behaviour, see [cloudflare-verified-bots.md](cloudflare-verified-bots.md).

## Limits and side effects

- Both registries are run by companies, so "known good" is a vendor's call.
- There is no neutral, community-run registry, for example under COAR or GÉANT. No shared Dutch bot registry or allow-list was found. In the COAR material checked in October 2026, no bot registry or trust-marker standard was found. This is an absence claim, not rechecked on 2026-10-22.
- A list of names says nothing about behaviour.

## Related

- The stronger checks: [web-bot-auth.md](web-bot-auth.md), [ip-ranges-and-reverse-dns.md](ip-ranges-and-reverse-dns.md).
- Using the same lists to filter statistics: [bot-lists-for-statistics.md](../measuring-bot-traffic/bot-lists-for-statistics.md).
- Cloudflare's signed agents, now part of verified bots: [web-bot-auth.md](web-bot-auth.md).

## Further reading

- [What Is Dark Visitor? User Agent and Robots.txt Blocking, Known Agents](https://knownagents.com/agents/dark-visitor).
- [Dealing With Bots, a COAR resource for repository managers](https://dealing-with-bots.coar-repositories.org/).

[^known-agents-rename]: [Dark Visitors is now Known Agents, 3 Feb 2026](https://knownagents.com/posts/dark-visitors-is-now-known-agents). Primary. Checked 2026-10-22.
[^known-agents]: [Known Agents (formerly Dark Visitors)](https://darkvisitors.com/). Primary. Checked 2026-10-02, not rechecked.
[^known-agents-plugin]: [Known Agents (formerly Dark Visitors), WordPress plugin page](https://wordpress.org/plugins/dark-visitors/). Primary. Checked 2026-10-02, not rechecked.
[^cf-verified]: [Verified bots, Cloudflare bot solutions docs](https://developers.cloudflare.com/bots/concepts/bot/verified-bots/). Primary. Checked 2026-10-02, not rechecked.
[^coar-dwb]: [COAR, Dealing with Bots](https://dealing-with-bots.coar-repositories.org/). Primary. Checked 2026-10-22.
