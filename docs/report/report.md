# Bots at Dutch repositories of open research output: what is known, and how to find out

SURF · Technical line · 2026-12-02

Bots are putting load on Dutch repositories of open research output, and repository teams have to decide how to respond without knowing who is behind the traffic. This report gathers what is known, tests the assumptions behind the scenarios that the working group "Trainen van AI met wetenschappelijke werken" is weighing, and proposes how repositories can find out from their own access logs. The scenarios, and the assumptions they rest on, come from the group's *Possible Solutions* document. We numbered the assumptions P1 to P8. The [research folder](../research/README.md) cites each source next to the claim it supports.

Two questions separate one bot from another. The first is how it behaves, and how much it gives away. The group's document sorts bots into three groups, which we call polite, naive and disguised. A polite bot (group 1) says who it is and follows the rules. A naive bot (group 2) breaks the rules and does nothing to hide it. A disguised bot (group 3) breaks the rules and hides what it is, posing as a person with a browser or as a polite bot.

The second question is what the bot's output is used for (discovery, archiving, research, AI training, resale) and whether the repository team welcomes that use. A log shows behaviour directly. It shows use only indirectly: from the name a bot declares, and only for bots that declare one. A use can also be welcome on conditions, such as at a limited rate, through a bulk route or with attribution.

The two questions span two independent dimensions: polite, naive or disguised behaviour against a welcome or unwelcome use. A polite crawler can serve a use the repository team does not welcome, and a harvester for a welcome use can behave badly.

## 1. What is known

Most evidence comes from outside the Netherlands. Some of it is accounts of what happened (surveys, incident reports), some is figures that an operator or vendor measured on its own traffic, and a little is studies by others. Almost all of it is about behaviour and load.

