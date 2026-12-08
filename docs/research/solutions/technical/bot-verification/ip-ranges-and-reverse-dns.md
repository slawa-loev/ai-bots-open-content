---
summary: "A host checks a request that claims to come from a known crawler against the address ranges the operator publishes and against the name that reverse DNS gives for the address."
control: host
effort: change-config
step: used-by-hosts
effect: stated
acts_on: [polite, disguised]
openness: {}
outcomes: [fortress, shared-defence]
side_effects: medium
---
# Published IP ranges and reverse DNS

Family: [Bot verification](README.md) · Last checked: 2026-12-01
Also in: none

## What it is

The older way to check a crawler. The operator publishes the address ranges its crawler uses, for example `openai.com/gptbot.json` or Google's `googlebot.json`. A site compares the source address of a request with the list. With reverse DNS, the site looks up the name behind the address (`googlebot.com`, `search.msn.com`, `applebot.apple.com` and others) and checks that it belongs to the operator. Google documents `googlebot.com` and `google.com`; the other domain names are unverified.

Neither method is cryptographic. Both link a request loosely to an operator.

## Problems it addresses

- [Knowing who is there](../../../problems.md#knowing-who-is-there): a request that claims to be a known crawler can be checked against the operator's own ranges.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Operator documentation, not a standard | Google says to verify Googlebot[^google-wba] by reverse DNS and its IP ranges. |
| Built | Yes | Operators publish ranges as JSON files. OpenAI's bots page[^openai-bots] links range files for its crawlers (checked 2026-10-22). |
| Used by hosts | Yes, by choice and by vendor default, as a method hosts and CDNs apply. No count of hosts found. | |
| Followed by bots | Not applicable. The operator publishes the ranges, and the bot does not choose to follow them. | |

## Effect

**Stated.** We found no count of spoofed requests. The closest public figure is Trakkr's[^trakkr] vendor data: 5.7% of checkable `GPTBot` requests failed verification (1 August to 14 October 2026), a different sample ([U43](../../../claims.md)). Also found: an OpenAI community thread[^openai-community] on stale GPTBot ranges and a June 2026 report of a spoofed OAI-SearchBot campaign, both anecdotal and not opened for this check.

Acts on: polite bots and bots that disguise themselves. A request that claims to be a known crawler is checked against the operator's own ranges, so a real crawler can be told apart from an imitator. A check by range says nothing about behaviour or purpose.

Openness: none. A check by range only shows whether a bot is who it claims to be. Any limit comes from the blocking rule that uses the identity.

## Incentives

- **Hosts:** cheap to run, with no change on the bot side.
- **Bot operators:** publishing ranges lets a legitimate crawler be told apart from imitators. Keeping the ranges current is work for the operator. Why operators publish them: not found beyond this.

## Limits and side effects

- Ranges go stale.
- Spoofed user agents are reported in practice (see the anecdotal reports above). A host that trusts the user agent alone can be fooled.
- Reverse DNS is better than a bare list, but still not cryptographic.
- A check by range says nothing about behaviour or purpose.

## Related

- A cryptographic check: [web-bot-auth.md](web-bot-auth.md). Google still says to verify Googlebot by reverse DNS and ranges, even though some Google-Agent requests are signed.
- Lists of known bots built on user agents: [bot-registries.md](bot-registries.md).
- Blocking whole cloud address ranges is a separate defence with its own side effects: [blocking and throttling](../blocking-and-throttling/README.md).

[^google-wba]: [Google, Web Bot Auth](https://developers.google.com/crawling/docs/crawlers-fetchers/web-bot-auth). Primary. Checked 2026-10-06, not rechecked.
[^openai-bots]: [OpenAI crawlers](https://developers.openai.com/api/docs/bots). Primary. Checked 2026-10-22.
[^trakkr]: [Trakkr, security data](https://trakkr.ai/data/security?lens=probe). Secondary (vendor data). Checked 2026-12-01.
[^openai-community]: [OpenAI Developer Community (OpenAI)](https://community.openai.com/). Secondary. Checked 2026-12-02.
