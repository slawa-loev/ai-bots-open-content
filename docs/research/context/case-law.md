# Case law, studies and the European Parliament report

This is not legal advice. Last checked: 2026-12-07. Court status is as of 2026-12-07 for the C-250/25 row, as of 2026-12-01 for the HowardsHome, GEMA and ANI rows, and as of 2026-10-22 for the rest. Most sources are law-firm notes and news, not the judgments. The DPG Media judgment was read in full text (ECLI:NL:RBAMS:2024:6563); the others were not.

## EU and member states
| Case | Court and date | Holding | Why it matters |
|------|----------------|---------|----------------|
| **Kneschke v LAION** | LG Hamburg 2024; **OLG Hamburg 10 Dec 2025** (5 U 104/24) | LAION's dataset building fell under the research exception (§ 60d UrhG), even though commercial firms may reuse the data later. A plain-language ban in website terms does **not** meet the machine-readable test (§ 44b(3) UrhG): it must be machine-**actionable** in practice. (Bird & Bird[^case-law]); Technology's Legal Edge[^tle-5u104-24]; Heise[^heise-olg-hamburg]) | Only structured signals count as binding opt-outs. Licence prose does not. |
| **DPG Media et al. v HowardsHome** | Rechtbank Amsterdam, 30 Oct 2024 (ECLI:NL:RBAMS:2024:6563). Appeal: Gerechtshof Amsterdam, 20 Oct 2026 (ECLI not found; cassation possible until 20 Jan 2027) | First Dutch ruling on art. 15o. The court found the publishers had not shown a sufficient machine-readable reservation on their websites (para. 4.33). HowardsHome's uncontested statement was that the publishers' robots.txt blocked only certain AI bots. The court let HowardsHome rely on art. 15o, found no harm to normal exploitation (4.38), held that the press publishers' right was not infringed (hyperlinks and snippets of about 150 characters, 4.6, 4.11 to 4.12), and dismissed all claims (5.1). (judgment[^howardshome]; CMS tracker[^cms-howardshome]; Kluwer Copyright Blog[^kluwer-howardshome]; IPKat[^ipkat-nl]) | On appeal, the court of appeal ruled on 20 October 2026[^kluwer-howardshome-appeal] that the activity is not TDM. It therefore did not rule on how an opt-out must be expressed, and it referred nothing to the CJEU. It also held that alerts of about 150 characters are too long to count as very short extracts, so the press publishers' right was infringed. The first-instance remarks on a machine-readable reservation carry little weight now ([U14](../claims.md), [U52](../claims.md)). |
| **GEMA v OpenAI** | LG München I, 11 Nov 2025; appeal to the OLG München reported. Unverified ([U18](../claims.md)): a secondary source, seen only as a search snippet, gives the docket as 6 U 3662/25 e and reports no decision as of 28 Sep 2026 | Memorised lyrics in model weights count as reproduction. Reproducing them in output is a separate infringement. (GEMA[^gema]; CMS[^cms-gema]; Library of Congress, 13 Jan 2026[^loc-monitor]) | Lawful training does not make outputs safe. TDM clearance covers input only. |
| **Like Company v Google** | CJEU **C-250/25**, hearing 10 Mar 2026; Advocate General Szpunar delivered his Opinion on 3 Nov 2026[^curia-c250-25] ([U51](../claims.md)). No judgment yet (as of 2026-12-07). A search summary and IPKat[^ipkat-like] say he advises that the questions on training are inadmissible; IPKat adds that he remarked that training is as a general rule allowed under the TDM exception, subject to the opt-out. Both are secondary; the Opinion itself was not read ([U61](../claims.md)) | First CJEU case on generative AI and TDM. May decide whether on-demand retrieval and summarising is TDM at all. (DDG[^c-250-25]; GRUR International[^grur-like-company]) | The line between training and retrieval is provisional until the judgment. |
| **Getty v Stability AI** | UK High Court, 4 Nov 2025 | The model is not an "infringing copy"; narrow trademark finding on watermarks. (Cleary Gottlieb[^cleary-getty]; Mayer Brown[^mayerbrown-getty]) | UK law. Not transferable to the DSM framework. |

## Elsewhere
- **ANI v OpenAI, Delhi High Court, 24 July 2026.** An interim order refused ANI an injunction. Storing works to train a model falls prima facie under s.52(1)(a), "private or personal use, including research"; the main suit is pending. Source: secondary commentary (Bar & Bench; EU IP Helpdesk news item) and Digital Policy Alert[^dpa-ani]. The order itself was not read, so the holding is unverified ([U53](../claims.md)).

