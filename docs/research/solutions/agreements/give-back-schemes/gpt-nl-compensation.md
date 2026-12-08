---
summary: Three tracks on which contributors to GPT-NL, a Dutch language model, choose no compensation, a share of the model's net revenue or a one-time payment.
control: needs-bots
effort: sign-contract
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {rights: adds}
outcomes: [selective-supply]
side_effects: low
---
# GPT-NL compensation tracks

Family: [Give-back schemes](README.md) · Last checked: 2026-10-22

## What it is
GPT-NL is a Dutch language model built by TNO, SURF and NFI with €13.5M from the Ministry of Economic Affairs[^gpt-nl]. It does not scrape. Text comes from government, libraries and publishers. Contributors include the KB, which makes royalty-free collections available[^kb-gptnl], and members of NDP Nieuwsmedia, which contribute news archives[^tno-gptnl].

Each contributor picks one of three tracks, published as "Annex 6: Revenue Sharing Mechanism"[^annex6]:

1. No compensation.
2. A share of 50% of net revenue from the model, plus a licence discount (Annex 6[^annex6]).
3. A one-time payment, plus a licence discount.

TNO's project page says source code is open and model weights are under a controlled licence, that "part of the revenues flows back to the creators", and that data providers have a voice through a Content Board (TNO[^gpt-nl], checked 2026-10-22).

GPT-NL relies on opt-in agreements, not on the DSM Art. 3 and 4 exceptions. That is the cautious end of the range ([EU copyright and TDM](../../../context/eu-copyright-tdm.md)).

## Problems it addresses
- [Nothing comes back](../../../problems.md#nothing-comes-back): contributors choose what they get back.
- [No clean route](../../../problems.md#no-clean-route): content arrives by agreement, with no scraping.

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | Yes: Annex 6 | Annex 6[^annex6] |
| Built | The first release went to launch customers in February 2026 (reports name five launch customers, from ministries to financial institutions). A general-availability date is not on TNO's page (checked 2026-10-22); earlier notes said wider licensing in the second half of 2026, from a secondary source | Computer Weekly[^gptnl-release], TNO[^gpt-nl] |
| Used by hosts | Yes, by choice. KB and NDP Nieuwsmedia members contribute. Which track each picked: not found | KB[^kb-gptnl], TNO[^tno-gptnl] |
| Followed by bots | Not applicable. The contributors deal with one model builder | |

## Effect

**Untested.** Too early: revenue sharing starts when the model earns. No revenue or payout figures found (2026-10-22).

Acts on: polite bots, if their operators choose to follow it. Here that is one model builder, which agrees terms with the contributors. The scheme has no effect on other bots.

Openness: adds rights. Contributors grant one model builder the right to train on their content on agreed terms, with revenue shared when the model earns. The server still answers as before.

## Incentives
- **Hosts:** a choice between no compensation, a share and a fee, plus a licence discount (the model back at a lower price).
- **Bot operators (here, GPT-NL):** legally clean data with the contributors' agreement.

## Limits and side effects
- It serves one model. It is not a scheme any bot operator can join.
- The KB blocks commercial AI crawlers on its own sites and gives data to GPT-NL: same content, a different answer depending on who asks and what comes back ([library positions](../../rules-and-norms/sector-positions/library-positions.md)).

## Related
- [Wikimedia Enterprise](wikimedia-enterprise.md): money for service.
- [CC Signals reciprocity](cc-signals-reciprocity.md): credit and contribution as terms.

## Further reading
- [Dutch news publishers join forces with TNO to build GPT-NL (Silicon Canals)](https://siliconcanals.com/dutch-news-publishers-tno-to-build-gpt-nl/)
- [Founder GPT-NL: 'First legal-compliant language model' (IO+)](https://ioplus.nl/en/posts/founder-gpt-nl-first-legal-compliant-language-model)

[^gpt-nl]: [GPT-NL: a sovereign language model for the Netherlands (TNO)](https://www.tno.nl/en/digital/artificial-intelligence/gpt-nl/). Primary. Checked 2026-10-22.
[^kb-gptnl]: [The KB makes royalty-free collections available for Dutch AI model (GPT-NL)](https://www.kb.nl/en/news/kb-makes-royalty-free-collections-available-dutch-ai-model). Primary. Checked 2026-10-03, not rechecked.
[^tno-gptnl]: [Large dataset news organizations for Dutch AI language model GPT-NL (TNO newsroom, July 2025)](https://www.tno.nl/en/newsroom/2025/07/large-dataset-news-organizations-dutch/). Primary. Checked 2026-10-02, not rechecked.
[^annex6]: [Annex 6 Revenue Sharing Mechanism (gpt-nl.nl)](https://gpt-nl.nl/publish/pages/7064/annex_6_revenue_sharing_mechanism.pdf). Primary. Checked 2026-10-02, not rechecked.
[^gptnl-release]: [Netherlands moves GPT-NL from lab to live (Computer Weekly)](https://www.computerweekly.com/news/366642524/Netherlands-moves-GPT-NL-from-lab-to-live-first-pilots-under-way). Secondary. Checked 2026-10-02, not rechecked.
