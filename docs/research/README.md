# Research: bots, open content and what can be done about them

Date updated: 2026-12-02

This folder surveys the problems AI bots cause for hosts of open content, the solutions that exist, and whether anyone uses them. It is background for the [gateway design](../gateway/README.md) and the [report](../report/report.md).

## How the folder is built

| Part | What it holds |
|------|---------------|
| [problems.md](problems.md) | The problems, who has them, and the evidence |
| [stakeholders.md](stakeholders.md) | Who wants what, and why: hosts, bot operators, go-betweens, regulators |
| [gap-analysis.md](gap-analysis.md) | Problems against solution families: what exists, what is used, by whom, and what is missing |
| [claims.md](claims.md) | Claims not yet verified (U1–U62), with a status per claim |
| [solutions/](solutions/) | One folder per category, one folder per family, one file per solution |
| [landscape/](landscape/) | Offerings that bundle several solutions, and regional surveys (the Netherlands) |
| [context/](context/) | Law that limits or shapes the solutions. Not legal advice. |

[Directions](../report/directions.md) compares directions that could act on the gaps, the current gateway among them.

### Solutions

| Category | Family | Main problems |
|----------|--------|---------------|
| [Technical](solutions/technical/) | [Usage signals](solutions/technical/usage-signals/) | Setting the rules |
| | [Licence information](solutions/technical/licence-information/) | Setting the rules, no clean route |
| | [Bot verification](solutions/technical/bot-verification/) | Knowing who is there |
| | [Access passes](solutions/technical/access-passes/) | Getting rules followed, knowing who is there |
| | [Blocking and throttling](solutions/technical/blocking-and-throttling/) | Load, cost |
| | [Bulk downloads](solutions/technical/bulk-downloads/) | Load, cost, no clean route |
| | [Measuring bot traffic](solutions/technical/measuring-bot-traffic/) | Losing sight |
| | [After the download](solutions/technical/after-the-download/) | Getting rules followed |
| [Agreements](solutions/agreements/) | [Paid access](solutions/agreements/paid-access/) | Cost, nothing comes back |
| | [Licensing deals](solutions/agreements/licensing-deals/) | Nothing comes back, no clean route |
| | [Give-back schemes](solutions/agreements/give-back-schemes/) | Nothing comes back |
| [Rules and norms](solutions/rules-and-norms/) | [Codes of conduct](solutions/rules-and-norms/codes-of-conduct/) | Getting rules followed |
| | [Sector positions](solutions/rules-and-norms/sector-positions/) | Setting the rules |

A solution that spans families has a file in each. Each file works out the aspect its family is about, and only names and links the other aspects. Example: RSL has a terms file in usage signals, a licence-server file in access passes, and a payment-terms file in paid access.

A file is for something a host or bot operator could adopt. Building blocks that nobody adopts on their own, such as ODRL, OAuth or HTTP Message Signatures, get a side note in the family README where they are used.

### A–Z

Every solution file, by name. Add a row when you add a file.