## United States (context only)
| Case | Outcome |
|------|---------|
| **Bartz v Anthropic** | Training on bought books was fair use; pirated copies were not. Settled for $1.5B (Aug 2025). (Akin Gump[^akingump-bartz]; Kluwer[^kluwer-bartz]) |
| **Kadrey v Meta** | Fair use on a thin record for 13 plaintiffs; the judge warned training "could be unlawful in many circumstances". (Akin Gump[^akingump-kadrey]; Robins Kaplan[^robinskaplan-kadrey]) |
| **Thomson Reuters v Ross** | District court: no fair use where the tool competes directly; **affirmed by the Third Circuit on 29 Sep 2026**: the public order says only "AFFIRMED"; a later update to the report says the full opinion was unsealed. (Copyright Lately[^copyrightlately-3rd-circuit]; Technology.org[^technology-org-ross]) |

US law is a case-by-case test after the fact. EU law has fixed exceptions with an opt-out decided in advance. US cases shape lab behaviour but are not EU or Dutch law.

## Studies and reports
- **EUIPO study, 2025** (EUIPO[^euipo-study]; Taylor Wessing[^taylorwessing-euipo]). It found no single technical opt-out standard: "no standard mechanism — legal or technical — … effectively facilitates or enforces" Art. 4 opt-outs. The Robots Exclusion Protocol "lacks enforceability and sufficient granularity". It recommends federated reservation registries.
- **European Parliament study, 2025** (PE 774.095) (study[^ep-study]774095_EN.pdf); Jones Day[^jonesday-ep-study]). Jones Day summarises it as calling for an overhaul of the opt-out regime.
- **European Parliament own-initiative report, March 2026.** Adopted without a clear path forward (COMMUNIA, 10 Mar 2026[^communia-ini]).

