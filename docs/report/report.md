# Bots at Dutch repositories of open research output: what is known, and how to find out

SURF · Line 3 (technical) · 2026-12-02

This report is for the working group "Trainen van AI met wetenschappelijke werken". It checks the premises behind the scenarios in the group's *Possible Solutions* document (v3) against the evidence, and proposes how to test the ones that matter. The group works in three lines, and this report is the technical line (line 3). *Possible Solutions* (v3) and its additions are unpublished working-group documents; this report quotes them only for the scenarios and premises it checks. The evidence comes from the [research folder](../research/README.md), where each source is cited at the claim.

Two questions run through the report. The first is how a bot **behaves**: v3 sorts bots into 1 = well-behaving, 2 = naive bad and 3 = advanced bad. The second is whether the repository team **welcomes the use** the bot serves: discovery, archiving, research, AI training, resale. Addition 13 to v3 sets out this second question and shows that it cuts across the three groups. A well-behaved crawler can serve a use the repository team does not welcome, and a welcome harvester can behave badly. Which uses a repository team welcomes is for lines 1 and 2 to weigh; how bots behave, and what each choice costs, is for line 3.

## 1. What is known

Most evidence comes from outside the Netherlands, and most of it is self-reported. Almost all of it is about behaviour and load.

- **Surveys.** In a COAR survey[^coar-survey] of 66 repositories, over 90% reported aggressive bots, usually more than once a week. In a GLAM-E Lab survey[^glame], 39 of 43 heritage institutions saw traffic rise, and 27 of those blamed AI training bots. Neither gives shares of load by bot type.
- **Single reports.** SourceHut's git service was down for a week[^sourcehut] in March 2025. OAPEN was down "for a day or two", as reported by Eric Hellman[^hellman]. At BMJ, bot traffic has surpassed[^mulvany] real user traffic. Read the Docs cut its bandwidth by 75%[^rtd] by blocking AI crawlers. Duke's library archives blocked over 4 million requests a day[^lwn-anubis] with a proof-of-work challenge (as reported by LWN).
- **Operators' own figures.** Wikimedia reports[^wikimedia-crawlers] that bots make about 35% of pageviews but at least 65% of its most expensive traffic. Zenodo reports[^zenodo-jan] automated clients that try to get around its rate limits.
- **Vendor data.** Cloudflare reports[^cf-radar] that 80% of AI crawling on its network is for training. It also reported[^cf-perplexity] undeclared crawling by Perplexity, which Perplexity attributes[^perplexity-reply] largely to a third-party browser service.
- **Who the bots are.** A study[^arxiv-robots] found that AI crawlers follow robots.txt inconsistently. LWN[^lwn-2026] found the crawlers of large AI companies identifiable and mostly compliant, and found no evidence that they use residential proxies. It also describes requests from millions of addresses, each used two or three times.
- **Welcome traffic caught by defences.** BMJ's bot protection broke[^mulvany] institutional access and some internal APIs. Duke's challenge caused about 12 user problems a week. Delpher's and DBNL's robots.txt ask every crawler outside an allow-list, research harvesters included, to stay out ([caught in the net](../research/problems.md#caught-in-the-net)).
- **Welcome use turning unwelcome.** Over 340 local news outlets now limit the Internet Archive[^nieman-ia], out of concern that AI companies take their content from it.
- **Members' experience (v3).** UvA reports that the scrapers causing the most trouble use residential addresses and headless browsers, and that simple scrapers are not the ones that cause overload. WUR Library runs a gateway in front of its services, with a block page and a request ID for people blocked by mistake.
- **Dutch repositories.** [No public load figures](../research/solutions/technical/measuring-bot-traffic/README.md) for Dutch research repositories were found. What is known are the defences, from probes of a few requests each in October 2026 ([details](../research/landscape/netherlands.md)). DANS Data Stations and DataverseNL run a proof-of-work challenge. Delpher, DBNL, DataverseNL and SURFsharekit deny most bots in robots.txt. The Pure Portals of eleven universities sit behind Cloudflare and send `tdm-reservation: 0`, which states that text and data mining rights are *not* reserved.

So the problem is real and widely reported. Which bots cause the load at a given repository, and how much of it serves a use the repository team welcomes, is not known, at Dutch repositories or elsewhere.

## 2. What the scenarios rely on

| Premise in v3 | Question | Evidence | State |
|---|---|---|---|
| **P1** Group 3 causes the overload | Behaviour | UvA's experience; Wikimedia and Hellman describe disguised scrapers; LWN finds the large AI crawlers identifiable. No source gives a share. | Plausible, not measured |
| **P2** Group 2 is rare | Behaviour | No source found either way. | Untested |
| **P3** Blocking hits people too | Both | BMJ, Duke, and Delpher's and DBNL's allow-lists show defences stopping research harvesters as well as people. No source was found that measures how much welcome traffic a defence stops. | Supported; size unknown |
| **P4** Scenario B serves "the compliant majority" | Use, for bots that behave well | Compliance with robots.txt is inconsistent[^arxiv-robots]; operators exempt user-driven fetches from robots.txt ([policies](../research/solutions/rules-and-norms/codes-of-conduct/crawler-operator-policies.md)). If P1 holds, the compliant bots are not where most load comes from. | Untested, and in tension with P1 |
| **P5** AI agents prefer JSON endpoints | Behaviour | No source found. One vendor's test on its own site saw HTML fetched far more often than Markdown copies (Otterly; not yet in the research folder). | No support found |
| **P8** Scenario A is the current situation | Both | Several Dutch repositories already run challenges, deny-by-default robots.txt or a CDN that blocks known AI crawlers by default[^mit-default]. | Not the case for several repositories |

P1, P3 and P4 carry the most weight. If group 3 causes most of the load, B's signals, keys and verification reach the bots that cause little of it. If group 1 causes much of it, B could work well, and a bulk route could move that load. Both cannot be true at the same repository. P3 sets the price of any defence: what it stops of the traffic the repository team wants. A measurement decides which holds where.

## 3. How to test them

Access logs answer most of this. [Peil](../peil/README.md) is a small kit that a repository team runs on its own logs. It reports the share of requests, bytes and time per bot class, which bots sign their requests, how often each bot asks for paths that robots.txt denies, and whether a bot's claimed name matches the addresses its operator publishes. The report holds network prefixes only, never full IP addresses.

Peil measures behaviour directly. Use it can only infer from the name a bot declares, and only for bots that declare one. Its classes are AI bots, search engines, other bots and browsers. Metadata harvesters have no class of their own, because their User-Agents are not published; their OAI-PMH requests are counted apart. Read together with the logs of a defence, that count would show how much harvesting the defence stops (P3). Behaviour probes, such as whether a bot follows a redirect or backs off after a 429, are designed but not built ([design](../peil/design.md)).

Proposed pilot, in waves ([pilot choice](../peil/design.md#choosing-pilot-partners)):

1. **First wave:** DANS Data Stations, DataverseNL and 4TU.ResearchData. SURF runs the infrastructure of the first two and TU Delft Library runs 4TU, so log access should be quick. They differ in defence (none, and two challenge settings) on comparable data. SURFsharekit can join at little cost: its robots.txt denies all bots, so every bot request in its log is a violation.
2. **Second wave:** Utrecht's DSpace 7, one OJS platform and Delpher, to cover publications, journals and heritage. WUR and UvA are added here as candidates: their experience shaped v3, and both already run a gateway or a web application firewall whose logs would show what it stops.
3. **Alongside:** the Pure Portals through UKB, with the report filled in by the vendor.

Start with logs only. If bots turn out to be a small share of load, stop there. Results in one format can be pooled across repositories. COAR runs a resource site on bots[^coar-dwb], but no pooled log data was found there. A Dutch pooled result could be offered to it.

## 4. What results would mean for the scenarios

These are judgements about what each result would imply, not results. Each names the cell of addition 13 it concerns.

- **Bots that behave well cause much of the load** (top row). Scenario B's protocols, keys and rate limits reach them, and a bulk route can take their load off the repository. Whether to serve or refuse them then turns on use, which is a choice for lines 1 and 2, not a technical one.
- **Disguised scrapers cause most of the load** (behaves badly, unwelcome use). B's signals and keys do not reach them. Capacity, caching and shared monitoring (B's "collectivity") matter more than terms. Scenario C would protect content only by closing it, which v3 itself notes runs against open science.
- **Welcome traffic is caught in defences** (welcome use, either row). A lane for identified research use gains weight. C's federated identity could serve as such a lane without closing content to everyone else, as in the "between B and C" variant in v3.
- **P8 in any case.** Scenario A describes no Dutch repository measured so far. Defences are already in place, mostly chosen by the platform or vendor, and they act on behaviour, not use. The baseline for comparing scenarios is "open with ad-hoc defences".

## 5. Considerations for lines 1 and 2

These come out of the technical work. They are for lines 1 and 2 to weigh, not decided here.

- **Lines 1 and 2: which uses do repository teams welcome?** Scenario A lists open academic language models as a benefit; its risks list commercial AI products. A shared answer, per kind of content, would tell line 3 which cell each bot belongs in, and so which defence costs are worth paying.
- **Line 1: a welcome use can lead to an unwelcome one.** The news outlets limiting the Internet Archive did so because of what others take from it. Harvesters and aggregators of research output raise the same question: blocking an AI crawler at the repository does not stop the content reaching it another way.
- **Line 2: what counts as a valid reservation.** Courts have not settled what a machine-readable opt-out looks like ([case law](../research/context/case-law.md)). Which signal a repository team sends, and whether bots read it, depends on that answer.
- **Line 2: logs are personal data.** Measuring bots means processing IP addresses, which can be personal data. A pilot would need a legal basis and data minimisation; Peil's report keeps network prefixes only. The research folder covers personal data in training sets ([personal data](../research/context/personal-data.md)), not in logs, so this point is a judgement, not a sourced finding.
- **Line 2: obligations reach only some bots.** The AI Act's copyright duties fall on providers of general-purpose AI models ([AI Act](../research/context/ai-act.md)). Scrapers that sell data on, or hide who they are, are not reached this way.
- **Line 1: "open for reading" versus "open for training".** One AI operator now says it recognises a "no AI training" signal; whether it honours it has not been tested ([claims](../research/claims.md), U13 and U62). Whether universities want to send such a signal is a question about the publication process, not about technology.

## 6. A note on the proof of concept

A gateway was built as a design sketch, with bots written for the test. It shows nothing about how real bots behave. Its use here is that it made the premises explicit: that declared bots cause much of the load, that a bulk route moves them, and that bots will request tokens ([gateway](../gateway/README.md)).

[^coar-survey]: [Open repositories are being profoundly impacted by AI bots and other crawlers: results of a COAR survey](https://coar-repositories.org/news-updates/open-repositories-are-being-profoundly-impacted-by-ai-bots-and-other-crawlers-results-of-a-coar-survey/). Study. Checked 2026-10-22.
[^glame]: [Are AI bots knocking cultural heritage offline? (GLAM-E Lab, June 2025)](https://www.glamelab.org/files/Are_AI_Bots_Knocking_Cultural_Heritage_Offline.pdf). Study. Checked 2026-10-22.
[^sourcehut]: [git.sr.ht outage due to LLM crawlers (SourceHut status)](https://status.sr.ht/issues/2025-03-17-git.sr.ht-llms/). Primary. Checked 2026-10-22.
[^hellman]: [AI bots are destroying Open Access (Go To Hellman, 21 March 2025)](https://go-to-hellman.blogspot.com/2025/03/ai-bots-are-destroying-open-access.html?m=1). Secondary. Checked 2026-10-22.
[^mulvany]: [AI bot traffic: a real problem right now (Ian Mulvany, BMJ, 25 March 2025)](https://world.hey.com/ian.mulvany/ai-bot-traffic-a-real-problem-right-now-a6a513a3). Primary. Checked 2026-10-22.
[^rtd]: [AI crawlers need to be more respectful (Read the Docs, July 2024)](https://about.readthedocs.com/blog/2024/07/ai-crawlers-abuse/). Primary. Checked 2026-10-22.
[^lwn-anubis]: [Anubis sends AI scraperbots to a well-deserved fate (LWN, 10 July 2025)](https://lwn.net/Articles/1028558/). Secondary. Checked 2026-10-22.
[^wikimedia-crawlers]: [How crawlers impact the operations of the Wikimedia projects (Wikimedia Diff, 1 April 2025)](https://diff.wikimedia.org/2025/04/01/how-crawlers-impact-the-operations-of-the-wikimedia-projects/). Primary. Checked 2026-10-22.
[^zenodo-jan]: [Zenodo: improvements and support expectations (28 January 2026)](https://blog.zenodo.org/2026/01/28/2026-01-28-improvements-and-support-expectations/). Primary. Checked 2026-10-22.
[^cf-radar]: [The crawl-to-click gap: Cloudflare data on AI bots, training, and referrals (Cloudflare)](https://blog.cloudflare.com/crawlers-click-ai-bots-training/). Primary. Checked 2026-10-22.
[^cf-perplexity]: [Perplexity is using stealth, undeclared crawlers (Cloudflare, 4 August 2025)](https://blog.cloudflare.com/perplexity-is-using-stealth-undeclared-crawlers-to-evade-website-no-crawl-directives/). Primary. Checked 2026-10-22.
[^perplexity-reply]: [Agents or bots? (Perplexity, 4 August 2025)](https://hub-prod.perplexity.ai/hub/blog/agents-or-bots-making-sense-of-ai-on-the-open-web). Primary. Checked 2026-10-22.
[^arxiv-robots]: [Scrapers selectively respect robots.txt directives (arXiv:2505.21733)](https://arxiv.org/abs/2505.21733). Study. Checked 2026-10-02.
[^lwn-2026]: [An update on the scraper situation (LWN, 10 July 2026)](https://lwn.net/Articles/1081915/). Secondary. Checked 2026-10-22.
[^nieman-ia]: [More than 340 local news outlets are limiting the Internet Archive's access (Nieman Lab, 20 May 2026)](https://www.niemanlab.org/2026/05/more-than-340-local-news-outlets-are-limiting-the-internet-archives-access-to-their-journalism/). Secondary. Checked 2026-10-22.
[^mit-default]: [Cloudflare will now block AI bots from crawling its clients' websites by default (MIT Technology Review, 1 July 2025)](https://www.technologyreview.com/2025/07/01/1119498/cloudflare-will-now-by-default-block-ai-bots-from-crawling-its-clients-websites/). Secondary. Checked 2026-10-02, not rechecked.
[^coar-dwb]: [COAR, Dealing with Bots](https://dealing-with-bots.coar-repositories.org/). Primary. Checked 2026-10-22.
