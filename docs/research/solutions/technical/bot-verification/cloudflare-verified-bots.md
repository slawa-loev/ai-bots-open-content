---
summary: "Cloudflare's verified bots programme puts an operator on a global allowlist when it identifies itself honestly and behaves, so that Cloudflare customers can treat it by rule."
control: vendor
effort: change-config
step: followed-by-bots
effect: untested
acts_on: [polite, disguised]
openness: {}
outcomes: [vendor-rules]
side_effects: medium
---
# Cloudflare verified bots (BotBase)

Family: [Bot verification](README.md) · Last checked: 2026-10-22
Also in: none

## What it is

A vendor programme, not a standard. An operator applies through the BotBase form in the Cloudflare dashboard. If Cloudflare accepts it, the bot goes on a global allowlist and Cloudflare customers can treat it by rule. Cloudflare's documentation[^cf-verified] gives two bars:

1. **Honest self-identification**, by a [Web Bot Auth](web-bot-auth.md) signature, a published IP list with a stable user agent, or reverse DNS. Validation is by Web Bot Auth or IP.
2. **Non-abusive behaviour**: obeys robots.txt and crawl directives, keeps reasonable request rates, does not evade site owner preferences.

A breach removes the service from the allowlist. The documentation's examples include an IP set not used only by the service and an AI crawler that ignores the robots.txt crawl-delay.

Since 1 Jul 2026 the documentation[^cf-signed-docs] treats "signed agents" as verified bots too. A BotBase field tells them apart:

- **Direct:** one narrow operator.
- **Intermediary:** an agentic service many end users operate, so the operator and the end user differ. Cloudflare says it is experimenting with the `Forwarded` header (RFC 7239; see the Cloudflare docs[^cf-verified]) to pass end-user information on.

Site owners classify verified bots by behaviour (for example Search, Agent, Training) and set block or allow policies. Cloudflare Radar has a directory of verified bots and agents.

## Problems it addresses

- [Knowing who is there](../../../problems.md#knowing-who-is-there): a vetted name for the operator.
- [Getting rules followed](../../../problems.md#getting-rules-followed): listing depends on obeying robots.txt, and a breach removes it.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | No. Vendor documentation. | The Cloudflare docs above. |
| Built | Yes | Running at Cloudflare. |
| Used by hosts | Yes. By vendor feature for Cloudflare customers. The page does not state the current default, and says verified bots were historically excluded from default bot configurations. | The docs give no total number of verified bots or customers using the rules (checked 2026-10-22). |
| Followed by bots | Yes, they say so. Operators apply to be listed, so they accept the two bars. How many is not stated. | Cloudflare docs. A figure of "19 verified AI agents, 84%" is unverified: see [user-driven-agents.md](user-driven-agents.md). |

## Effect

**Untested.** No independent measurement of how well the listing separates good from bad bots. Searched 2026-10-22.

Acts on: polite bots and bots that disguise themselves. Operators that meet the two bars are listed and let through, and a breach removes a service from the allowlist, for example an IP set not used only by the service. Verification confirms the operator, not each end user.

Openness: none. The listing only confirms who an operator is. Any limit comes from the blocking rule that uses the list.

## Incentives

- **Hosts:** a ready-made list and rules, with no per-bot work. The vendor decides who is on it.
- **Bot operators:** being listed means being let through by Cloudflare's customers. The cost is meeting the two bars and staying within them. Whether the listing changes how operators behave: not found.

## Limits and side effects

- One company decides what "verified" means, and the listing only helps hosts behind that company.
- Verification confirms the operator, not each end user. For intermediary agents the user stays hidden unless `Forwarded` is adopted. It is an experiment.
- Cloudflare says it vets behaviour, but no published audit of how often it removes a bot was found.

## Related

- Signatures used to validate: [web-bot-auth.md](web-bot-auth.md).
- Other registries: [bot-registries.md](bot-registries.md).
- Platforms acting for users: [user-driven-agents.md](user-driven-agents.md).

## Further reading

- [Cloudflare Radar, verified bots and agents directory](https://radar.cloudflare.com/verified-bots).
- [The age of agents: cryptographically recognizing agent traffic, Cloudflare blog, 28 Aug 2025](https://blog.cloudflare.com/signed-agents/). Primary. Checked 2026-10-22.

[^cf-verified]: [Verified bots, Cloudflare bot solutions docs](https://developers.cloudflare.com/bots/concepts/bot/verified-bots/). Primary. Checked 2026-10-22.
[^cf-signed-docs]: [Signed agents, Cloudflare bot solutions docs](https://developers.cloudflare.com/bots/concepts/bot/signed-agents/). Primary. Checked 2026-10-22.