| Solution | Family |
|----------|--------|
| [Access records](solutions/technical/after-the-download/access-records.md) | [After the download](solutions/technical/after-the-download/) |
| [AI-specific licences](solutions/technical/licence-information/ai-specific-licences.md) | [Licence information](solutions/technical/licence-information/) |
| [Bot lists for statistics](solutions/technical/measuring-bot-traffic/bot-lists-for-statistics.md) | [Measuring bot traffic](solutions/technical/measuring-bot-traffic/) |
| [Bot registries](solutions/technical/bot-verification/bot-registries.md) | [Bot verification](solutions/technical/bot-verification/) |
| [CC Signals (the signal)](solutions/technical/usage-signals/cc-signals.md) | [Usage signals](solutions/technical/usage-signals/) |
| [CC Signals as a give-back scheme](solutions/agreements/give-back-schemes/cc-signals-reciprocity.md) | [Give-back schemes](solutions/agreements/give-back-schemes/) |
| [CDN bot management](solutions/technical/blocking-and-throttling/cdn-bot-management.md) | [Blocking and throttling](solutions/technical/blocking-and-throttling/) |
| [Cloudflare Content Signals](solutions/technical/usage-signals/content-signals.md) | [Usage signals](solutions/technical/usage-signals/) |
| [Cloudflare verified bots (BotBase)](solutions/technical/bot-verification/cloudflare-verified-bots.md) | [Bot verification](solutions/technical/bot-verification/) |
| [Collective licences](solutions/agreements/licensing-deals/collective-licences.md) | [Licensing deals](solutions/agreements/licensing-deals/) |
| [Compute to data](solutions/technical/after-the-download/compute-to-data.md) | [After the download](solutions/technical/after-the-download/) |
| [COUNTER agent metrics](solutions/technical/measuring-bot-traffic/counter-agent-metrics.md) | [Measuring bot traffic](solutions/technical/measuring-bot-traffic/) |
| [Crawl-to-refer ratios](solutions/technical/measuring-bot-traffic/crawl-to-refer-ratios.md) | [Measuring bot traffic](solutions/technical/measuring-bot-traffic/) |
| [Crawler operator policies](solutions/rules-and-norms/codes-of-conduct/crawler-operator-policies.md) | [Codes of conduct](solutions/rules-and-norms/codes-of-conduct/) |
| [Creative Commons position](solutions/rules-and-norms/sector-positions/creative-commons-position.md) | [Sector positions](solutions/rules-and-norms/sector-positions/) |
| [Croissant and responsible-AI metadata](solutions/technical/licence-information/croissant.md) | [Licence information](solutions/technical/licence-information/) |
| [Data dumps](solutions/technical/bulk-downloads/data-dumps.md) | [Bulk downloads](solutions/technical/bulk-downloads/) |
| [Dataspace connectors (Dataspace Protocol and EDC)](solutions/technical/access-passes/dataspace-connectors.md) | [Access passes](solutions/technical/access-passes/) |
| [FAIR Signposting](solutions/technical/licence-information/signposting.md) | [Licence information](solutions/technical/licence-information/) |
| [Gated requests (request, review, download)](solutions/technical/access-passes/gated-requests.md) | [Access passes](solutions/technical/access-passes/) |
| [GPAI Code of Practice, copyright chapter](solutions/rules-and-norms/codes-of-conduct/gpai-code-of-practice.md) | [Codes of conduct](solutions/rules-and-norms/codes-of-conduct/) |
| [GPT-NL compensation tracks](solutions/agreements/give-back-schemes/gpt-nl-compensation.md) | [Give-back schemes](solutions/agreements/give-back-schemes/) |
| [Harvesting protocols](solutions/technical/bulk-downloads/harvesting-protocols.md) | [Bulk downloads](solutions/technical/bulk-downloads/) |
| [Hosting a mirror as give-back](solutions/agreements/give-back-schemes/in-kind-mirrors.md) | [Give-back schemes](solutions/agreements/give-back-schemes/) |
| [IAB Tech Lab Content Monetization Protocols (CoMP)](solutions/agreements/paid-access/comp.md) | [Paid access](solutions/agreements/paid-access/) |
| [IETF aipref (Content-Usage)](solutions/technical/usage-signals/aipref.md) | [Usage signals](solutions/technical/usage-signals/) |
| [IP blocking](solutions/technical/blocking-and-throttling/ip-blocking.md) | [Blocking and throttling](solutions/technical/blocking-and-throttling/) |
| [Language resource licences](solutions/technical/licence-information/language-resource-licences.md) | [Licence information](solutions/technical/licence-information/) |
| [Library positions](solutions/rules-and-norms/sector-positions/library-positions.md) | [Sector positions](solutions/rules-and-norms/sector-positions/) |
| [Licence fields in scholarly infrastructure](solutions/technical/licence-information/licence-fields.md) | [Licence information](solutions/technical/licence-information/) |
| [Licensing marketplaces](solutions/agreements/paid-access/licensing-marketplaces.md) | [Paid access](solutions/agreements/paid-access/) |
| [Making the site cheaper to crawl](solutions/technical/blocking-and-throttling/site-design.md) | [Blocking and throttling](solutions/technical/blocking-and-throttling/) |
| [Minor conventions: ai.txt, llms.txt, noai tags and opt-out registries](solutions/technical/usage-signals/minor-conventions.md) | [Usage signals](solutions/technical/usage-signals/) |
| [Mirror networks](solutions/technical/bulk-downloads/mirror-networks.md) | [Bulk downloads](solutions/technical/bulk-downloads/) |
| ["No AI training" contract clauses](solutions/agreements/licensing-deals/contract-clauses.md) | [Licensing deals](solutions/agreements/licensing-deals/) |
| [Organisation credentials and research federation](solutions/technical/bot-verification/organisation-credentials.md) | [Bot verification](solutions/technical/bot-verification/) |
| [Personhood credentials](solutions/technical/bot-verification/personhood-credentials.md) | [Bot verification](solutions/technical/bot-verification/) |
| [Pay per crawl (Cloudflare)](solutions/agreements/paid-access/pay-per-crawl.md) | [Paid access](solutions/agreements/paid-access/) |
| [Proof-of-work challenges](solutions/technical/blocking-and-throttling/proof-of-work-challenges.md) | [Blocking and throttling](solutions/technical/blocking-and-throttling/) |
| [Published IP ranges and reverse DNS](solutions/technical/bot-verification/ip-ranges-and-reverse-dns.md) | [Bot verification](solutions/technical/bot-verification/) |
| [Publisher AI deals](solutions/agreements/licensing-deals/publisher-ai-deals.md) | [Licensing deals](solutions/agreements/licensing-deals/) |
| [Publisher positions](solutions/rules-and-norms/sector-positions/publisher-positions.md) | [Sector positions](solutions/rules-and-norms/sector-positions/) |
| [Rate limits](solutions/technical/blocking-and-throttling/rate-limits.md) | [Blocking and throttling](solutions/technical/blocking-and-throttling/) |
| [Ready-made corpora](solutions/technical/bulk-downloads/ready-made-corpora.md) | [Bulk downloads](solutions/technical/bulk-downloads/) |
| [Repository community: COAR](solutions/rules-and-norms/sector-positions/repository-community.md) | [Sector positions](solutions/rules-and-norms/sector-positions/) |
| [Requester pays and metered access](solutions/agreements/give-back-schemes/requester-pays-and-metered-api.md) | [Give-back schemes](solutions/agreements/give-back-schemes/) |
| [robots.txt and AI crawler names](solutions/technical/usage-signals/robots-txt.md) | [Usage signals](solutions/technical/usage-signals/) |
| [RSL as a terms vocabulary](solutions/technical/usage-signals/rsl-terms.md) | [Usage signals](solutions/technical/usage-signals/) |
| [RSL licence server (Open License Protocol)](solutions/technical/access-passes/rsl-licence-server.md) | [Access passes](solutions/technical/access-passes/) |
| [RSL payment terms](solutions/agreements/paid-access/rsl-payment-terms.md) | [Paid access](solutions/agreements/paid-access/) |
| [SCOSS and pooled funds](solutions/agreements/give-back-schemes/scoss-funds.md) | [Give-back schemes](solutions/agreements/give-back-schemes/) |
| [Signals embedded in the file (IPTC and C2PA/CAWG)](solutions/technical/usage-signals/embedded-signals.md) | [Usage signals](solutions/technical/usage-signals/) |
| [Tarpits](solutions/technical/blocking-and-throttling/tarpits.md) | [Blocking and throttling](solutions/technical/blocking-and-throttling/) |
| [TDMRep (W3C TDM Reservation Protocol)](solutions/technical/usage-signals/tdmrep.md) | [Usage signals](solutions/technical/usage-signals/) |
| [Telling user-driven agents from crawlers](solutions/technical/bot-verification/user-driven-agents.md) | [Bot verification](solutions/technical/bot-verification/) |
| [Training detection](solutions/technical/after-the-download/training-detection.md) | [After the download](solutions/technical/after-the-download/) |
| [Usage control](solutions/technical/after-the-download/usage-control.md) | [After the download](solutions/technical/after-the-download/) |
| [Use-condition matching (GA4GH DUO, Passports and DURI)](solutions/technical/access-passes/use-condition-matching.md) | [Access passes](solutions/technical/access-passes/) |
| [Web Bot Auth (signed requests)](solutions/technical/bot-verification/web-bot-auth.md) | [Bot verification](solutions/technical/bot-verification/) |
| [Wikimedia Enterprise](solutions/agreements/give-back-schemes/wikimedia-enterprise.md) | [Give-back schemes](solutions/agreements/give-back-schemes/) |
| [x402 (Coinbase)](solutions/agreements/paid-access/x402.md) | [Paid access](solutions/agreements/paid-access/) |

