---
summary: "What libraries and their bodies, such as LIBER and the KB, have said about AI access to their content and AI clauses in licences."
control: host
effort: sign-contract
step: used-by-hosts
effect: untested
acts_on: []
openness: {}
outcomes: []
side_effects: low
---
# Library positions

Family: [Sector positions](README.md) · Last checked: 2026-10-22

## What it is
What libraries and their bodies have said about AI access to their content and about AI clauses in licences.

- **LIBER endorsed the ICOLC statement** (10 March 2025) against licence clauses that restrict AI and TDM (LIBER[^liber-icolc]). The principles: allow AI for "any and all legal purposes" that support non-commercial research, teaching and learning; allow revision of AI language in multi-year deals; no restrictions that are "fundamentally unenforceable"; no ban on sharing with other authorised users; no AI clauses added so late that members cannot review them; no new liability. LIBER asks vendors to follow them. No update to the statement was found. LIBER also responded to the STM statement[^liber-stm].
- **KB (Dutch national library).** The KB AI statement[^kb-statement] (undated) says the KB changed its terms of use and took technical measures against commercial crawling of Delpher and DBNL, and that this will not hinder academic research. The legal basis is in the Delpher terms of use, which reserve rights under Art. 15o Auteurswet and DSM Art. 4(3) (Ius Mentis, 18 Jan 2024[^iusmentis-kb]). The robots.txt of both sites blocks every crawler except a named list of search and social bots (Bingbot, Googlebot, Applebot, ia_archiver and others), and disallows Google-Extended by name. GPTBot and ChatGPT-User fall under the block-all rule (read 2026-10-22: delpher.nl/robots.txt[^delpher-robots], dbnl.org/robots.txt[^dbnl-robots]). On 11 July 2025 the KB offered all its royalty-free digital texts to GPT-NL[^kb-gptnl]; the article does not mention compensation. So the KB splits by who asks and what comes back ([GPT-NL](../../agreements/give-back-schemes/gpt-nl-compensation.md)).
- **UKB** has a copyright working group (work plan 2025, PDF[^ukb-werkplan-2025]). Its 2026 plan (PDF[^ukb-werkplan-2026]) reviews 2025, when the group discussed the use of university repository documents to train GPT-NL, and sets five themes for 2026 (per a search summary; the PDF was not opened). A UKB AI/TDM toolkit: Not found.
- **SOO** is the Stuurgroep Onderwijs en Onderzoek of Universiteiten van Nederland (UNL). The SOO note "Trainen van AI met wetenschappelijke werken" was not found in public sources (searched again 2026-10-22).
- No AI statement from UKB, UNL or SURF was found as of 2026-10-22.

## Problems it addresses
- [Setting the rules](../../../problems.md#setting-the-rules): a sector position says what its members will accept.

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | ICOLC principles, endorsed by LIBER (10 Mar 2025). KB statement | Links above |
| Built | Not applicable | |
| Used by hosts | Yes, by choice. KB applies its statement on its own sites (robots.txt rules on Delpher and DBNL) | [Netherlands landscape](../../../landscape/netherlands.md)[^probes] |
| Followed by bots | Not found: no report on whether OpenAI honoured the KB's block | |

## Effect

**Untested.** We found no written source on whether it helps with setting the rules.

Acts on: no visitors. It is a position on what libraries accept, and it stops or changes no request by itself.

Openness: none. It is a position on what libraries accept, and it sets no terms and no limits.

## Incentives
- **Hosts:** a shared position strengthens negotiations with publishers and sets a norm. For the KB, the split lets it supply GPT-NL and block others.
- **Bot operators:** not addressed to them; the ICOLC statement is about licence clauses.

## Limits and side effects
- The library position and the publisher position are not reconciled ([publisher positions](publisher-positions.md)). Whether the working group takes a side is an open question.

## Related
- [Contract clauses](../../agreements/licensing-deals/contract-clauses.md): the clauses that ICOLC argues against.
- [Publisher positions](publisher-positions.md), [repository community](repository-community.md).

## Further reading
- [Stuurgroep Onderwijs en Onderzoek (SOO), Universiteiten van Nederland](https://www.universiteitenvannederland.nl/node/28)
- [Bijlage 4, Rapport Juridische Expertgroep (Universiteiten van Nederland, PDF)](https://www.universiteitenvannederland.nl/files/publications/Bijlage%204%20-%20Rapport%20Juridische%20Expertgroep_0.pdf)
- [Ius Mentis on the KB terms, 18 Jan 2024](https://blog.iusmentis.com/2024/01/18/koninklijke-bibliotheek-beperkt-toegang-tot-collecties-voor-trainen-commerciele-ai/)
- [KB restricts access to collections for training commercial AI](https://www.kb.nl/en/news/kb-restricts-access-to-collections-for-training-commercial-ai). Primary. Checked 2026-10-22.

[^liber-icolc]: [LIBER Endorses ICOLC Statement on AI in Licensing](https://libereurope.eu/article/liber-endorses-icolc-statement-on-ai-in-licensing/). Primary. Checked 2026-10-22.
[^liber-stm]: [LIBER Response to STM Statement on Text and Data Mining](https://libereurope.eu/article/liber-response-to-stm-statement-on-text-and-data-mining-2/). Primary. Checked 2026-10-02, not rechecked.
[^kb-statement]: [KB statement on commercial generative AI](https://www.kb.nl/en/ai-statement). Primary. Checked 2026-10-22.
[^iusmentis-kb]: [Ius Mentis on the KB terms, 18 Jan 2024](https://blog.iusmentis.com/2024/01/18/koninklijke-bibliotheek-beperkt-toegang-tot-collecties-voor-trainen-commerciele-ai/). Secondary. Checked 2026-10-22.
[^delpher-robots]: [delpher.nl/robots.txt](https://www.delpher.nl/robots.txt). Observation. Checked 2026-10-03.
[^dbnl-robots]: [dbnl.org/robots.txt](https://dbnl.org/robots.txt). Observation. Checked 2026-12-02.
[^kb-gptnl]: [The KB makes royalty-free collections available for Dutch AI model (GPT-NL)](https://www.kb.nl/en/news/kb-makes-royalty-free-collections-available-dutch-ai-model). Primary. Checked 2026-10-22.
[^ukb-werkplan-2025]: [Werkplan UKB-Werkgroep Auteursrecht 2025](https://ukb.nl/wp-content/uploads/2025/05/werkplan-2025-WG-Auteursrecht_def.pdf). Primary. Checked 2026-10-02, not rechecked.
[^ukb-werkplan-2026]: [Werkplan 2026 Werkgroep Auteursrecht (UKB, PDF)](https://ukb.nl/wp-content/uploads/2026/03/5.1.c.PL260326-Werkplan-2026-Werkgroep-Auteursrecht.pdf). Primary. Checked 2026-12-02.
[^probes]: Robots.txt, response headers and `/.well-known/tdmrep.json`, a few requests per repository with a neutral user agent, 2026-10-03. Observation. Repositories and results recorded in [the Netherlands](../../../landscape/netherlands.md#the-dutch-landscape).
