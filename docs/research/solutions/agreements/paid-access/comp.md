---
summary: "A protocol set from the IAB Tech Lab in which publishers state prices and AI systems pay before they get access."
control: needs-bots
effort: run-service
step: specified
effect: untested
acts_on: [polite]
openness: {service: shifts}
outcomes: []
side_effects: low
---
# IAB Tech Lab Content Monetization Protocols (CoMP)

Family: [Paid access](README.md) · Last checked: 2026-10-22

## What it is
A set of protocols from the IAB Tech Lab for "pay before you crawl". Publishers state prices. AI systems pay and then get access. Version 1 went to public comment in March 2026 and was finalised on 2026-04-28 (IAB Tech Lab[^iab-comp]). It defines the requests a licensed AI system can make to a content owner and how to package content with machine-readable information. It does not cover blocking, a marketplace or the economics. It is aimed at ad-funded publishers (PPC Land[^ppcland-comp]). The spec is on GitHub[^comp-repo].

## Problems it addresses
- [Cost](../../../problems.md#cost).
- [Nothing comes back](../../../problems.md#nothing-comes-back).

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes, v1 final on 2026-04-28 (earlier notes said 2026-03-10, which was the start of public comment) | IAB Tech Lab[^iab-comp] |
| Built | Not found: the page names no live implementation. It says a marketplace is "expected to develop" | IAB Tech Lab[^iab-comp] |
| Used by hosts | Not found | |
| Followed by bots | Not found. | |

## Effect

**Untested.** We found no written source on whether it reduces cost.

Acts on: bots that pay. The spec defines the requests a licensed AI system makes to a content owner. It does not block anything.

Openness: shifts service. The spec defines the requests a licensed AI system makes to a content owner, so the bot operator pays for the answers. It does not block anything. Rights and availability stay as they are.

## Incentives
- **Hosts:** ad-funded publishers get a price list that AI systems are meant to follow.
- **Bot operators:** the spec covers bots that already hold a licence. It says nothing about why an operator would take part. Not found.

## Limits and side effects
- Hosts are told to keep their own blocking, since CoMP does not block.
- It is payment first. It has no place for "free with attribution" in the way [RSL payment terms](rsl-payment-terms.md) do.
- It is aimed at ad-funded media, not at open repositories.

## Related
- [RSL payment terms](rsl-payment-terms.md). The IAB Tech Lab also has an open pull request on RSL enforcement at the edge (trusted-server PR #650[^iab-trusted-server]). The access side of RSL is in [RSL licence server](../../technical/access-passes/rsl-licence-server.md).
- [Pay per crawl](pay-per-crawl.md) and [x402](x402.md).

[^iab-comp]: [CoMP (Content Monetization Protocols) Initiative Specification (IAB Tech Lab)](https://iabtechlab.com/standards/comp-content-monetization-protocols-initiative/). Primary. Checked 2026-10-22.
[^ppcland-comp]: [IAB Tech Lab's CoMP spec (PPC Land)](https://ppc.land/iab-tech-labs-comp-spec-forces-llms-to-pay-before-they-crawl/). Secondary. Checked 2026-10-03, not rechecked.
[^comp-repo]: [IABTechLab/CoMP (GitHub)](https://github.com/IABTechLab/CoMP). Primary. Checked 2026-12-02.
[^iab-trusted-server]: [IAB Tech Lab trusted-server PR #650](https://github.com/IABTechLab/trusted-server/pull/650). Primary. Checked 2026-10-03, not rechecked.