## The adoption ladder

Every solution file rates the solution on four steps. They are separate on purpose: much of what is called "adoption" is a vendor default that a host never chose, and many signals are published by hosts but read by no bot. Whether the solution reduces the problem is a separate question, answered by the Effect field below.

1. **Specified.** There is a written spec, rule or offer.
2. **Built.** Working code or a product exists.
3. **Used by hosts.** Sites, repositories or CDNs publish or run it.
4. **Followed by bots.** Bot operators act on it. The row says "Not applicable" for defences that the repository enforces itself, such as blocking, because no bot has to follow them. The ladder of such a solution is complete at step 3.

## Fields the site reads

The front matter of a solution file has eight fields that the generated site page shows. The terms below are what the page shows as tooltips and in its glossary. The documentation tags come from [problems.md](problems.md), not from front matter.

### Fields

- **Potential solution.** An existing measure that might help with one or more of the problems. Its Effect says whether there is evidence that it does.
- **Family.** A group of potential solutions that work in the same way. Each folder under [solutions/](solutions/README.md) is one family.
- **Problems.** The problems from [problems.md](problems.md) that the solution addresses. The first is the one it targets, and its Effect is judged against that one.
- **Last checked.** The date on which the file's sources were last checked. The page marks it stale when it is more than six months before the build date.
- **Judgement.** The author drafted this field from the file's text; the sources do not state it, and it is still to be reviewed.
- **Summary.** One sentence, written by hand, that says what the solution is.
- **Control.** Who has to act for the solution to work.
- **Effort.** The cheapest thing a host must do to use the solution.
- **Adoption.** The furthest row of the Adoption table that the solution reaches.
- **Side effects.** The harm the solution does to honest users, such as researchers' scripts.
- **Effect.** Whether there is evidence that the solution reduces the problem it targets.
- **Acts on.** Which visitors the solution stops or changes.
- **Modifies.** Which [kinds of openness](problems.md#kinds-of-openness-a-lens-not-a-problem) the solution changes, from the front matter field `openness`, each with its Direction for the bots the solution acts on. A bulk route adds availability. Empty when the solution only measures or describes.
- **Outcomes.** The outcomes in [outcomes inferred from the research](../report/outcomes.md) that need the solution. An outcome is where the repositories could end up, depending on the working group's decisions, which bots cause the load and whether an incentive makes bots follow a repository's terms. An outcome needs a solution when it cannot come about without it. A solution that could play a part in an outcome but is not needed there is left out. An outcome may only need solutions whose Openness it changes. A kind that a solution adds does not count here, because the outcomes doc lists only the kinds an outcome narrows or moves.

### Control

- **Host.** The host can do it alone.
- **Vendor.** A vendor, such as a CDN, has to provide it.
- **Needs bots.** Bot operators have to act as well.

### Effort

- **Add header.** Send an HTTP header or add a line to a file such as robots.txt.
- **Change config.** Change a setting in the platform or the web server.
- **Run service.** Run or buy a service or tool.
- **Sign contract.** Sign an agreement or join a network.

### Adoption

- **None.** No row of the Adoption table is reached yet.

### Side effects

- **Low.** Honest users rarely notice it.
- **Medium.** Some honest users are caught, and the host has to tune it.
- **High.** Many honest users are caught, or the harm is wide.

### Effect

The problem a solution targets is the first one listed under its "Problems it addresses". For a licensing deal that can be payment, not load.

Who says it does not matter; what the evidence shows does.

- **Untested.** No written source says whether it helps or not. Something said only in meetings or in conversation does not count, though the text may mention it.
- **Stated.** A written source says it helped, or counts what it blocked, but gives no figures for the problem itself. A count of blocked requests shows the solution is active, not how much load it took away. The working group's own document is a written source.
- **Shown.** There are figures for the problem itself, such as bandwidth, requests or server load, from before and after. Anyone may have taken them, the operator included, because nobody else sees a repository's traffic.
- **No effect.** A source looked and found little or no effect.

### Acts on

The groups are defined by behaviour. Whether a visitor is welcome is a judgement each repository makes, so it is not a value here. The field is a list, and it is empty when the solution acts on no visitor, as with a traffic measurement. A solution whose Control is needs bots lists Polite, because it acts only on bots whose operators choose to follow it. The check rejects such a solution when Polite is missing. Like Control and Effort, it is a judgement drafted from the file's text, so list a group only when the text supports it. The Side effects text says which of these groups a repository usually welcomes and what the solution does to them.

- **Polite.** Bots that say who they are and follow the rules.
- **Naive.** Bots that break the rules and do nothing to hide it. Researchers' own scripts are usually naive bots.
- **Disguised.** Bots that break the rules and hide what they are, posing as a person with a browser or as a polite bot (a fake Googlebot, say).
- **People.** Humans in browsers, including those with cookies off, assistive technology or old browsers.

### Openness

- **Rights.** What anyone may do with the content, as the licence or a reservation sets it.
- **Availability.** Whether the content can be had somewhere: the repository, a mirror or a bulk channel.
- **Service.** Whether the repository's server answers a given client, how fast, and who pays for it.

### Direction

Each kind of openness that a solution modifies has one direction. The direction is a judgement, like the kinds themselves.

- **Restricts.** Shown as ↓. The solution narrows that kind of openness, for example by refusing a use or a client.
- **Adds.** Shown as ↑. The solution widens that kind of openness, for example with a bulk route that makes the content available in a second place.
- **Shifts.** Shown as ⇄. The solution moves who pays for that kind of openness, for example from the repository to the bot operator.

### Outcomes

Each name links a solution to one outcome of [outcomes inferred from the research](../report/outcomes.md), where the outcome heading has the name, in lower case with hyphens, as its id. The field is a list, and it is empty when no outcome depends on the solution.

- **Fortress.** Each repository defends itself on its own, with proof of work, deny by default and allow-lists for search engines.
- **Vendor Rules.** A vendor such as Cloudflare or Elsevier sets the rules at the edge through its defaults, and bots follow the vendor's rules.
- **Legal Rules.** Each repository publishes an opt-out that the law recognises, and the law makes AI providers follow it.
- **Sector Front Door.** The sector runs one way in for bots: identity for research crawlers, terms that differ by use, bulk channels and measurement.
- **Shared Defence.** The sector shares the defences that work whether bots cooperate or not: bot lists, an edge tool, measurement and allow-listed research harvesters.
- **Selective Supply.** Content goes by agreement to chosen model builders, and the website closes to everyone else.
- **Open at Own Cost.** Repositories stay open to bots and pay for the load with caching, static pages and capacity.

### Documented
Each problem in [problems.md](problems.md) carries one of these tags in its line "Where it is documented", with a reason. The tag counts only what is written down: a publication, a ruling or a recorded measurement. A complaint from a repository team that nobody has written up doesn't count yet, and the tag says nothing about how common the problem is. The line ends with "Last checked" and a date: the most recent date on which a source behind the line was checked (the "Checked" date in the source's footnote, here or in the page the line links to). Other sources behind the line may have been checked earlier. The site marks the date as stale when it is more than six months old.
- **In the Netherlands.** At least one documented case or measurement is Dutch.
- **Outside the Netherlands only.** The documented cases come from other countries.
- **Not documented.** No instance of the problem is documented. It rests on what the law or the technology allows.