## Further reading
- [Lexology/InsideTechLaw on the Hamburg ruling, Dec 2025](https://www.insidetechlaw.com/blog/2025/12/machine-readable-opt-outs-and-ai-training-hamburg-court-clarifies-copyright-exceptions)
- [4iP Council, case law summary of Kneschke v LAION](https://www.4ipcouncil.com/research/case-law-summary-robert-kneschke-vs-laion-ev)
- [Rob Harrison EU Substack, "Dutch Court clarifies Text and Data Mining Rights"](https://robharrisoneu.substack.com/p/dutch-court-clarifies-text-and-data)
- [AI Lawsuit Tracker, GEMA v OpenAI](https://ailawsuittracker.com/cases/gema-v-openai/)
- [AIxLawClub, "Memorisation as Reproduction"](https://aixlawclub.substack.com/p/munich-court-rules-against-openai)
- [European Copyright Society comment on C-250/25](https://link.springer.com/article/10.1007/s40319-026-01717-6)
- [Schjødt on the first CJEU referral](https://schjodt.com/news/cjeu-first-referral-on-copyright-vs-ai)
- [IPKat, "CJEU receives first referral on chatbots and copyright"](https://ipkitten.blogspot.com/2025/05/cjeu-receives-first-referral-on.html)
- [Pebblous on the CJEU hearing](https://blog.pebblous.ai/report/eu-cjeu-llm-copyright-tdm/en/)
- [Ropes & Gray](https://www.ropesgray.com/en/insights/viewpoints/102lvxe/getty-image-loses-copyright-infringement-claim-against-stability-ai-in-uks-first), [Latham & Watkins](https://www.lw.com/en/insights/getty-images-v-stability-ai-english-high-court-rejects-secondary-copyright-claim) on Getty v Stability AI
- [InsideTechLaw on the Bartz settlement](https://www.insidetechlaw.com/blog/2025/09/bartz-v-anthropic-settlement-reached-after-landmark-summary-judgment-and-class-certification)
- [DWT on Thomson Reuters v Ross, round one](https://www.dwt.com/blogs/artificial-intelligence-law-advisor/2025/02/reuters-ross-court-ruling-ai-copyright-fair-use)
- [ABA, "Thomson Reuters v. Ross, One Year Later", Sept 2026](https://www.americanbar.org/groups/business_law/resources/business-law-today/2026-september/thomson-reuters-v-ross-one-year-later/)
- [NEMO on the Parliament report](https://www.ne-mo.org/news-events/article/european-parliament-report-on-copyright-and-generative-ai/), [EWC analysis](https://europeanwriterscouncil.eu/analysis-adopted-voss-report/), [EPRS At A Glance](https://www.europarl.europa.eu/RegData/etudes/ATAG/2026/782674/EPRS_ATA(2026)782674_EN.pdf)
- [European Parliament, adopted text TA-10-2026-0066 on copyright and generative AI (NL)](https://www.europarl.europa.eu/doceo/document/TA-10-2026-0066_NL.html)

[^case-law]: [Bird & Bird on OLG Hamburg](https://www.twobirds.com/en/insights/2025/germany/higher-regional-court-hamburg-confirms-ai-training-was-permitted-(kneschke-v,-d-,-laion)). Secondary. Checked 2026-10-02, not rechecked.
[^tle-5u104-24]: [Technology's Legal Edge on 5 U 104/24](https://www.technologyslegaledge.com/2025/12/robert-kneschke-v-laion-judgment-of-10-december-2025-ref-5-u-104-24/). Secondary. Checked 2026-10-02, not rechecked.
[^heise-olg-hamburg]: [Heise on OLG Hamburg](https://www.heise.de/en/news/AI-Training-Plain-language-reservation-of-use-not-sufficient-for-OLG-Hamburg-11111575.html). Secondary. Checked 2026-10-02, not rechecked.
[^howardshome]: [Judgment ECLI:NL:RBAMS:2024:6563, Rechtbank Amsterdam (rechtspraak.nl)](https://data.rechtspraak.nl/uitspraken/content?id=ECLI:NL:RBAMS:2024:6563). Primary. Checked 2026-10-22.
[^cms-howardshome]: [CMS case tracker, DPG Media v HowardsHome](https://cms.law/en/alb/publications/artificial-intelligence-and-copyright-case-tracker/the-netherlands-dpg-media-b.v.-mediahuis-nederland-b.v.-mediahuis-nrc-b.v.-v-knowledge-exchange-b.v.-trading-as-howards-home-30-october-2024). Secondary. Checked 2026-10-02, not rechecked.
[^kluwer-howardshome]: [Kluwer Copyright Blog on DPG Media v HowardsHome](https://legalblogs.wolterskluwer.com/copyright-blog/dpg-media-et-al-vs-howardshome-a-national-ruling-on-dsms-press-publishers-rights-and-tdm-exceptions/). Secondary. Checked 2026-10-02, not rechecked.
[^ipkat-nl]: [IPKat on the Dutch ruling, Feb 2025](https://ipkitten.blogspot.com/2025/02/dutch-court-holds-that-tdm-opt-out-must.html). Secondary. Checked 2026-10-02, not rechecked.
[^kluwer-howardshome-appeal]: [Kluwer Copyright Blog on the HowardsHome appeal, 2 Nov 2026](https://legalblogs.wolterskluwer.com/copyright-blog/dpg-media-et-al-vs-howardshome-the-second-instance-dutch-ruling-on-the-press-publishers-right-and-tdm-exceptions/). Secondary. Checked 2026-12-01.
[^gema]: [GEMA, "Landmark ruling against OpenAI"](https://www.gema.de/en/w/landmark-ruling-gema-against-openai). Primary (a party). Checked 2026-10-22.
[^cms-gema]: [CMS on GEMA v OpenAI](https://cms.law/en/deu/legal-updates/gema-vs.-openai-munich-regional-court-i-issues-landmark-copyright-decision). Secondary. Checked 2026-10-02, not rechecked.
[^loc-monitor]: [Library of Congress Global Legal Monitor, 13 Jan 2026](https://www.loc.gov/item/global-legal-monitor/2026-01-13/germany-court-prohibits-memorization-and-reproduction-of-copyrighted-song-lyrics-in-ai-models/). Secondary. Checked 2026-10-02, not rechecked.
[^curia-c250-25]: [Curia, Opinion of Advocate General Szpunar in C-250/25, 3 Nov 2026](https://curia.europa.eu/site/jcms/p1_1000088866/en/). Primary. Checked 2026-12-07; no judgment listed.
[^ipkat-like]: [AG Szpunar's Opinion in Like Company (IPKat, November 2026)](https://ipkitten.blogspot.com/2026/11/ag-szpunars-opinion-in-like-company-is.html). Secondary. Checked 2026-12-07.
[^c-250-25]: [DDG on C-250/25](https://www.ddg.fr/actualite/first-ai-related-reference-to-the-cjeu-preliminary-questions-in-case-c-250-25-like-company-v-google-ireland). Secondary. Checked 2026-10-02, not rechecked.
[^grur-like-company]: [GRUR International on the Like Company referral](https://link.springer.com/article/10.1007/s40319-025-01649-7). Study. Checked 2026-10-02, not rechecked.
[^cleary-getty]: [Cleary Gottlieb on Getty v Stability AI](https://www.clearygottlieb.com/news-and-insights/publication-listing/uk-high-court-issues-landmark-ruling-in-getty-images-v-stability-ai). Secondary. Checked 2026-10-02, not rechecked.
[^mayerbrown-getty]: [Mayer Brown on Getty v Stability AI](https://www.mayerbrown.com/en/insights/publications/2025/11/getty-images-v-stability-ai-what-the-high-courts-decision-means-for-rights-holders-and-ai-developers). Secondary. Checked 2026-10-02, not rechecked.
[^dpa-ani]: [Digital Policy Alert on ANI v OpenAI](https://digitalpolicyalert.org/event/42211-delhi-high-court-dismissed-ani-medias-interim-injunction-application-in-lawsuit-relating-to-copyright-infringement-over-training-ai-models). Secondary. Checked 2026-12-01, from search results, not opened.
[^akingump-bartz]: [Akin Gump on Bartz v Anthropic](https://www.akingump.com/en/insights/ai-law-and-regulation-tracker/district-court-rules-ai-training-can-be-fair-use-in-bartz-v-anthropic). Secondary. Checked 2026-10-02, not rechecked.
[^kluwer-bartz]: [Kluwer on the Bartz settlement](https://legalblogs.wolterskluwer.com/copyright-blog/the-bartz-v-anthropic-settlement-understanding-americas-largest-copyright-settlement/). Secondary. Checked 2026-10-02, not rechecked.
[^akingump-kadrey]: [Akin Gump on Kadrey v Meta](https://www.akingump.com/en/insights/ai-law-and-regulation-tracker/second-district-court-rules-ai-training-can-be-fair-use). Secondary. Checked 2026-10-02, not rechecked.
[^robinskaplan-kadrey]: [Robins Kaplan on Kadrey v Meta](https://www.robinskaplan.com/newsroom/insights/no-harm-no-win-a-cautionary-tale-of-kadrey-v-meta-platforms-inc). Secondary. Checked 2026-10-02, not rechecked.
[^copyrightlately-3rd-circuit]: [Copyright Lately on the Third Circuit decision, 29 Sep 2026](https://copyrightlately.com/thomson-reuters-v-ross-third-circuit/). Secondary. Checked 2026-10-22.
[^technology-org-ross]: [Technology.org on the Ross appeal, Sept 2026](https://www.technology.org/2026/09/30/thomson-reuters-ross-ai-training-appeal-ruling/). Secondary. Checked 2026-10-02, not rechecked.
[^euipo-study]: [EUIPO, "Development of Generative Artificial Intelligence from a Copyright Perspective", 2025](https://www.euipo.europa.eu/en/publications/genai-from-a-copyright-perspective-2025). Study. Checked 2026-10-02, not rechecked.
[^taylorwessing-euipo]: [Taylor Wessing on the EUIPO study](https://www.taylorwessing.com/en/insights-and-events/insights/2025/05/euipo-study-on-generative-ai-and-copyright). Secondary. Checked 2026-10-02, not rechecked.
[^ep-study]: [European Parliament study PE 774.095, 2025](https://www.europarl.europa.eu/RegData/etudes/STUD/2025/774095/IUST_STU(2025)774095_EN.pdf). Study. Checked 2026-10-02, not rechecked.
[^jonesday-ep-study]: [Jones Day on the Parliament study](https://www.jonesday.com/en/insights/2025/08/european-parliaments-new-study-on-generative-ai-and-copyright-calls-for-overhaul-of-optout-regime). Secondary. Checked 2026-10-02, not rechecked.
[^communia-ini]: [COMMUNIA, "Parliament adopts INI report on AI and copyright", 10 Mar 2026](https://communia-association.org/2026/03/10/parliament-adopts-ini-report-on-ai-and-copyright-no-clear-path-forward/). Secondary. Checked 2026-10-02, not rechecked.
