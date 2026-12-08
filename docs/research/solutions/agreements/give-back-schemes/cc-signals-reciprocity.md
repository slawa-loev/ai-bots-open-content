---
summary: A Creative Commons framework that asks users of open content to give back credit, a contribution or openness.
control: needs-bots
effort: sign-contract
step: built
effect: untested
acts_on: [polite]
openness: {rights: restricts}
outcomes: []
side_effects: low
---
# CC Signals as a give-back scheme

Family: [Give-back schemes](README.md) · Last checked: 2026-10-22
Also in: [CC Signals](../../technical/usage-signals/cc-signals.md) (how the signal is written and read)

## What it is
A Creative Commons framework (not a licence), announced in June 2025[^cc-intro], about reciprocity. It asks what a user gives back: credit, direct contribution, ecosystem contribution and openness. CC Signals is a separate layer on top of CC licences. CC's implementations page[^cc-implementations] lists two active pilots, with no dates. One is with the Mozilla Data Collective: CC tests legal enforceability and seeks dataset stewards. The other embeds the idea of reciprocal contribution in RSL, with the RSL Collective ([RSL payment terms](../paid-access/rsl-payment-terms.md)). In May 2026 CC said it was still in the design phase, would seek pilot adopters later in 2026 and aimed to raise $5 million for the next iteration. In September 2026 it called the normative framework "still being considered" (see [Creative Commons position](../../rules-and-norms/sector-positions/creative-commons-position.md)). Later posts: "From signals to infrastructure"[^cc-may-2026] (13 May 2026) and a London workshop[^cc-signals-london] (6 July 2026).

## Problems it addresses
- [Nothing comes back](../../../problems.md#nothing-comes-back).
- [Setting the rules](../../../problems.md#setting-the-rules).

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes, as a framework | CC[^cc-intro] |
| Built | Code and implementations are listed | creativecommons/cc-signals[^cc-signals-repo], implementations[^cc-implementations] |
| Used by hosts | Not found. Pilots only; CC was still seeking pilot adopters in May 2026. No adoption figures | CC, May 2026[^cc-may-2026] |
| Followed by bots | Not found. | |

## Effect

**Untested.** In May 2026 CC said the framework was still in the design phase.[^cc-may-2026]

Acts on: polite bots, if their operators choose to follow it. It is a framework for what a user gives back (credit, contribution, openness) and changes no bot's request.

Openness: restricts rights. It sets what a user gives back (credit, contribution, openness) in return for using the content. The server still answers as before.

## Incentives
- **Hosts:** a way to ask for credit or contribution without a payment model. The values are close to those of the open-science sector.
- **Bot operators:** CC says it is seeking input from AI developers on which signal elements matter. Not found: any operator that has agreed to follow them.

## Limits and side effects
- It has no legal weight in the EU yet.
- Whether a pledge to give credit or contribute can be enforced is what the Mozilla pilot tests.

## Related
- [CC Signals](../../technical/usage-signals/cc-signals.md) and [Creative Commons position](../../rules-and-norms/sector-positions/creative-commons-position.md).
- [RSL payment terms](../paid-access/rsl-payment-terms.md): RSL's `contribution` and `attribution` types.

## Further reading
- [Reciprocity in the Age of AI (Creative Commons, 2 April 2025)](https://creativecommons.org/2025/04/02/reciprocity-in-the-age-of-ai/)
- [A Principled Approach as the Sands Shift (Creative Commons)](https://creativecommons.org/2026/09/21/a-principled-approach-as-the-sands-shift/)
- [Creative Commons Signals (datalicenses.org)](https://datalicenses.org/initiatives/cc-signals/)

[^cc-intro]: [Introducing CC Signals: A New Social Contract for the Age of AI (Creative Commons, 25 June 2025)](https://creativecommons.org/2025/06/25/introducing-cc-signals-a-new-social-contract-for-the-age-of-ai/). Primary. Checked 2026-10-22.
[^cc-implementations]: [CC Signals Implementations (Creative Commons)](https://creativecommons.org/cc-signals/cc-signals-implementations/). Primary. Checked 2026-10-22.
[^cc-may-2026]: [From Signals to Infrastructure (Creative Commons, 13 May 2026)](https://creativecommons.org/2026/05/13/from-signals-to-infrastructure-strengthening-the-commons-for-the-ai-era/). Primary. Checked 2026-10-22.
[^cc-signals-london]: [Takeaways from a London Workshop on CC Signals (Creative Commons)](https://creativecommons.org/2026/07/06/takeaways-from-a-london-workshop-on-cc-signals/). Primary. Checked 2026-10-22.
[^cc-signals-repo]: [creativecommons/cc-signals](https://github.com/creativecommons/cc-signals). Primary. Checked 2026-10-22.
