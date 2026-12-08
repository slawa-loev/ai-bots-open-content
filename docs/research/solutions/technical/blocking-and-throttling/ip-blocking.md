---
summary: "A host blocks requests from the address ranges that scrapers use, most often those of large cloud providers."
control: host
effort: change-config
step: used-by-hosts
effect: untested
acts_on: [naive]
openness: {service: restricts}
outcomes: [fortress]
side_effects: high
---
# IP blocking

Family: [Blocking and throttling](README.md) · Last checked: 2026-10-22

## What it is

A host blocks requests from address ranges that scrapers use, most often the ranges of large cloud providers. It is cheap to set up. Allow-lists work the other way: only listed addresses get through.

## Problems it addresses

- [Load](../../../problems.md#load)
- [Caught in the net](../../../problems.md#caught-in-the-net) (as a side effect)

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | No | |
| Built | Yes: firewalls, web servers, CDNs | |
| Used by hosts | Yes, by choice, as a last resort. SourceHut blocked whole Google Cloud and Azure ranges in 2025. | The Register[^sourcehut-register], SourceHut blog[^sourcehut-users] |
| Followed by bots | Not applicable | |

## Effect

**Untested.** It does not stop scrapers on residential proxies (see [README](README.md#analysis)).

Acts on: naive bots that run from cloud address ranges. Scrapers that rotate cloud addresses are caught and those that use home connections are not.

Openness: restricts service. Requests from blocked address ranges get no answer. Rights and availability stay as they are.

## Incentives

- **Hosts:** low effort, immediate effect. Hosts use it when other measures fail.
- **Bot operators:** scrapers that rotate cloud addresses are caught. Those that use home connections are not.

## Limits and side effects

- **SourceHut (March 2025).** The incident on git.sr.ht "resolved after 168h 30m of downtime" (17 to 24 March 2025). SourceHut "unilaterally blocked several cloud providers, including GCP and Azure" (SourceHut status[^sourcehut]).
- **Collateral damage:** blocks research tools and CI that run on the same clouds. Low effort, wide impact (unverified: no source found for the collateral claim).
- **Residential proxies** make IP blocking and IP allow-lists useless, because the traffic comes from ordinary home addresses. LWN (10 July 2026)[^lwn-2026] reports millions of addresses, each used two or three times. Google's threat intelligence group disrupted the IPIDEA proxy network[^google-proxy] in January 2026; its post links the network to botnets and espionage and does not mention scrapers.

## Related

- [Rate limits](rate-limits.md): per-address and per-prefix counting
- [CDN bot management](cdn-bot-management.md)
- [Web Bot Auth](../bot-verification/web-bot-auth.md): identity that does not depend on the address

## Further reading

- [FOSS infrastructure is under attack by AI companies (LibreNews)](https://thelibre.news/foss-infrastructure-is-under-attack-by-ai-companies/)

[^sourcehut-register]: [AI crawlers haven't learned to play nice with websites (The Register)](https://www.theregister.com/2025/03/18/ai_crawlers_sourcehut/). Secondary. Checked 2026-10-02, not rechecked.
[^sourcehut-users]: [You cannot have our users' data (SourceHut)](https://sourcehut.org/blog/2025-04-15-you-cannot-have-our-users-data/). Primary. Checked 2026-10-02, not rechecked.
[^sourcehut]: [git.sr.ht outage due to LLM crawlers (SourceHut status)](https://status.sr.ht/issues/2025-03-17-git.sr.ht-llms/). Primary. Checked 2026-10-22.
[^lwn-2026]: [An update on the scraper situation (LWN)](https://lwn.net/Articles/1081915/). Secondary. Checked 2026-10-22.
[^google-proxy]: [Disrupting the largest residential proxy network (Google Cloud, 28 January 2026)](https://cloud.google.com/blog/topics/threat-intelligence/disrupting-largest-residential-proxy-network). Primary. Checked 2026-10-22.
