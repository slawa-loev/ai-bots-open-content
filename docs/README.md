# Docs

Date updated: 2026-12-09

## Start here

For a working group member, in this order:

- [Executive summary](report/summary.md): the situation, the choice and what the report proposes, on one page.
- <a href="overview.html">Problems and Solutions overview</a>: the problems bots cause and the potential solutions, in tables to filter.
- [Peil in the browser](peil/browser.md): a report on an access log, run in the browser without installing anything.
- [Gateway replay demo](gateway/replay.md): a recorded run of the gateway that shows how a bot is checked in and served.

This folder has four parts, in the order the working group needs them.

| Folder | Contents | State |
|--------|---------------|-------|
| [report/](report/report.md) | The report for the working group on the challenges bots pose to open content and open science practices, the [directions](report/directions.md) it compares, [what repositories do today](report/practices.md) and the [outcomes](report/outcomes.md) drawn from the research | Live |
| [research/](research/README.md) | Problems bots cause for repositories, the solutions that exist and who uses them, the Dutch and EU context, and [claims not yet verified](research/claims.md) | Live |
| [peil/](peil/README.md) | Peil, a tool that repository teams run on their own access logs to see which bots visit and how they behave | Built in part |
| [gateway/](gateway/README.md) | The DAB gateway: design, proof of concept and what it showed | Built, on hold |

Terms show their definition as a tooltip. The [glossary](glossary.md) says where each group of terms is defined and defines the organisations, services and abbreviations the docs use.

## Who this is for

The working group examines the challenges bots pose to open content and open science practices in the Netherlands. A large part of the trouble reported is bots scraping the web pages people read rather than bulk downloads of files ([problems](research/problems.md)).

Repositories, in these docs, are sites that serve open research output or open cultural content on the web:

- **Publication repositories**: university repositories and research portals (Pure). See [publications](research/landscape/netherlands.md#publications-cris-portals-and-repositories).
- **Data repositories**: DANS Data Stations and DataverseNL. See [research data](research/landscape/netherlands.md#research-data).
- **The national library (KB)**: Delpher and DBNL. See [heritage](research/landscape/netherlands.md#heritage).

What repositories do today, from open item pages and OAI-PMH to robots.txt and allow-lists, and what happens to each practice under the directions, is in [practices](report/practices.md).

**Repository teams** are the people who run them: repository managers, library IT and, where a vendor runs the site, the vendor. **Host** is the technical term in the gateway and Peil docs: whoever runs a repository's web server.

## Reading paths

Working group member: the [executive summary](report/summary.md), the [report](report/report.md), then the [directions](report/directions.md) and the [gap analysis](research/gap-analysis.md) behind them. For one solution, start at the [research README](research/README.md).

Repository team that wants to know which bots visit: the [Peil README](peil/README.md), then the [guide for hosts](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/peil/README.md).

Developer on the gateway PoC: the [gateway README](gateway/README.md), then [doc 09](gateway/09-target-architecture.md) (design), [architecture](gateway/architecture.md) (as built) and [doc 10](gateway/10-poc-path.md) (scenarios and milestones).