## How to cite

- **One home per fact.** Each fact is stated and sourced in one file, its home: the solution file for a fact about that solution, [netherlands.md](landscape/netherlands.md) for a fact about Dutch hosts and organisations, [context/](context/) for law, [problems.md](problems.md) for evidence of a problem. Other files make their point in a few words and link to the home. They do not repeat the figure or its footnote, so a changed figure is changed in one place.
- **Footnote at the claim.** Put a footnote marker after the words that make the claim, for example `Cloudflare reported[^cf-perplexity] that …`. Prefer the primary source: the spec, the judgment, the operator's own page, the study.
- **One definition per source**, at the end of the file, with its kind and the date it was last checked:
  `[^slug]: [Title (publisher, date)](url). Primary. Checked 2026-10-22.`
  Kinds: primary, secondary (news, blogs, law-firm notes), study, observation (probes for this research), vendor (a seller about its own product). If the date is unknown, write "Date checked not recorded."
- **Same source, same slug.** A slug names one URL in every file. Before adding a source, search `docs/` for its URL and reuse the slug and definition found there. Slugs are short, lowercase, with hyphens: `cf-radar`, `rfc9309`.
- **Observations** with no URL say what was checked and when, and link to where the results are recorded, for example `[^probes]: Robots.txt and response headers, a few requests per host, 2026-10-03. Observation. Recorded in [the Netherlands](…).`
- **Not found** goes in the sentence, with the search date: "No library using one was found (searched 2026-10-22)." or "not found by 2026-10-22". Link to the file that records the search. It is not a footnote kind. See [gap-analysis.md](gap-analysis.md).
- **Links between docs** stay inline links, not footnotes.
- **Sites that were tested** may be linked inline with their host as the link text, `[research.vu.nl](https://research.vu.nl/)`. Such a link identifies the site. It is not a source, so the footnote that records the test is still needed.
- **Further reading** lists sources that are relevant but not behind a specific claim, as a plain list with inline links.
- **Unverified claims** say so in the text ("unverified") and go on the list in [claims.md](claims.md).
- Numbers and dates carry the source's date. Say "as of" when a figure will change.

