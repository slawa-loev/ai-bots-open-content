# Docs

Date updated: 2026-12-02

This folder holds four parts, in the order the working group needs them.

| Folder | What it holds | State |
|--------|---------------|-------|
| [report/](report/report.md) | The report for the working group on the challenges bots pose to open content and open science practices, the [directions](report/directions.md) it compares, and the [scenarios](report/scenarios-from-research.md) drawn from the research | Live |
| [research/](research/README.md) | Problems bots cause for repositories, the solutions that exist and who uses them, the Dutch and EU context, and [claims not yet verified](research/claims.md) | Live |
| [peil/](peil/README.md) | Peil, a kit that repository teams run on their own access logs to see which bots visit and how they behave | Built in part |
| [gateway/](gateway/README.md) | The DAB gateway: design, proof of concept and what it showed | Built, on hold |

## Who this is for

The working group looks at the challenges bots pose to open content and open science practices in the Netherlands. A large part of the trouble reported is bots scraping the web pages people read rather than bulk downloads of files ([problems](research/problems.md)).

**Repositories.** In these docs, sites that serve open research output or open cultural content on the web:

- **Publication repositories**: university repositories and research portals (Pure). See [publications](research/landscape/netherlands.md#publications-cris-portals-and-repositories).
- **Data repositories**: DANS Data Stations and DataverseNL. See [research data](research/landscape/netherlands.md#research-data).
- **The national library (KB)**: Delpher and DBNL. See [heritage](research/landscape/netherlands.md#heritage).

What repositories do today, from open item pages and OAI-PMH to robots.txt and allow-lists, and what happens to each practice under the directions, is in [practices](report/practices.md).

**Repository teams** are the people who run them: repository managers, library IT and, where a vendor runs the site, the vendor. **Host** is the technical term in the gateway and Peil docs: whoever runs a repository's web server.

## Reading paths

**Working group member.** The [directions](report/directions.md), then the [gap analysis](research/gap-analysis.md) behind them. For one solution, start at the [research README](research/README.md).

**Repository team** that wants to know which bots visit. The [Peil README](peil/README.md), then the [guide for hosts](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/peil/README.md).

**Developer** on the gateway PoC. The [gateway README](gateway/README.md), then [doc 09](gateway/09-target-architecture.md) (design), [architecture](gateway/architecture.md) (as built) and [doc 10](gateway/10-poc-path.md) (scenarios and milestones).
