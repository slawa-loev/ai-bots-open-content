"""Build tiny docs trees for the solutions and site tests."""

from pathlib import Path

PROBLEMS = """# Problems

## Problems of hosts

## Load

The service slows down.[^a] It falls over, see [cost](#cost).

**Who has it.** Hosts.

## Shared problems

More than one party has them.

## Cost

What it costs.

## Further reading
"""

README = """# Research

## The adoption ladder

1. **Specified.** A written spec.
2. **Built.** Working code.
3. **Used by hosts.** Sites run it.
4. **Followed by bots.** Bots act on it.

## Fields the site reads

### Fields

- **Judgement.** Drafted by the author.
- **Control.** Who has to act.

### Control

- **Host.** The host alone.
- **Vendor.** A vendor.
- **Needs bots.** Bots too.

### Effort

- **Change config.** Change a setting.
- **Run service.** Run a service.

### Adoption

- **None.** No row reached.

### Side effects

- **Low.** Rarely noticed.

### Effect

- **Untested.** Nothing in writing.
- **Stated.** A written source says it helped.
- **Shown.** Before and after figures.
- **No effect.** A source found little or none.

### Acts on

- **Polite.** Bots that follow the rules.
- **Naive.** Bots that break the rules openly.
- **Disguised.** Bots that look like people.
- **People.** Humans in browsers.

### Openness

- **Rights.** What a reuser may do with the content.
- **Availability.** Whether the content can be had at all.
- **Service.** How the repository answers requests.

### Direction

- **Restricts.** Narrows it.
- **Adds.** Widens it.
- **Shifts.** Moves who pays.

### Outcomes

- **Shared Defence.** The sector shares the defences that work anyway.
- **Open at Own Cost.** Repositories stay open and pay for the load.

## How to cite
"""

FRONT = "---\ncontrol: host\neffort: change-config\nstep: built\nside_effects: low\neffect: stated\nacts_on: [naive]\nopenness: {service: restricts}\noutcomes: [shared-defence]\nsummary: Limits requests per client.\n---\n"

BODY = """# Rate limits

Family: [Blocking and throttling](README.md) · Last checked: 2026-10-22

## Problems it addresses

- [Load](../../../problems.md#load)

## Adoption

| Step | State | Evidence |
|------|-------|----------|
| Specified | No | |
| Built | Yes: nginx | |
| Used by hosts | Not found | |
| Followed by bots | Not applicable | |
"""

SOLUTION = "research/solutions/rate-limits.md"

OUTCOMES = """# Outcomes

### Fortress {#fortress}

#### Vendor Rules {#vendor-rules}

#### Legal Rules {#legal-rules}

### Sector Front Door {#sector-front-door}

### Shared Defence {#shared-defence}

### Selective Supply {#selective-supply}

### Open at Own Cost {#open-at-own-cost}

## What each outcome changes

| Outcome | Openness changed | Comment |
|---|---|---|
| [Fortress](#fortress) | Service, availability | |
| [Vendor Rules](#vendor-rules) | Service, rights | |
| [Legal Rules](#legal-rules) | Rights | |
| [Sector Front Door](#sector-front-door) | Service, rights | |
| [Shared Defence](#shared-defence) | Service | |
| [Selective Supply](#selective-supply) | Availability | |
| [Open at Own Cost](#open-at-own-cost) | None | |

## Points that cut across the outcomes
"""


DIRECTIONS = """# Directions

### A. Measure first

- **What.** Count the bots at a few repositories. Ask what it costs.

### B. A way in for research crawlers

## A possible order

1. **Direction A first.** It is cheap.
2. **Directions B and E in parallel.** Both are cheap.
3. **Direction D only if direction A shows small repositories cannot cope alone.**

This order is a proposal.

## What would change the ranking

| Condition | How to find out | Rises | Falls |
|---|---|---|---|
| Disguised traffic dominates | Measure: Peil on the logs (direction A) | Directions B, C and D | Direction G |
| The CJEU rules in C-250/25 | Watch: the judgment | Direction E's work, with one answer | The same work |
"""

REPORT = """# Report

### The scenarios

- **No Decision.** Repositories continue as now. Some run defences. A third sentence.
- **Stay Open.** The group's scenario A. Repositories stay open.

### Where each scenario leads

| Scenario | Polite, incentive | Polite, no incentive | Disguised, incentive | Disguised, no incentive |
|---|---|---|---|---|
| **No Decision** | **Vendor Rules**, or **Legal Rules** once enforced. | **Fortress.** Bots obey. | **Fortress.** | **Fortress.** On its own. |
| **Stay Open** | **Open at Own Cost.** No terms. | **Open at Own Cost.** | **Open at Own Cost.** | **Open at Own Cost**, changing to **Fortress**. |

Read across a row.

## 4. What the scenarios rely on

| Assumption | Question | Evidence | State |
|---|---|---|---|
| **P1** Disguised scrapers (group 3) cause the overload | Behaviour | No source gives a share ([gap 2](g.md)). | Plausible, not measured |
| **P10** An incentive makes bots follow terms | Use | Cloudflare writes signals.[^cf] | One works: a vendor's CDN default |
"""

PRACTICES = """# Practices

## Practices under each direction

| Practice | A Measure first |
|---|---|
| Rate limits | stays |
| Allow-lists | n/a |

| Practice | B A way in for research crawlers |
|---|---|
| Rate limits | team, sector |
| Allow-lists | team |

Notes.

## What the table shows
"""

CLAIMS = """# Claims not yet verified

| # | Claim | Status | Used in | Finding, or how to check |
|---|-------|--------|---------|--------------------------|
| U1 | Cloudflare blocks `GPTBot`[^cf] | Partly checked | 04 | See [pay per crawl](x.md) |
| U2 | COUNTER names | Checked | 05 | Found |
| U16 | Content of the SOO note | Open | 01 | Not public |
| U62 | Operators follow the signals they say they follow (robots.txt) | Open | not cited yet | Access logs can test it ([measuring](m.md)) |
"""

GATEWAY = """# Direction tracker

## Items

| # | Item | Status | Reason and commits |
|---|------|--------|--------------------|
| A1 | Scope | Built | Baseline |
| B2 | Signed requests | Built (tokens), Report (signatures) | Tokens are P6 |
| B3 | Snapshot | Dropped | Nothing left |
| B12 | Limits per network | Advice | See P3 |
| P10 | Item records | On hold | Wait for the measurement |
"""

GLOSSARY = """# Glossary

## Organisations, services and abbreviations

- **UKB.** The Dutch university libraries and the KB ([ukb.nl](https://ukb.nl/)).

## Terms

- **incentive.** A reason for bots to follow terms.
"""


def write(root: Path, name: str, text: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def tree(
    root: Path,
    front: str = FRONT,
    body: str = BODY,
    readme: str = README,
    practices: str = PRACTICES,
) -> None:
    write(root, "research/problems.md", PROBLEMS)
    write(root, "research/README.md", readme)
    write(root, "report/outcomes.md", OUTCOMES)
    write(root, SOLUTION, front + body)
    write(root, "report/directions.md", DIRECTIONS)
    write(root, "report/practices.md", practices)
    write(root, "research/claims.md", CLAIMS)
    write(root, "gateway/direction.md", GATEWAY)
    write(root, "report/report.md", REPORT)
    write(root, "glossary.md", GLOSSARY)
