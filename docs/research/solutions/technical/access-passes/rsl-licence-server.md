---
summary: "A licence server that gives a crawler a short-lived token after it authenticates, which the content server then checks before it answers."
control: needs-bots
effort: run-service
step: built
effect: untested
acts_on: [polite]
openness: {rights: restricts, service: restricts}
outcomes: [sector-front-door]
side_effects: medium
---
# RSL licence server (Open License Protocol)

Family: [Access passes](README.md) · Last checked: 2026-12-01 (the "Followed by bots" row: 2026-12-07)
Also in: [RSL terms](../usage-signals/rsl-terms.md) (the terms vocabulary), [RSL payment terms](../../agreements/paid-access/rsl-payment-terms.md) (the payment side)

## What it is

The access part of RSL 1.0[^rsl]. A licence server turns "here are the terms" into "here is your access": a crawler authenticates, and gets a short-lived licence token. The content server then checks the token. The **Open License Protocol (OLP)** is an OAuth 2.0 extension with three endpoints:

| Endpoint | What it does |
|----------|--------------|
| `/token` | The client authenticates (OAuth client credentials) and gets a **License Token** |
| `/introspect` | The content server checks the token's status and scope (RFC 7662) |
| `/key` | Hands out keys for encrypted content |

The content server expects `Authorization: License <token>`. It answers `401` (no valid token), `402` (licence or payment needed) or `403` (use not allowed), with a `Link` header back to the terms. The spec says a licence server "MAY be operated by individual publishers, publishing platforms, licensing agencies, or other parties"[^rsl]. So a third party, such as a broker, fits the protocol as written. An XML `<content>` block names its server, for example `server="https://license.example.org/olp"`. See the spec[^rsl], the licence server guide[^rsl-servers] and the crawler authorisation protocol guide[^rsl-cap].

## Problems it addresses

