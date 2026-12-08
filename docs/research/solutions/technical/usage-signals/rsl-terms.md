---
summary: Really Simple Licensing (RSL), an XML vocabulary in which a host states which uses of its content it permits or prohibits, and on what payment terms.
control: needs-bots
effort: add-header
step: built
effect: untested
acts_on: [polite]
openness: {rights: restricts}
outcomes: [sector-front-door]
side_effects: low
---
# RSL as a terms vocabulary

Family: [Usage signals](README.md) · Last checked: 2026-12-01
Also in: [RSL licence server (OLP)](../access-passes/rsl-licence-server.md) (the token protocol); [RSL payment terms](../../agreements/paid-access/rsl-payment-terms.md) (payment and give-back types)

## What it is

Really Simple Licensing (RSL) is an XML vocabulary for AI usage, licensing and payment terms. The non-profit RSL Collective runs it. It was first published on 10 September 2025, and v1.0 became a Recommendation on 10 December 2025 (spec[^rsl], The Register[^register-rsl]). The spec lists nine editors: G. Boyer and E. Walther (RSL Collective), C. Chen (Condé Nast), J. Fortuna (Ziff Davis), R.V. Guha (Schema.org), S. Koenig (Yahoo), J. Le Page (Automattic), A. Odewahn (O'Reilly) and S. Wistow (Fastly). Its status line reads "Recommendation", Industry Specification, with 0.9 as the previous version.

This file covers the terms side. The licence-token side is in [RSL licence server](../access-passes/rsl-licence-server.md), and the payment and give-back types in [RSL payment terms](../../agreements/paid-access/rsl-payment-terms.md).

How the terms work:

- `content` blocks match URL patterns.
- Each `license` has `permits` and `prohibits` usage types. The vocabulary is `all`, `ai-all`, `ai-train`, `ai-input`, `ai-index` and `search`.
- A `reporting` element says where a bot reports its use. It was added to 1.0 on 12 June 2026 (errata[^rsl-errata]).
- A crawler finds the terms in one of these ways: a `License:` line in robots.txt (global or per `User-agent` group), an HTTP `Link: <url>; rel="license"` header with `type="application/rsl+xml"`, an HTML `<link rel="license">` or inline `<script type="application/rsl+xml">`, an RSS `<rsl:content>` element, or metadata embedded in files (EPUB, XMP, ID3) (spec[^rsl]). Page 1 of the spec was read; the last part was not.

```xml
<rsl xmlns="https://rslstandard.org/rsl">
  <content url="/research/" server="https://license.example.org/olp">
    <license>
      <permits type="usage">ai-input</permits>
      <prohibits type="usage">ai-train</prohibits>
      <payment type="attribution">
        <standard>https://creativecommons.org/licenses/by/4.0/</standard>
      </payment>
    </license>
  </content>
</rsl>
```

## Problems it addresses

- [Setting the rules](../../../problems.md#setting-the-rules): usage types for AI, in a form a crawler can find on its own.
- [Nothing comes back](../../../problems.md#nothing-comes-back): through the payment element, see [RSL payment terms](../../agreements/paid-access/rsl-payment-terms.md).

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | v1.0 Recommendation, 10 Dec 2025. Errata so far: usage and user classification vocabularies (16 Jan 2026), revalidation (19 Feb), `XBT` removed from examples because it is not an ISO 4217 code (13 May), `reporting` element (12 Jun), HTML licence association scope (18 Jul), unknown extension elements ignored (7 Aug 2026). | RSL 1.0[^rsl], errata[^rsl-errata] |
| Built | Little tooling. A hosted validator (spec repository holds no code). `rsl-wp`, an alpha WordPress plugin (GPL, 0.0.5) that writes the RSL file and the `License:` line. OpenRSL is announced but not public: its package links lead to a sign-up form, and rslstandard.org does not mention it (checked 2026-12-01; [U32](../../../claims.md)). `rslcheck` is a Python syntax checker with 7 commits that checks against the draft, not 1.0. `fernforge/rsl-licensing` and `crawlertoll-core-js` are young libraries with few users. | validator[^rsl-home], rsl-wp[^rsl-wp], OpenRSL[^openrsl], rslcheck[^rslcheck], fernforge[^fernforge-rsl], crawlertoll-core-js[^crawlertoll] |
| Used by hosts | Not found. The RSL home page shows 12 supporters: Akamai, Cloudflare, Creative Commons, Fastly, Internet Brands, O'Reilly Media, People, Reddit, USATCO, Vox Media, Yahoo and Ziff Davis. It gives no publisher count. The figure of more than 1,500 comes from RSL's press release of 10 December 2025[^rsl-pr] ("1500+ media organizations, brands, and technology companies worldwide now endorse RSL"). It is self-reported, with no counting method ([U54](../../../claims.md)); the site lists 12. Backing is announced, not measured use, and it is not shown whether any host chose it over a vendor default. Little proven use was found. No use in research data was found. For Dutch library repositories, see [The Netherlands](../../../landscape/netherlands.md). No documentation for RSL at the Cloudflare, Akamai or Fastly edges was found. | RSL home page[^rsl-home], RSL press release[^rsl-pr], MediaCopilot[^mediacopilot-rsl] |
| Followed by bots | Not found. No AI company is named as reading RSL or calling a licence server. No crawler page read for this research (OpenAI, Anthropic, Google, Meta, Apple, Perplexity) names it. No study measures uptake. The only direct evidence would come from logs: a real host with an RSL file and a `License:` line, watching which crawlers fetch the file. | RSL home page[^rsl-home], checked 2026-10-22: no AI company named |

## Effect

**Untested.** No source shows an effect.

Acts on: polite bots, if their operators choose to follow RSL. No AI company is named as reading RSL or calling a licence server.

Openness: restricts rights. It is a vocabulary for the terms of use of the content. The server still answers as before.

## RSL against ODRL

The two formats do different jobs. This is the landscape comparison; the choice between them belongs to a design, not to this file.

| Need | RSL 1.0 | ODRL 2.2 |
|------|---------|----------|
| A crawler finds the terms on its own | Yes: `License:` line, `Link` header, HTML `<link>` | Only through TDMRep `tdm-policy` or DCAT `odrl:hasPolicy` |
| AI-specific usage types (training against retrieval) | Yes: `ai-train`, `ai-input`, `search` | Through profiles (`acceptTrain` in the Data Spaces profile); no common AI vocabulary |
| Give-back terms | Yes: `free`, `attribution`, `subscription`, `crawl`, `training`, `use`, `contribution` | Possible as duties, but nobody shares a vocabulary |
| Token protocol to prove acceptance | Yes: OLP (`/token`, `/introspect`, `/key`) | None. Dataspaces add the Dataspace Protocol on top. |
| Conditions such as "only for non-commercial research" | Limited: per-licence `permits` and `prohibits`, and user types | Strong: constraints, duties, prohibitions, purposes (DPV) |
| Who reads it today | Backed by CDNs and large publishers; AI crawler support unclear | Dataspaces, TDMRep, EU open-data portals; not AI crawlers |
| Governance | RSL Collective (non-profit), commercial media editors | W3C Recommendation |

ODRL itself is a side note in [licence information](../licence-information/README.md#side-note-odrl-dpv-and-the-data-spaces-profile).

## Incentives

- **Hosts:** it gives them one file with usage types, a discovery line and, through the token side, a gate. "Free with attribution" is a named option. It is the only signal in this family with payment and give-back types, per the RSL 1.0 specification[^rsl].
- **Bot operators:** no reason found to read it unless access depends on it. GLAM-E Lab[^glame] (June 2025) found no sign that bots behave differently for openly licensed collections than for merely online ones.

## Limits and side effects

- Its centre of gravity is commercial media.
- The RSL Collective acts like a collecting society. A licence server can become a mandatory gate. For open-access content that breaks the promise that no permission is needed.
- Terms alone prove nothing about who the reader is. See [bot verification](../bot-verification/README.md).
- Little tooling, and no known crawler that reads it.

## Related

- [RSL licence server (OLP)](../access-passes/rsl-licence-server.md): token protocol.
- [RSL payment terms](../../agreements/paid-access/rsl-payment-terms.md): payment types.
- [CC Signals](cc-signals.md): The RSL home page lists Creative Commons as a supporter. No CC source was found saying CC Signals terms will be carried in RSL (unverified).
- [Content Signals](content-signals.md) and [aipref](aipref.md): shorter forms with matching usage names.

## Further reading

- [Really Simple Licensing, Wikipedia](https://en.wikipedia.org/wiki/Really_Simple_Licensing). Secondary.
- [RSL 1.0 released, GIGAZINE](https://gigazine.net/gsc_news/en/20251211-really-simple-licensing-1-0/). Secondary.
- [New RSL Web Standard and Collective Rights Organization, press release](https://rslstandard.org/press/rsl-standard). Primary.
- [rslstandard/rsl, spec repository](https://github.com/rslstandard/rsl).

[^rsl]: [Really Simple Licensing (RSL) 1.0 Specification](https://rslstandard.org/rsl). Primary. Checked 2026-10-22 (page 1 of the spec).
[^register-rsl]: [The Register on RSL 1.0](https://www.theregister.com/2025/12/10/really_simple_licensing_spec_takes/). Secondary. Checked 2026-10-03.
[^rsl-errata]: [RSL 1.0 errata](https://rslstandard.org/rsl/errata). Primary. Checked 2026-10-22.
[^rsl-home]: [RSL standard and validator](https://rslstandard.org/). Primary. Checked 2026-12-01.
[^rsl-wp]: [rsl-wp](https://github.com/Jameswlepage/rsl-wp). Primary (code). Checked 2026-10-03, not rechecked.
[^openrsl]: [OpenRSL](https://openrsl.org/). Primary. Checked 2026-10-03.
[^rslcheck]: [rslcheck](https://github.com/dendencat/rslcheck). Primary (code). Checked 2026-10-03.
[^fernforge-rsl]: [fernforge/rsl-licensing](https://github.com/fernforge/rsl-licensing). Primary (code). Checked 2026-10-03.
[^crawlertoll]: [charthouse-ltd/crawlertoll-core-js](https://github.com/charthouse-ltd/crawlertoll-core-js). Primary (code). Checked 2026-10-03.
[^rsl-pr]: [RSL 1.0 press release, 10 December 2025](https://rslstandard.org/press/rsl-1-specification-2025). Primary (a party). Checked 2026-12-01.
[^mediacopilot-rsl]: [RSL licensing standard reaches v1.0, MediaCopilot](https://mediacopilot.ai/rsl-licensing-standard-hits-1-0-gains-support-from-1500-publishers/). Secondary. Checked 2026-10-02.
[^glame]: [Are AI Bots Knocking Cultural Heritage Offline? GLAM-E Lab, June 2025](https://www.glamelab.org/files/Are_AI_Bots_Knocking_Cultural_Heritage_Offline.pdf). Study. Checked 2026-10-02.
