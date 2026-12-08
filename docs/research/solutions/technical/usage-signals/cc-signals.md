---
summary: A Creative Commons proposal for four signals that a host publishes next to a licence to state what a bot should give back when it uses the content.
control: needs-bots
effort: add-header
step: built
effect: untested
acts_on: [polite]
openness: {rights: restricts}
outcomes: []
side_effects: low
---
# CC Signals (the signal)

Family: [Usage signals](README.md) · Last checked: 2026-10-22
Also in: [CC Signals reciprocity](../../agreements/give-back-schemes/cc-signals-reciprocity.md) (what is asked in return, and the pilot)

## What it is

A Creative Commons proposal, not a licence. CC launched it on 25 June 2025[^cc-intro] as "a set of limited but meaningful options" that supplement licences. The repository[^cc-signals-repo] describes itself as a draft proposal in a prototyping phase and defines four signals at version 0.1: `cr` (credit), `cr-dc` (credit plus direct contribution), `cr-ec` (credit plus ecosystem contribution) and `cr-op` (credit plus openness of the resulting AI work).

The quote "a premature overcorrection" (source not found) is dropped. The launch post does not contain it. No CC statement that CC BY itself has changed was found in the pages read.

The direction has shifted. On 21 Sep 2026[^cc-sands] CC wrote that CC Signals moved "from a normative framework (which is still being considered!) to a legal tool": an experimental tool to condition bulk access to large collections. It gave two reasons: IETF aipref was seen as too slow, and AI labs treated conditional "yes, if" requests as a flat "no". The post does not mention RSL.

This file covers CC Signals as something a host publishes and a bot could read. What it asks for, and the pilot, are in [CC Signals reciprocity](../../agreements/give-back-schemes/cc-signals-reciprocity.md).

## Problems it addresses

- [Setting the rules](../../../problems.md#setting-the-rules): a way to state a preference next to the licence.
- [Nothing comes back](../../../problems.md#nothing-comes-back): see the reciprocity file.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Draft (version 0.1) and being reshaped. The 13 May 2026 post says CC wants attribution to be a requirement, not only a preference. The 6 Jul 2026 post says CC is simplifying its plans and will pilot with a small group of data stewards. The 21 Sep 2026 post moves it towards a legal tool for bulk access. | CC, From signals to infrastructure, 13 May 2026[^cc-may-2026], London workshop, 6 Jul 2026[^cc-signals-london] |
| Built | A repository and an implementations page exist. | creativecommons/cc-signals[^cc-signals-repo], implementations[^cc-implementations] |
| Used by hosts | Not found. CC says it seeks pilot adopters (13 May 2026) and plans a pilot with a few data stewards (6 Jul 2026); no named host publishing a signal was found. CC has a $5M fundraising goal for the tooling (13 May 2026). | CC, 13 May 2026[^cc-may-2026], CC, 6 Jul 2026[^cc-signals-london] |
| Followed by bots | Not found. No crawler operator was found that says it reads CC Signals. CC's own reading is that labs treat conditional requests as a refusal (21 Sep 2026). | CC, 21 Sep 2026[^cc-sands] |

## Effect

**Untested.** No source shows an effect.

Acts on: polite bots, if their operators choose to follow CC Signals. No crawler operator was found that says it reads CC Signals, and CC reports that labs treat conditional requests as a refusal.

Openness: restricts rights. It states conditions on how the content may be used. The server still answers as before.

## Incentives

- **Hosts:** it names reciprocity in words close to open-science values. It has no technical gate.
- **Bot operators:** none found. CC itself reports that AI labs read "yes, if" requests as "no" (21 Sep 2026[^cc-sands]). The legal-tool route is CC's answer: bulk access would be conditional by contract.

## Limits and side effects

- It is a preference layer. Content under CC BY needs no new permission for training, as far as the pages read say.
- An earlier note said CC is working with the RSL Collective to carry contribution terms in RSL ([RSL terms](rsl-terms.md)). No CC source for this was found, so it is unverified.

## Related

- [CC Signals reciprocity](../../agreements/give-back-schemes/cc-signals-reciprocity.md).
- [RSL terms](rsl-terms.md): a vocabulary with contribution payment types; no confirmed link to CC Signals.

## Further reading

- [Creative Commons Signals, datalicenses.org](https://datalicenses.org/initiatives/cc-signals/). Secondary.
- [CC Launches CC Signals, PetaPixel](https://petapixel.com/2025/06/26/creative-commons-launches-cc-signals-to-help-photographers-control-ai-use-of-their-images/). Secondary.
- [CC Signals main page](https://creativecommons.org/cc-signals/). Primary. Checked 2026-10-22.

[^cc-intro]: [Introducing CC Signals, Creative Commons, 25 June 2025](https://creativecommons.org/2025/06/25/introducing-cc-signals-a-new-social-contract-for-the-age-of-ai/). Primary. Checked 2026-10-22 (it does not contain the "overcorrection" quote).
[^cc-signals-repo]: [creativecommons/cc-signals](https://github.com/creativecommons/cc-signals). Primary (code). Checked 2026-10-22.
[^cc-sands]: [A Principled Approach as the Sands Shift, 21 Sep 2026](https://creativecommons.org/2026/09/21/a-principled-approach-as-the-sands-shift/). Primary. Checked 2026-10-22.
[^cc-may-2026]: [From Signals to Infrastructure, Creative Commons, 13 May 2026](https://creativecommons.org/2026/05/13/from-signals-to-infrastructure-strengthening-the-commons-for-the-ai-era/). Primary. Checked 2026-10-22.
[^cc-signals-london]: [Takeaways from a London Workshop on CC Signals, 6 Jul 2026](https://creativecommons.org/2026/07/06/takeaways-from-a-london-workshop-on-cc-signals/). Primary. Checked 2026-10-22.
[^cc-implementations]: [CC Signals Implementations](https://creativecommons.org/cc-signals/cc-signals-implementations/). Primary. Checked 2026-10-02.