## Templates

### Solution file

```markdown
# <Plain name>

Family: [<family>](README.md) · Last checked: YYYY-MM-DD
Also in: [<other family file>](../<family>/<file>.md) (<aspect>)

## What it is
Two to five sentences. Plain words.

## Problems it addresses
Links to [problems.md](../../../problems.md#<anchor>).

## Adoption
| Step | State | Evidence |
|------|-------|----------|
| Specified | | |
| Built | | |
| Used by hosts | | |
| Followed by bots | | |

## Effect
**Untested.**, **Stated.**, **Shown.** or **No effect.**, then the evidence and its footnotes.

Acts on: the visitor groups it acts on, in words, with the reason.

## Incentives
- **Hosts:** why they would use it, or not.
- **Bot operators:** why they would follow it, or not.

## Limits and side effects

## Related
Other solutions in this and other families.

## Further reading

[^slug]: Footnote definitions, one per source.
```

### Filling in the Adoption table

Open the State cell with one of these phrases, then give the facts.

- Used by hosts: `Yes, by choice.`, `Yes, by vendor default.`, `Yes, by choice and by vendor default.`, `Not found.` or `Not applicable.`
- Followed by bots: `Yes, they say so.` (the operators' documentation), `Yes, measured.`, `Not applicable.` or `Not found.` Keep any longer explanation after the opening.

### Family README

```markdown
# <Family>

Category: [<category>](../README.md) · Last checked: YYYY-MM-DD

## What this family does
## Solutions
| Solution | Problems | Highest step reached | Where it is used |
## Analysis
Does the family reduce the problem? Who uses it, by choice or default? Do bots follow it? What are the incentives on each side? What is missing?
## For the gateway
What the family means for the gateway design in [doc 09](../../../../gateway/09-target-architecture.md). Short. Directions across families are compared in [directions](../../../../report/directions.md).
## Further reading

[^slug]: Footnote definitions, one per source.
```

## Problem anchors

Link to problems with these anchors in [problems.md](problems.md): `#load`, `#cost`, `#setting-the-rules`, `#getting-rules-followed`, `#knowing-who-is-there`, `#losing-sight`, `#nothing-comes-back`, `#no-clean-route`, `#caught-in-the-net`, `#gatekeeping`, `#personal-data`.

## History

Until 2026-10-22 this folder held survey docs 02–07 and 13, organised by research track, and one shared `sources.md`. Their content now lives in the files above.
