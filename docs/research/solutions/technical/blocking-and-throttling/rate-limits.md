---
summary: "A host caps how many requests a client may make in a time window."
control: host
effort: change-config
step: used-by-hosts
effect: stated
acts_on: [polite, naive, people]
openness: {service: restricts}
outcomes: [shared-defence]
side_effects: medium
---
# Rate limits

Family: [Blocking and throttling](README.md) · Last checked: 2026-10-22
Also in: [Access passes](../access-passes/README.md) (a token can carry its own rate)

## What it is

A host caps how many requests a client may make in a time window. Platforms ship their own limits, and web servers such as nginx can add them at the edge. Some limits depend on who the client is: guests get a low cap, logged-in users a higher one. Dataverse also offers signed URLs: short-lived links that allow one action.

## Problems it addresses

- [Load](../../../problems.md#load)
- [Cost](../../../problems.md#cost)

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Platform settings, not a standard | Dataverse rate limiting guide[^dataverse-rate] |
| Built | Yes | Dataverse tiers; Zenodo search limits; nginx `limit_req` |
| Used by hosts | Yes, by choice. Zenodo set limits on its records search API on 25 November 2025: 30 requests per minute for everyone, at most 25 results per page for anonymous and 100 for authenticated requests. Whether DataverseNL or DANS switch the tiers on: not yet researched. | Zenodo blog, 25 November 2025[^zenodo-limits] |
| Followed by bots | Not applicable: limits are enforced, not requested. Zenodo says many automated systems "do not respect our rate limits and actively try to circumvent them" (January 2026). | Zenodo blog, 28 January 2026[^zenodo-jan] |

## Effect

**Stated.** Zenodo reports an average of about 180 requests per second across the platform, and peaks of 250 or more in working hours, from automated systems including AI harvesters (post of 28 January 2026). It says blocking and rate limiting alone are no longer enough.[^zenodo-jan] No before-and-after figures for the limits themselves.

Acts on: polite bots, naive bots and people. Zenodo's limit applies to everyone, and a researcher's batch script hits the same limit as a bot. Honest users are caught too. Bots that rotate addresses stay under the cap, so disguised bots are not stopped.

Openness: restricts service. The server answers only up to a set number of requests, for bots and people alike. Rights and availability stay as they are.

## Incentives

- **Hosts:** low cost, and the platform often has it built in. They also catch honest users, so hosts tune them with care.
- **Bot operators:** no reason to like them. Bots that rotate addresses spread load across many clients, so each stays under the cap (see [residential proxies](README.md#analysis)).

## Limits and side effects

- **Dataverse tiers.** `:RateLimitingDefaultCapacityTiers` sets a capacity per tier (tier 0 is guest, tier 1 and up are logged in). `:RateLimitingCapacityByTierAndAction` sets a capacity per command. A set of credentials can be given its own tier through configuration alone, with no new Dataverse code (Dataverse guide[^dataverse-rate]).
- **Dataverse signed URLs.** Short-lived and scoped to one action[^dataverse-tools], made for external tools.
- **Zenodo.** 30 requests/min on search, page size 25 anonymous or 100 authenticated. Before the limits, some automated clients made up to 500 requests per second (November 2025 post[^zenodo-limits]). It points bulk users to OAI-PMH (50 records per page, same 30/min limit) or the monthly metadata dumps. A cap of 10,000 records per query is in earlier notes but not in these posts: unverified.
- **Wikimedia.** On 2 March 2026 Wikimedia announced that from early April "higher limits will be applied to identified traffic, including authenticated requests". It gave the share of unidentified requests to its APIs as around 33% and said it needed to reduce that share.[^wm-api-limits]
- **Side effects:** a researcher's batch script hits the same limit as a bot.
- **Counters per server.** nginx `limit_req` counts in each server's own memory. Several servers need a shared counter store or the CDN's own rate limiting. Per-IP keys miss bots that rotate addresses, so a key per IP prefix is sometimes used.

## Related

- [CDN bot management](cdn-bot-management.md): rate limiting at the CDN
- [IP blocking](ip-blocking.md)
- [Access passes](../access-passes/README.md)
- [Data dumps](../bulk-downloads/data-dumps.md): the other half of what Zenodo and Dataverse offer

## Further reading

- [API Tokens and Authentication (Dataverse guides)](https://guides.dataverse.org/en/latest/api/auth.html)

[^dataverse-rate]: [Rate Limiting (Dataverse guides)](https://guides.dataverse.org/en/latest/admin/rate-limiting.html). Primary. Checked 2026-10-02, not rechecked.
[^zenodo-limits]: [Zenodo: new rate-limits to Search API](https://blog.zenodo.org/2025/11/25/2025-11-14-search-api-updates/). Primary. Checked 2026-10-22.
[^zenodo-jan]: [Zenodo: planned improvements and support expectations](https://blog.zenodo.org/2026/01/28/2026-01-28-improvements-and-support-expectations/). Primary. Checked 2026-10-22.
[^wm-api-limits]: [T418997 Add support for new global API limits (Wikimedia Phabricator; copy of a Wikitech-l post of 2 March 2026)](https://phabricator.wikimedia.org/T418997). Primary. Checked 2026-12-08.
[^dataverse-tools]: [Building External Tools (Dataverse guides)](https://guides.dataverse.org/en/latest/api/external-tools.html). Primary. Checked 2026-10-02, not rechecked.
