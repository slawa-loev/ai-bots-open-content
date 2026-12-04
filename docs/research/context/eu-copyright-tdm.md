# EU copyright and text and data mining

**This is not legal advice.** Sources checked 2026-10-02. The Auteurswet and Databankenwet were checked again on 2026-10-22.

## DSM Directive 2019/790
The text is on EUR-Lex[^dsm-directive]. Explanations: IFLA[^ifla-dsm], Kluwer Copyright Blog[^kluwer-dsm].

- **Art. 2(1)[^dsm-directive]: research organisation.** A university, research institute or similar body whose main goal is scientific research. It must be non-profit, reinvest all profits in research, or have a public-interest mission. **No company with decisive influence may get preferential access to its results.** This excludes many public-private partnerships and the "research" arms of commercial AI labs.
- **Art. 3[^dsm-directive]: TDM for scientific research.** Research organisations and heritage institutions may copy and extract works they have lawful access to, for scientific research. They may keep copies securely to verify results. Rights holders may only take security measures that are no more than necessary.
- **Art. 4[^dsm-directive]: general TDM.** Anyone may mine lawfully accessible works, **unless** the rights holder has reserved this "in an appropriate manner, such as machine-readable means" for online content.
- **Art. 7(1): no override by contract.** Contract terms against Art. 3 (and Art. 5 and 6) are unenforceable. **Art. 4 is not on this list.** So a publisher's "no AI" clause binds a commercial miner, but not a university doing research. See COMMUNIA on overrides[^communia-contract].

## The actor type is the hinge
Whether a request falls under Art. 3 or Art. 4 decides whether a provider's "no AI" term counts. Both exceptions need lawful access. A research organisation building a commercial product falls outside Art. 3 for that work. The clearance covers the mining step only. It does not cover what a model outputs (see [GEMA v OpenAI](case-law.md)) or personal data (see [personal data](personal-data.md)).

## "Machine-readable" means machine-actionable
Courts in Hamburg and Amsterdam rejected opt-outs in plain-language terms or with an unclear scope. See [case law](case-law.md) and the Garrigues note on "machine-actionable"[^garrigues]. The Commission's list of recognised opt-out protocols is still pending; see [AI Act](ai-act.md). The EUIPO's 2025 study is in [case law](case-law.md#studies-and-reports).

## Dutch implementation
- **Auteurswet art. 15n[^boek9-15n]** = Art. 3.
- **Auteurswet art. 15o[^boek9-15o]** = Art. 4.
- **Databankenwet art. 4a[^databankenwet]** applies the same logic to the sui generis database right. Onderdeel a covers scientific research by research and cultural heritage organisations. Onderdeel b covers text and data mining by anyone with lawful access, unless the database right is expressly reserved in an appropriate way, "such as by machine-readable means" for an online database. Auteurswet art. 15o(2) applies accordingly. This matters for research data, which is often protected as a database rather than as a work. The KB's terms of use cite Databankenwet art. 4a next to Auteurswet 15o and DSM Art. 4(3) (KB terms of use v3, September 2025, as quoted in gateway doc 12).
- **Auteurswet art. 25fa[^auteurswet] (Taverne amendment):** the author of a short scientific work whose research was wholly or partly paid with Dutch public money may make it freely available to the public "after a reasonable period after first publication", if the source of the first publication is clearly stated. The statute sets no fixed period. This gives a **separate lawful-access route** to the author's accepted manuscript, outside publisher AI clauses. Guides: openaccess.nl[^taverne] and the University of Groningen FAQ[^taverne-rug]. Six months is the usual reading in practice, not the statute (Wikipedia, Joost Taverne[^wikipedia-taverne], secondary, citing openaccess.nl; the openaccess.nl item itself was not opened).
  The amendment gives the author a right to share. It does not give third parties a right to redistribute (Auteurswet[^auteurswet]; gateway doc 12).

## Further reading
- [Directive 2019/790, WIPO Lex record](https://www.wipo.int/wipolex/en/legislation/details/18927)
- [COMMUNIA, "The Post-DSM Copyright Report", 7 May 2026](https://communia-association.org/2026/05/07/the-post-dsm-copyright-report-new-publication/)
- [JPR Advocaten, "Maakt het trainen van AI inbreuk op auteursrechten?"](https://www.jpr.nl/actueel/maakt-het-trainen-van-ai-inbreuk-op-auteursrechten)

[^dsm-directive]: [Directive (EU) 2019/790, consolidated text (EUR-Lex)](https://eur-lex.europa.eu/legal-content/EN-FR/TXT/?uri=CELEX:32019L0790). Primary. Checked 2026-10-02, not rechecked.
[^ifla-dsm]: [IFLA LPA blog on DSM Art. 3 and 4](https://blogs.ifla.org/lpa/2020/06/10/text-and-data-mining-articles-3-and-4-of-the-eu-dsm/). Secondary. Checked 2026-10-02, not rechecked.
[^kluwer-dsm]: [Kluwer Copyright Blog on DSM Art. 3 and 4](https://legalblogs.wolterskluwer.com/copyright-blog/the-new-copyright-directive-text-and-data-mining-articles-3-and-4/). Secondary. Checked 2026-10-02, not rechecked.
[^communia-contract]: [COMMUNIA, "Implementing the new EU protections against contractual and technological overrides of copyright exceptions", 9 Dec 2019](https://communia-association.org/2019/12/09/implementing-new-eu-protections-contractual-technological-overrides-copyright-exceptions/). Secondary. Checked 2026-10-02, not rechecked.
[^garrigues]: [Garrigues, "AI and copyright: from 'machine-readable' to 'machine-actionable'"](https://www.garrigues.com/en_GB/garrigues-digital/ai-and-copyright-machine-readable-machine-actionable-opt-out-tdm-question). Secondary. Checked 2026-10-02, not rechecked.
[^boek9-15n]: [Auteurswet artikel 15n (boek9.nl)](https://www.boek9.nl/wetteksten/auteurswet/artikel-15n). Primary. Checked 2026-10-02, not rechecked.
[^boek9-15o]: [Auteurswet artikel 15o (boek9.nl)](https://www.boek9.nl/wetteksten/auteurswet/artikel-15o). Primary. Checked 2026-10-02, not rechecked.
[^databankenwet]: [Databankenwet art. 4a (InView)](https://www.inview.nl/document/id2b59d651321f4f8cbd4469d94da477f6/databankenwet-artikel-4a-diverse-beperkingen-07-06-2021-tot). Secondary copy of the statute. Checked 2026-10-22.
[^auteurswet]: [Auteurswet (wetten.overheid.nl), art. 15n, 15o and 25fa](https://wetten.overheid.nl/BWBR0001886/). Primary. Checked 2026-10-22.
[^taverne]: [Taverne amendment (openaccess.nl)](https://www.openaccess.nl/en/policies/open-access-in-dutch-copyright-law-taverne-amendment). Secondary. Checked 2026-10-02, not rechecked.
[^taverne-rug]: [Taverne FAQ (University of Groningen library)](https://www.rug.nl/library/open-access/faq/faq-oa-copyright/taverne?lang=en). Secondary. Checked 2026-10-02, not rechecked.
[^wikipedia-taverne]: [Joost Taverne (Wikipedia)](https://en.wikipedia.org/wiki/Joost_Taverne). Secondary. Checked 2026-12-02.