- [Getting rules followed](../../../problems.md#getting-rules-followed): a real gate where a token is required, which a CDN could run at the edge.
- [Knowing who is there](../../../problems.md#knowing-who-is-there): the token names a client, but see Limits.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes | RSL 1.0 became a Recommendation on 10 Dec 2025[^gigazine-rsl] (the date comes from a secondary report from the next day, and The Register[^register-rsl] is dated 10 Dec 2025; it was not found on a primary page). The `<reporting>` element was added on 12 Jun 2026 (errata[^rsl-errata]). |
| Built | Barely | One open-source server: rsl-wp[^rsl-wp], a GPL WordPress plugin, alpha 0.0.5 (116 commits, checked 2026-10-22). Its sample token header shows HS256 with a shared secret in `wp-config.php`, so tokens are not bound to a key. Its README marks `/key` "not implemented". OpenRSL[^openrsl] is announced but not public as of 2026-10-22: it describes an Apache-2.0 toolkit with an OLP server, and says the repository "goes public at launch". rslstandard.org does not mention OpenRSL (checked 2026-12-01; [U32](../../../claims.md)). The IAB Tech Lab trusted-server PR #650[^iab-trusted-server] is an open draft pull request for RSL enforcement at the edge. It has been open since 22 Apr 2026, had changes requested on 30 Apr and 7 May, and was marked draft on 13 Aug 2026. It is a design spec, with OLP token support as a later phase. Apart from the PoC in this repository, no open OLP server was found with key-bound tokens (as of 2026-10-22). |
| Used by hosts | Not found. No use found | No research repository is known to use it. No Dutch library repository serves a `License:` line[^probes] ([The Netherlands](../../../landscape/netherlands.md)). Cloudflare, Akamai and Fastly are listed as supporters on rslstandard.org[^rsl-home] (2026-10-22), but no documentation for RSL enforcement at their edges was found. Whether they enforce it by host choice or by default: not found. |
| Followed by bots | Not found. No sign | On rslstandard.org[^rsl-home] the supporters are CDNs and publishers (Akamai, Cloudflare, Fastly, Creative Commons, Reddit, Yahoo, Ziff Davis and others). No AI company is named as supporting RSL, reading it or calling a licence server. The page does not say who calls a licence server. No crawler that calls `/token` was found. This is what was found, not proof that none does. In November 2026 Yahoo became the first licensee of the RSL Collective, at an undisclosed fee;[^digiday-ilc] that is a deal, and no sign was found that Yahoo's crawlers call a licence server (as of 2026-12-07). |

## Effect

**Untested.** The only direct evidence would be logs from a real host with an RSL file and a `License:` line, showing which crawlers fetch the file or call `/token`.

Acts on: polite bots. Where a token is required, only a bot that says who it is and follows the rules will fetch one. A bot that ignores RSL meets no gate unless a CDN enforces one at the edge.

Openness: restricts rights and service. Rights: the licence terms say what a bot may do with the content. Service: where a token is required, the server answers only a bot that has fetched one. Availability stays as it is.

## Incentives

- **Hosts:** a gate they can check themselves with introspection or a cached key, and a way to say "free with attribution" as well as "pay". The centre of gravity is commercial media, so research repositories have little to copy.
- **Bot operators:** none stated (searched 2026-10-22). No AI crawler page names RSL, and the GPAI Code of Practice names no protocol beyond robots.txt (see [codes of conduct](../../rules-and-norms/codes-of-conduct/README.md)).

## Limits and side effects

- **Gatekeeper risk.** A licence server can become a mandatory gate. The RSL Collective acts like a collecting society, which is the model some hosts want to avoid.
- **The token says what you may do, not who you are.** It needs an identity layer next to it: [bot verification](../bot-verification/README.md).
- Almost no software and no known use (see Adoption).
- Pay-first framing: `402` and the payment vocabulary are built for in-copyright content. See [RSL payment terms](../../agreements/paid-access/rsl-payment-terms.md).

## Related

- Terms side: [RSL terms](../usage-signals/rsl-terms.md).
- Payment side: [RSL payment terms](../../agreements/paid-access/rsl-payment-terms.md).
- Other ways to turn terms into access: [dataspace-connectors.md](dataspace-connectors.md), [gated-requests.md](gated-requests.md).
- Building blocks the token uses: [README](README.md#side-notes-on-building-blocks).
- IAB Tech Lab CoMP ("pay before you crawl", v1.0 on 2026-03-10) is a commercial neighbour: [paid access](../../agreements/paid-access/README.md).

## Further reading

- [rslstandard/rsl spec repository](https://github.com/rslstandard/rsl), [rslcheck](https://github.com/dendencat/rslcheck), [fernforge/rsl-licensing](https://github.com/fernforge/rsl-licensing), [crawlertoll-core-js](https://github.com/charthouse-ltd/crawlertoll-core-js).
- [Open License Protocol (OLP) API to support RSL, opencollective issue #8422](https://github.com/opencollective/opencollective/issues/8422).
- [The Register on RSL 1.0](https://www.theregister.com/2025/12/10/really_simple_licensing_spec_takes/) and [Nieman Lab on the AI content licensing market](https://www.niemanlab.org/2026/05/the-emerging-ai-content-licensing-market-puts-news-publishers-in-a-double-bind-a-new-report-warns/).
- [Really Simple Licensing, Wikipedia](https://en.wikipedia.org/wiki/Really_Simple_Licensing).
- [IAB Tech Lab's CoMP spec, ppc.land](https://ppc.land/iab-tech-labs-comp-spec-forces-llms-to-pay-before-they-crawl/). Secondary. Checked 2026-10-03, not rechecked.

[^rsl]: [Really Simple Licensing (RSL) 1.0 Specification](https://rslstandard.org/rsl). Primary. Checked 2026-10-02, not rechecked.
[^rsl-servers]: [RSL License Servers guide](https://rslstandard.org/guide/license-servers). Primary. Checked 2026-10-02, not rechecked.
[^rsl-cap]: [RSL Crawler Authorization Protocol (CAP) guide](https://rslstandard.org/guide/web-crawlers). Primary. Checked 2026-10-02, not rechecked.
[^gigazine-rsl]: [RSL 1.0 released as an official specification, GIGAZINE](https://gigazine.net/gsc_news/en/20251211-really-simple-licensing-1-0/). Secondary, source of the 10 Dec 2025 date. Checked 2026-10-02, not rechecked.
[^register-rsl]: [The Register on RSL 1.0](https://www.theregister.com/2025/12/10/really_simple_licensing_spec_takes/). Secondary. Checked 2026-10-03.
[^rsl-errata]: [RSL 1.0 errata (the `<reporting>` element)](https://rslstandard.org/rsl/errata). Primary. Checked 2026-10-03, not rechecked.
[^rsl-wp]: [rsl-wp, WordPress plugin with an OLP server](https://github.com/Jameswlepage/rsl-wp). Primary. Checked 2026-10-22.
[^openrsl]: [OpenRSL](https://openrsl.org/). Primary. Checked 2026-10-22.
[^iab-trusted-server]: [IAB Tech Lab trusted-server PR #650](https://github.com/IABTechLab/trusted-server/pull/650). Primary. Checked 2026-10-22.
[^rsl-home]: [rslstandard.org home page](https://rslstandard.org/). Primary. Checked 2026-10-22.
[^digiday-ilc]: [Yahoo becomes first licensee of Spotify-like collective AI content licensing model (Digiday, 12 November 2026)](https://digiday.com/media/yahoo-becomes-first-licensee-of-spotify-like-collective-ai-content-licensing-model/). Secondary. Checked 2026-12-07.
[^probes]: Robots.txt, response headers and `/.well-known/tdmrep.json`, a few requests per repository with a neutral user agent, 2026-10-03. Observation. Repositories and results recorded in [the Netherlands](../../../landscape/netherlands.md#the-dutch-landscape).
