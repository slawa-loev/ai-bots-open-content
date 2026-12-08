---
summary: "A visitor's browser must solve a small computing puzzle before the site answers, which costs a scraper that sends thousands of requests far more than a person."
control: host
effort: run-service
step: used-by-hosts
effect: stated
acts_on: [naive, people]
openness: {service: restricts}
outcomes: [fortress]
side_effects: medium
---
# Proof-of-work challenges

Family: [Blocking and throttling](README.md) · Last checked: 2026-12-01

## What it is

Before the site answers, the visitor's browser must solve a small computing puzzle. A person's browser does this in a moment. A scraper that sends thousands of requests pays the cost each time. Anubis (TecharoHQ, MIT licence, self-hosted, free) is the best-known tool. CAPTCHAs are the older challenge that asks a person to prove they are human.

## Problems it addresses

- [Load](../../../problems.md#load)
- [Caught in the net](../../../problems.md#caught-in-the-net) (as a side effect, see limits)

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | No standard; one open-source tool | TecharoHQ/anubis[^anubis] |
| Built | Yes. MIT licence. A development build of v1.28.2 is current as of 2026-10-22 (v1.27.0 on 2026-10-03). The project calls itself "a bit of a nuclear response" and says most sites should not need it. | Anubis docs[^anubis-docs], [Dutch library landscape](../../../landscape/netherlands.md)[^dans-anubis] |
| Used by hosts | Yes, by choice. LWN (July 2025)[^lwn-anubis] names Duke University Libraries, the Linux kernel mailing list archive, SourceHut and FFmpeg, and GNOME as an early adopter. UNESCO appears on aggregator lists only: unverified. In the Netherlands: DANS Data Stations (difficulty 2) and DataverseNL (difficulty 5)[^dans-anubis], both on nginx 1.24, with SURF running the infrastructure. | LWN[^lwn-anubis], [Dutch library landscape](../../../landscape/netherlands.md) |
| Followed by bots | Not applicable: a bot either solves the puzzle or is stopped. Share of bots that solve it: Not found. | |

## Effect

**Stated.** Duke's library pilot reported Anubis blocked over 4 million unwanted requests a day, with about 12 reports of problems in one week, mostly from disabled cookies (via LWN[^lwn-anubis]; Duke's own report not opened). Long-term effect against scrapers is uncertain, per the same article. SourceHut later moved to another tool. No independent measurement found.

Acts on: naive bots and people. Simple scrapers stop, but operators that run full browsers can pay the cost, so disguised bots are not stopped. People with cookies disabled, low-power devices, RSS readers and assistive tools are caught.

Openness: restricts service. A client must finish a computing task before the server answers it. Rights and availability stay as they are.

## Incentives

- **Hosts:** free, self-hosted, no CDN needed. It fits sites that run their own nginx.
- **Bot operators:** simple scrapers stop. Operators that run full browsers can pay the cost.

## Limits and side effects

- **Collateral damage:** low-power devices, RSS readers and assistive tools.
- **DANS and DataverseNL** run Anubis. What a browser and an honest bot meet there is in [The Netherlands](../../../landscape/netherlands.md#what-this-means-for-gating).
- COAR's "Dealing with Bots" site lists challenges such as Anubis among its defences ([The Netherlands](../../../landscape/netherlands.md)).

## CAPTCHAs

They stop scripted bots at low to medium cost. They block users with disabilities and institutional integrations. Open repositories serve machines as well as people, so a challenge that only a person can solve shuts out legitimate machine clients (unverified: no source found). One Dutch example of a CDN-side challenge: the UvA/AUAS figshare (see [The Netherlands](../../../landscape/netherlands.md#research-data)).

## Related

- [CDN bot management](cdn-bot-management.md): managed challenges at the CDN
- [Rate limits](rate-limits.md)
- [Tarpits](tarpits.md)
- [Web Bot Auth](../bot-verification/web-bot-auth.md): a signature lets a declared bot skip a challenge

## Further reading

- [What Is Anubis? (Scrappey)](https://scrappey.com/qa/anti-bot/what-is-anubis-firewall)
- [The open-source software saving the internet from AI bot scrapers (Slashdot)](https://news.slashdot.org/story/25/07/07/2146228/the-open-source-software-saving-the-internet-from-ai-bot-scrapers)
- [Dealing With Bots (COAR)](https://dealing-with-bots.coar-repositories.org/)


[^anubis]: [Anubis (TecharoHQ)](https://github.com/TecharoHQ/anubis). Primary. Checked 2026-10-22.
[^lwn-anubis]: [Anubis sends AI scraperbots to a well-deserved fate (LWN.net, 10 July 2025)](https://lwn.net/Articles/1028558/). Secondary. Checked 2026-10-22.
[^anubis-docs]: [Anubis documentation site](https://anubis.techaro.lol/docs/). Primary. Checked 2026-10-22 (version string only).
[^dans-anubis]: Response pages of DANS Data Stations and DataverseNL, a few requests, not a test, 2026-10-03. Observation. Recorded in [the Netherlands](../../../landscape/netherlands.md#what-this-means-for-gating).
