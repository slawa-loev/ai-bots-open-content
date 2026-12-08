---
summary: "The part of RSL 1.0 in which a licence states what a bot gives in return, such as money or attribution."
control: needs-bots
effort: add-header
step: built
effect: untested
acts_on: [polite]
openness: {rights: restricts}
outcomes: []
side_effects: low
---
# RSL payment terms

Family: [Paid access](README.md) · Last checked: 2026-12-01
Also in: [RSL terms](../../technical/usage-signals/rsl-terms.md) (the usage vocabulary and discovery), [RSL licence server](../../technical/access-passes/rsl-licence-server.md) (tokens and the 401/402/403 answers), [Collective licences](../licensing-deals/collective-licences.md) (RSL Collective as a collecting society)

## What it is
The part of RSL 1.0[^rsl] that states what a bot gives in return. A `payment` element in a licence names the type. The types are `free`, `attribution`, `purchase`, `subscription`, `crawl`, `training`, `use` and `contribution`. "Free with attribution" is a named option, and a `standard` child can point to a licence such as CC BY. A `reporting` element, added to 1.0 on 12 June 2026 (errata[^rsl-errata]), says where a bot reports its use.

```xml
<payment type="attribution">
  <standard>https://creativecommons.org/licenses/by/4.0/</standard>
</payment>
```

## Problems it addresses
- [Nothing comes back](../../../problems.md#nothing-comes-back): it gives hosts a machine-readable way to say what they ask for.
- [Cost](../../../problems.md#cost): `crawl`, `training` and `use` set a price.

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes. v1.0 became a Recommendation on 10 Dec 2025 | RSL 1.0[^rsl] |
| Built | Little. One alpha WordPress plugin and a hosted validator; OpenRSL is announced but not public (checked 2026-10-03). Cloudflare, Akamai and Fastly are named partners, but no documentation of RSL enforcement at their edges | rsl-wp[^rsl-wp], OpenRSL[^openrsl] |
| Used by hosts | Not found. Backing is announced, not measured. See [RSL terms](../../technical/usage-signals/rsl-terms.md#adoption). No Dutch library repository serves an RSL file or `License:` line[^probes] ([The Netherlands](../../../landscape/netherlands.md)) | [RSL terms](../../technical/usage-signals/rsl-terms.md#adoption) |
| Followed by bots | Not found. No AI company is named as a supporter on the RSL home page, and no crawler page mentions RSL (checked 2026-10-22) | RSL home page[^rsl-home], [crawler policies](../../rules-and-norms/codes-of-conduct/crawler-operator-policies.md) |

## Effect

**Untested.** We found no written source on whether it brings something back.

Acts on: polite bots, if their operators choose to follow the payment terms. The spec has no force on its own, and it does not check whether a bot paid or gave credit.

Openness: restricts rights. The spec lets a licence set payment or credit as a term of use, though it does not check whether a bot paid or gave credit. The server still answers as before.

## Incentives
- **Hosts:** one file states usage, price and give-back, and CDNs back the format. Its centre of gravity is commercial media.
- **Bot operators:** no sign yet of a reason to pay or report. The spec has no force on its own.

## Limits and side effects
- The payment types cover money and attribution. Whether a bot paid or gave credit is not checked by the format.
- The `use` type is a payment each time content contributes to an AI-generated output, including inference, grounding or generation (RSL 1.0[^rsl]). "Pay per inference" is a loose name for it; the spec has no type called that.
- Payment-first framing can carry over from commercial media to open content.

## Related
- [RSL terms](../../technical/usage-signals/rsl-terms.md), [RSL licence server](../../technical/access-passes/rsl-licence-server.md), [Collective licences](../licensing-deals/collective-licences.md).
- [CC Signals reciprocity](../give-back-schemes/cc-signals-reciprocity.md): Creative Commons is working with the RSL Collective to carry contribution terms in RSL.
- [Pay per crawl](pay-per-crawl.md), [CoMP](comp.md).

## Further reading
- [The Register on RSL 1.0](https://www.theregister.com/2025/12/10/really_simple_licensing_spec_takes/)
- [New RSL Web Standard and Collective Rights Organization (press release)](https://rslstandard.org/press/rsl-standard)
- [Really Simple Licensing (Wikipedia)](https://en.wikipedia.org/wiki/Really_Simple_Licensing)


[^rsl]: [Really Simple Licensing (RSL) 1.0 Specification](https://rslstandard.org/rsl). Primary. Checked 2026-10-22.
[^rsl-errata]: [RSL 1.0 errata (the `<reporting>` element)](https://rslstandard.org/rsl/errata). Primary. Checked 2026-10-03, not rechecked.
[^rsl-wp]: [rsl-wp](https://github.com/Jameswlepage/rsl-wp). Primary. Checked 2026-10-03, not rechecked.
[^openrsl]: [OpenRSL](https://openrsl.org/). Primary. Checked 2026-10-03, not rechecked.
[^rsl-home]: [RSL home page](https://rslstandard.org/). Primary. Checked 2026-10-22.
[^probes]: Robots.txt, response headers and `/.well-known/tdmrep.json`, a few requests per repository with a neutral user agent, 2026-10-03. Observation. Repositories and results recorded in [the Netherlands](../../../landscape/netherlands.md#the-dutch-landscape).
