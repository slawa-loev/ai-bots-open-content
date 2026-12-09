# Executive summary

Date written: 2026-12-09
Summarises [the report](report.md), [the directions](directions.md) and [the outcomes](outcomes.md)

The <a href="../overview.html">Problems and Solutions overview</a> lists the problems bots cause and the potential solutions, in tables that can be filtered.

## The situation

Bots make the servers of repositories answer far more requests. Reports from abroad describe sites that went down under bot traffic and sites that cut their bandwidth by blocking AI crawlers. No public load figures for Dutch repositories were found ([§1 of the report](report.md#1-what-is-known)). Several Dutch repositories already run defences, each on its own and mostly ones their platform or vendor chose. These defences also block welcome traffic, such as the requests of research harvesters.

## What a choice of scenario decides

The working group weighs five scenarios: No Decision, Stay Open, Access on Conditions, Machine Channel and Federation Login. Each scenario can end in more than one outcome, depending on the answers to the two questions under [What is not known](#what-is-not-known). A choice between the scenarios is also a choice of the gatekeeper: the party that decides which bots and which uses are admitted ([table 3.3](report.md#table-3-3)). Under the No Decision scenario the gatekeeper is outside the sector. In the Fortress outcome each repository adds defences on its own, and in practice the platform's defaults decide, together with Google, whose crawler the allow-lists admit. In the Vendor Rules outcome a vendor decides. Elsevier already does so for the Pure Portals, the research portals of eleven universities, because it runs the servers in front of them. Under the Machine Channel or Federation Login scenario, a sector organisation such as SURF would decide. Questions of mandate, accountability and neutrality would then apply to that organisation.

The scenarios also differ in what they change about open access. For open publications the Machine Channel scenario changes only how the site serves requests, because their licence stays open. For content whose rights the repository holds, its terms can also restrict use ([table 3.3](report.md#table-3-3)). The Federation Login scenario stops the load, but everyone outside the federation loses access to the content ([table 3.2](report.md#table-3-2)).

## What is not known

Which scenario succeeds depends on two questions that no source answers yet ([§2 of the report](report.md#what-is-not-known)). The first is which bots carry a large share of the load: polite bots that say who they are and follow the rules, or disguised scrapers that pose as people with a browser. Load from different bots adds up, so both can carry a large share at one repository. The second is whether an incentive makes bots follow the terms a repository sets. The research finds three incentives: a CDN default, a law with a penalty and a deal with money in it. Only the CDN default works today. It belongs to a vendor: Cloudflare, or Elsevier for the Pure Portals.

The Access on Conditions scenario therefore works as designed only where polite bots carry most of the load and an incentive exists. It relies on [terms per use](report.md#terms-per-use). For open publications these terms can control access only, because most are *CC BY* ([claims](../research/claims.md), U68) and an open licence already permits text and data mining.

## What the report proposes

The [directions document](directions.md#a-possible-order) proposes the order below. The working group decides.

1. **Measure Bots (direction A) first.** Run Peil, a tool that a repository team runs on its own access logs, at a few pilot repositories: DANS Data Stations, DataverseNL and 4TU.ResearchData. Collect their hosting bills as well. The figures answer the first question and can change the order of the steps that follow. This step is cheap.
2. **Register Research Crawlers and Shape the Rules (directions B and E) in parallel.** Direction B lets a researcher or institution register a crawler, so that repository teams can admit it without admitting all bots. It would build on SRAM, a service SURF already runs. Direction E takes part where the rules are set, such as the Commission's list of opt-out protocols, and costs mainly staff time.
3. **Strengthen Platforms (direction C).** Change the defaults of the platforms Dutch repositories run, with caching, limits on faceted search and bulk routes. This direction asks nothing of bots, so it does not depend on an incentive.
4. **Defend Together or Negotiate with AI Operators (directions D and F) only if the figures call for it.** Direction D follows if small repositories prove unable to cope alone. Direction F follows if the bots of AI operators prove to carry much of the load.
5. **Issue Licences (direction G) later.** Under direction G a repository publishes its terms in machine-readable form, and a bot that accepts them gets a licence token. The gateway built as a proof of concept of this direction stays a testbed until a bot is seen to request such a token.

## What is left to the working group

The report leaves these questions to the vision and legal work streams ([§7 of the report](report.md#7-considerations-for-the-vision-and-legal-work-streams)):

- Which uses do repository teams welcome, for each type of content? The answer would also show which defence costs are worth paying.
- Who has the rights to set conditions on use?
- Which party may act as gatekeeper for bots, and with what mandate?
- Where does a login fit with open access?
- What counts as a valid reservation of rights in machine-readable form?
- On what legal basis may repositories process the IP addresses in their logs to measure bots?

The working group decides whether the Peil pilot proposed in [§5 of the report](report.md#5-how-to-test-them) starts.