- **Surveys.** In a COAR survey[^coar-survey] of 66 repositories, over 90% reported aggressive bots, usually more than once a week. In a GLAM-E Lab survey[^glame], 39 of 43 heritage institutions saw traffic rise, and 27 of those blamed AI training bots. Neither gives shares of load by bot type.
- **Single reports.** SourceHut's git service was down for a week[^sourcehut] in March 2025. OAPEN was down "for a day or two", as reported by Eric Hellman[^hellman]. At BMJ, bot traffic has surpassed[^mulvany] real user traffic. Read the Docs cut its bandwidth by 75%[^rtd] by blocking AI crawlers. Duke's library archives blocked over 4 million requests a day[^lwn-anubis] with a proof-of-work challenge (as reported by LWN).
- **Operators' figures from their own traffic.** Wikimedia reports[^wikimedia-crawlers] that bots make about 35% of pageviews but at least 65% of its most expensive traffic. Zenodo reports[^zenodo-jan] automated clients that try to get around its rate limits.
- **Vendors' figures from their own networks.** Cloudflare reports[^cf-radar] that 80% of AI crawling on its network is for training. It also reported[^cf-perplexity] undeclared crawling by Perplexity, which Perplexity attributes[^perplexity-reply] largely to a third-party browser service.
- **Studies by others: who the bots are.** A study[^arxiv-robots] found that AI crawlers follow robots.txt inconsistently. LWN[^lwn-2026] found the crawlers of large AI companies identifiable and mostly compliant, and found no evidence that they use residential proxies. It also describes requests from millions of addresses, each used two or three times.
- **Welcome traffic caught by defences.** BMJ's bot protection broke[^mulvany] institutional access and some internal APIs. Duke's challenge caused about 12 user problems a week. Delpher's and DBNL's robots.txt ask every crawler outside an allow-list, research harvesters included, to stay out ([caught in the net](../research/problems.md#caught-in-the-net)).
- **Welcome use turning unwelcome.** Over 340 local news outlets now limit the Internet Archive[^nieman-ia], out of concern that AI companies take their content from it.
- **Members' experience.** In the group's document, UvA reports that the scrapers causing the most trouble use residential addresses, full browsers that solve JavaScript challenges and AI that imitates human behaviour, and that simple scrapers are not the ones that cause overload. WUR Library runs a gateway in front of its services, with a block page and a request ID for people blocked by mistake.
- **Dutch repositories.** [No public load figures](../research/solutions/technical/measuring-bot-traffic/README.md) for Dutch research repositories were found. What is known are the defences, from tests of a few requests each in October 2026 ([details](../research/landscape/netherlands.md)). DANS Data Stations and DataverseNL run a proof-of-work challenge. Delpher, DBNL, DataverseNL and SURFsharekit deny most bots in robots.txt. The Pure Portals of eleven universities run behind Cloudflare and send `tdm-reservation: 0`, which states that text and data mining rights are *not* reserved.

So the problem is real and widely reported. Which bots cause the load at a given repository, and how much of it serves a use the repository team welcomes, is not known, at Dutch repositories or elsewhere.

Defences are widely used, and for some there is evidence of an effect. Read the Docs measured its bandwidth before and after blocking, and Duke counted the requests its challenge stopped. No source shows a defence that stops bots posing as people with a browser, and the defences that stop the others catch welcome traffic too. None has been measured at a Dutch repository. The research folder rates every solution the same way: undocumented, an effect stated, an effect shown in before-and-after figures, or no effect found ([research folder](../research/README.md)).

## 2. Kinds of bots

Bots also differ in what they do, and that decides how each can be dealt with. A kind is a different question from the three behaviour groups: each kind can show more than one kind of behaviour, and serve more than one use. We distinguish four kinds ([details](../gateway/15-bot-groups-and-crawl-scale.md)).

| Kind | What it does | Behaviour it usually shows | Use it usually serves |
|---|---|---|---|
| **Crawlers** | Follow links across many sites, with many workers that keep almost no state per site (`GPTBot`, `ClaudeBot`, `CCBot`). | Mostly polite: they name themselves and read robots.txt, though not always consistently[^arxiv-robots]. | Search indexing and AI training. Whether a repository team welcomes either differs. |
| **Harvesters** | Collect records through an interface such as OAI-PMH, in long harvests by few operators (CORE, BASE, OpenAlex, research groups). | Polite, and willing to check in with a repository. | Aggregation, research and archiving. Mostly welcome. |
| **Scrapers** | Take content from pages by any means: rotating User-Agents, residential addresses, hosted browsers, or ignoring robots.txt. | Naive or disguised. | Whatever the scraper wants, whatever the terms. Rarely known. |
| **Agents** | Fetch a page because a person just asked (`ChatGPT-User`, `Claude-User`, `Perplexity-User`), a few requests per task. | They name themselves, but operators say robots.txt may not apply to such fetches ([policies](../research/solutions/rules-and-norms/codes-of-conduct/crawler-operator-policies.md)). | Answering one person's question. Whether that is welcome is not settled. |

The table shows usual cases only. The undeclared crawling that Cloudflare reported[^cf-perplexity] is a crawler that did not name itself, so a crawler can be disguised, and a harvester can break the rules too.

The kinds matter because they ask different things of a defence. A crawler fleet keeps no state per site, so anything that needs a token for each repository does not suit it. A harvester will check in once. A scraper takes part in nothing, so only checks at the repository's own edge reach it. An agent works in short sessions with a person waiting for the answer. Which kind causes the load at a given repository is not known either.

## 3. What the scenarios rely on

The working group's document sets out three scenarios for the longer term.

- **Scenario A, open access.** Repositories stay fully open to automated use by public and commercial parties, and add capacity (CDNs, bulk data sets) to carry the load. This is the present situation, with a short-term fix for server load.
- **Scenario B, regulated and semi-open access.** Access for AI training is encouraged on stated conditions. It rests on rules for the compliant majority and on deterrence, with no technical wall. Repositories tie access rules to legal terms (TDM opt-outs, licences) through machine-readable licence headers, API keys, User-Agent verification and rate limits, and they monitor traffic together. It does not keep bad bots out.
- **Scenario C, controlled access through identification.** Access only after authentication through the academic federation (eduGAIN, SURFconext), with rules based on user attributes, and AI training inside a protected national or European environment. It protects rights strongly, but it shuts out people outside the federation, which runs against open science.

A variant between B and C offers open reading to people without a login, plus a separate bulk and API channel with higher limits for bots that sign their requests and accept machine-readable terms (TDM reservation, RSL).

The assumptions below are what these scenarios rely on.

| Assumption (numbered by us) | Question | Evidence | State |
|---|---|---|---|
| **P1** Disguised scrapers (group 3) cause the overload | Behaviour | UvA's experience; Wikimedia and Hellman describe disguised scrapers; LWN finds the large AI crawlers identifiable and found no evidence that they use residential proxies. No source gives a share. Disguised bots look like browsers in a log, so counting them would need tests of how a client behaves. | Plausible, not measured |
| **P2** Naive scrapers (group 2) are rare | Behaviour | The group's experience is that they are becoming rare; we found no measurement. These bots give themselves away, so a log can count them: many requests from one address (the group's example), or an empty or default-tool User-Agent. | Untested |
| **P3** Blocking hits people too | Both | The group's concern is people blocked by mistake; WUR Library answers it with a block page and a request ID. BMJ, Duke, and Delpher's and DBNL's allow-lists show defences stopping research harvesters as well as people. No source was found that measures how much welcome traffic a defence stops. | Supported; size unknown |
| **P4** Scenario B serves "the compliant majority" | Use, for polite bots | Compliance with robots.txt is inconsistent[^arxiv-robots]; operators exempt user-driven fetches from robots.txt ([policies](../research/solutions/rules-and-norms/codes-of-conduct/crawler-operator-policies.md)). Operators commit only to robots.txt, and we found no measurement of a bot obeying TDMRep, Content Signals or aipref, nor a crawler that calls an RSL licence server ([gap analysis](../research/gap-analysis.md)). A User-Agent is only a claim, so verifying it means checking it against the addresses operators publish (§4). If P1 is right, the compliant bots are not where most load comes from. | Untested, and in tension with P1 |
| **P5** Some AI agents prefer JSON endpoints | Behaviour | The group's document says some do; we found no source. One vendor's test on its own site saw HTML fetched far more often than Markdown copies (Otterly; not yet in the research folder). | No support found |
| **P6** A bulk channel draws bots away from the website | Behaviour | The group's document names arXiv, OpenAlex and Wikimedia as showing it works. We found no measured switch from crawling to a dump. Project Gutenberg still gets "a million requests" beside its bulk feeds[^hellman], and Wikimedia pairs its dumps with discouraging scraping and a paid tier ([data dumps](../research/solutions/technical/bulk-downloads/data-dumps.md)). | No measurement found |
| **P7** Bots check in when offered an incentive such as higher limits | Behaviour | We found no case of a bot checking in with a repository, and know of no major AI crawler that uses tokens. The proof of concept shows the steps work for bots we wrote ourselves, which says nothing about real ones (§7). | No support found |
| **P8** Scenario A is the current situation | Both | Several Dutch repositories already run challenges, deny-by-default robots.txt or a CDN that blocks known AI crawlers by default[^mit-default]. | Not the case for several repositories |

P1, P3 and P4 carry the most weight. If disguised scrapers cause most of the load, B's statements of allowed use, keys and verification work on the bots that cause little of it. If polite bots cause much of it, B could work well, though its bulk route depends on P6 and P7, which have no support so far. Both cannot be true at the same repository. P3 is about what any defence costs: how much of the traffic the repository team wants does it stop as well? Measuring at each repository would show which of these is the case there.

## 4. How to test them

Most of these questions can be answered from access logs. That is what [Peil](../peil/README.md) is for: a lightweight tool that a repository team runs on its own logs. Its report shows how requests, bytes and time are divided over the bot classes, which bots sign their requests, how often each bot asks for paths that robots.txt denies, and whether a bot's claimed name matches the addresses its operator publishes. It keeps network prefixes only, never full IP addresses.

Peil directly sees how a bot behaves, but not how the content is used. That it can only infer from the name a bot declares, and only for bots that declare one. Peil sorts traffic into four classes: AI bots, search engines, other bots and browsers. A bot that presents a browser's User-Agent counts as a browser. Metadata harvesters don't get a class of their own, because their User-Agents are not published, but Peil does count their OAI-PMH requests separately. Put next to the logs of a defence mechanism, that count would show how much harvesting the mechanism stops (P3). We have also designed behaviour tests, such as whether a bot follows a redirect or backs off after a 429, but we have not built them yet ([design](../peil/design.md)).

We propose a pilot in steps ([pilot choice](../peil/design.md#choosing-pilot-partners)):

1. **First step:** DANS Data Stations, DataverseNL and 4TU.ResearchData. SURF runs the infrastructure of the first two and TU Delft Library runs 4TU, so obtaining the logs should be possible. Their data is comparable, but their defences differ: none vs. a challenge at two different settings. SURFsharekit, the repository SURF runs for universities of applied sciences, can be easily added. Its robots.txt denies all bots, so every bot request in its log is a violation.
2. **Second step:** Utrecht's DSpace 7, one OJS platform and Delpher, to cover publications, journals and digitised collections. We add WUR and UvA here as candidates. Their experience shaped the group's document, and WUR runs a gateway whose logs would show what it stops.
3. **Alongside:** the Pure Portals through UKB, with the report filled in by the vendor.

Start with logs only, and if bots turn out to be a small share of the load, stop there. If every repository reports in the same format, the results can be combined. COAR runs a resource site on bots[^coar-dwb], but we found no log data from several sites there, so the combined Dutch results could be offered to it.

## 5. What results would mean for the scenarios

These are our judgements of what each result would mean; none of it has been measured. For each, we give the cell of the grid it concerns.

- **Polite bots cause much of the load** (polite row). Scenario B's protocols, keys and rate limits work on them, and a bulk route might take their load off the repository, if P6 holds. Whether to serve or refuse them then depends on the use, and that is for the vision and legal lines to decide.
- **Disguised scrapers cause most of the load** (disguised row, unwelcome use). B's statements and keys have no effect on them. Capacity, caching and shared monitoring (part of B's "collectivity") matter more than terms. Scenario C would protect content only by closing it, which the group's document itself notes runs against open science.
- **Welcome traffic is caught in defences** (welcome use, any row). A lane for identified research use gains weight. The variant between B and C in the group's document offers one: open reading for everyone, and a bulk and API channel for bots that sign their requests.
- **P8 in any case.** Scenario A describes no Dutch repository measured so far. Defences are already in place, mostly chosen by the platform or vendor, and they act on how bots behave, whatever the use. The baseline for comparing scenarios is "open with ad-hoc defences".

## 6. Considerations for the vision and legal lines

These come out of the technical work. We don't decide them here; that is for the vision and legal lines.

- **Vision and legal: which uses do repository teams welcome?** Scenario A lists open academic language models as a benefit; its risks list commercial AI products. A shared answer, per kind of content, would tell the technical line which cell each bot belongs in, and so which defence costs are worth paying.
- **Vision and impact: a welcome use can lead to an unwelcome one.** The news outlets limiting the Internet Archive did so because of what others take from it. Harvesters and aggregators of research output raise the same question: blocking an AI crawler at the repository does not stop the content getting to it another way.
- **Legal: what counts as a valid reservation.** Courts have not settled what a machine-readable opt-out looks like ([case law](../research/context/case-law.md)). Which opt-out a repository team sends, and whether bots read it, depends on that answer.
- **Legal: logs are personal data.** Measuring bots means processing IP addresses, which can be personal data. A pilot would need a legal basis and data minimisation; Peil's report keeps network prefixes only. The research folder covers personal data in training sets ([personal data](../research/context/personal-data.md)), not in logs, so this point is our own judgement, without a source behind it.
- **Legal: obligations cover only some bots.** The AI Act's copyright duties fall on providers of general-purpose AI models ([AI Act](../research/context/ai-act.md)). Scrapers that sell data on, or hide who they are, fall outside these duties.
- **Vision and impact: "open for reading" versus "open for training".** One AI operator now says it recognises a "no AI training" signal; whether it follows it has not been tested ([claims](../research/claims.md), U13 and U62). Whether universities want to send such a signal is a question about how they publish.

## 7. A note on the proof of concept

A gateway was built as a design sketch, with bots written for the test. It shows nothing about how real bots behave. Its use here is that it made the assumptions explicit: that declared bots cause much of the load, that a bulk route moves them (P6), and that bots will request tokens (P7) ([gateway](../gateway/README.md)).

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
