---
summary: The W3C TDM Reservation Protocol, which lets a rightsholder reserve text and data mining rights in an HTML tag, an HTTP header or a well-known file.
control: needs-bots
effort: add-header
step: used-by-hosts
effect: untested
acts_on: [polite]
openness: {rights: restricts}
outcomes: [vendor-rules, legal-rules]
side_effects: low
---
# TDMRep (W3C TDM Reservation Protocol)

Family: [Usage signals](README.md) · Last checked: 2026-10-22
Also in: [Licence information](../licence-information/README.md) (its `tdm-policy` points to an ODRL policy)

## What it is

A W3C Community Group Final Report (10 May 2024[^tdmrep-report]). It was built for DSM Art. 4: rightsholders may reserve text and data mining "by machine-readable means".

Two properties:

- `tdm-reservation` (per the W3C CG final report[^tdmrep-report]): `1` means TDM rights are reserved, `0` means TDM is allowed. One flag for all mining, including AI training. It does not split research from commercial use.
- `tdm-policy`: a URL to a policy. The spec makes this an ODRL 2.2 profile (vocabulary[^tdmrep-vocab]).

It can sit in HTML `<meta>`, in HTTP headers, in a robots-style file or in `/.well-known/tdmrep.json`. A registry keyed by ISCC content codes is also described.

```html
<meta name="tdm-reservation" content="1">
<meta name="tdm-policy" content="https://example.org/tdm-policy.json">
```

```json
[{"location": "/", "tdm-reservation": 0}]
```

## Problems it addresses

- [Setting the rules](../../../problems.md#setting-the-rules): the EU legal opt-out in a machine-readable form.

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | Final CG report, 10 May 2024. Not a W3C standard. | W3C report[^tdmrep-report], EDRLab[^edrlab] |
| Built | Plain headers, meta tags and JSON. No tooling needed. | Spec[^tdmrep-report] |
| Used by hosts | Yes, by choice and by vendor default. Chosen by publishers, mostly in EU publishing, plus one vendor default. The adopters list[^tdmrep-adopters] names Elsevier (`tdmrep.json`, headers and HTML metadata, with a policy), Hachette Livre ("most websites of the group's publishing houses"), Mondadori and Ouest-France, and about a dozen French entries (nine newspapers, plus Hachette Livre, Media-Participations and Cairn Info). The Finnish Publishers Association estimates 50 to 80% of Finnish trade publishers and 70% of publishers of learning material use it (the list gives this as an estimate). One independent measurement of broad host samples (Sep 2026, Florian Berger, issue #62) found a declaration on 28 of 7,282 hosts (0.38%). That sample is stratified from the Tranco list and Chrome UX Report country lists, weighted to DACH and Italy, and HTML and EPUB declarations were not checked, so it is a lower bound for presence. The earlier figure "143 of the top 250 French sites" (source not found) is dropped. No CLARIN or Dataverse repository that uses it was found (unverified absence). Elsevier Pure Portal sends `tdm-reservation: 0` by default on all eleven Dutch university portals checked, so that count is a vendor default ([The Netherlands](../../../landscape/netherlands.md)). | Adopters list[^tdmrep-adopters], survey, issue #62[^tdmrep-sample] |
| Followed by bots | Not found. No crawler operator was found that says it reads TDMRep. Common Crawl (13 Feb 2024) says its WARC files capture headers and HTML metadata, so users can apply TDMRep themselves, but it has no technical implementation for detecting file-based opt-outs ("one of our top priorities"; no later update found). | Common Crawl, 13 Feb 2024[^commoncrawl-optout] |

## Effect

**Untested.** Not shown for bots. The EUIPO Executive Briefing, 2025[^euipo] (p. 8) says "no single opt-out mechanism has emerged as the sole standard used by rights holders" and that "none of them support the actual enforcement of TDM reservation expressed". It names TDM reservation protocols among the technical measures.

Acts on: polite bots, if their operators choose to follow TDMRep. No crawler operator was found that says it reads TDMRep.

Openness: restricts rights. It states a reservation of text and data mining rights. The server still answers as before.

## Incentives

- **Hosts:** publishers use it because it is the machine-readable route to the DSM Art. 4 opt-out. Pure sends it as a default, so libraries on Pure did not choose it.
- **Bot operators:** the [GPAI Code of Practice](../../rules-and-norms/codes-of-conduct/gpai-code-of-practice.md) names no such protocol. No operator statement found.

## Limits and side effects

- One flag for all mining. It does not split research from commercial use or training from retrieval, except through the linked policy.
- Pure Portals hold Taverne copies, where the library may not hold the rights to waive. A vendor default of `tdm-reservation: 0` then says "not reserved" for content the library may not control.
- Two Dutch repositories answer `/.well-known/tdmrep.json` with their single-page app. A scanner reads that as a false positive ([The Netherlands](../../../landscape/netherlands.md)).
- Page-level signals are lost when content is copied.

## Tools

Plain JSON or a header. Elsevier Pure Portal sends it by default.

## Related

- The `tdm-policy` ODRL document: [licence information](../licence-information/README.md#side-note-odrl-dpv-and-the-data-spaces-profile).
- [robots.txt](robots-txt.md), [aipref](aipref.md): coarse signals in the same place.
- [Embedded signals](embedded-signals.md): the registry route uses ISCC codes; see also [minor conventions](minor-conventions.md).

## Further reading

- [AI Bots and the Pure Portal, Pure Help Center](https://helpcenter.pure.elsevier.com/en_US/what-is-shown-on-the-portal/ai-bots-and-the-pure-portal): Elsevier's note that Pure uses Cloudflare, robots.txt and TDMRep.

[^tdmrep-report]: [TDM Reservation Protocol, W3C CG Final Report, 2024-05-10](https://www.w3.org/community/reports/tdmrep/CG-FINAL-tdmrep-20240510/). Primary. Checked 2026-10-02.
[^tdmrep-vocab]: [TDMrep vocabulary, docs.tdmai.org](https://docs.tdmai.org/tdmrep-technical-specification/tdmrep-vocabulary). Primary. Checked 2026-10-02.
[^edrlab]: [TDM Reservation Protocol, EDRLab](https://www.edrlab.org/open-standards/tdmrep/). Primary. Checked 2026-10-02, not rechecked.
[^tdmrep-adopters]: [tdm-reservation-protocol adopters.md](https://github.com/w3c/tdm-reservation-protocol/blob/main/docs/adopters.md). Primary. Checked 2026-10-22.
[^tdmrep-sample]: [TDMRep adoption survey, issue #62](https://github.com/w3c-cg/tdm-reservation-protocol/issues/62). Study (independent measurement, not an official W3C survey). Checked 2026-10-22.
[^commoncrawl-optout]: [Common Crawl, Balancing discovery and privacy, 13 Feb 2024](https://commoncrawl.org/blog/balancing-discovery-and-privacy-a-look-into-opt-out-protocols). Primary. Checked 2026-10-22.
[^euipo]: [EUIPO, Development of Generative AI from a Copyright Perspective, Executive Briefing, 2025](https://mk.gov.cz/doc/cms_library/2025_genai_from_copyright_perspective_executive_brief_en-20582.pdf). Study. Checked 2026-10-22.
