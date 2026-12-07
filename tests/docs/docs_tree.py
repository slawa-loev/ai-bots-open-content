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

- **Config.** Change a setting.
- **Service.** Run a service.

### Adoption

- **None.** No row reached.

### Side effects

- **Low.** Rarely noticed.

### Effect

- **Undocumented.** Nothing in writing.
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

### Scenarios

- **Shared defence.** The sector shares the defences that work anyway.
- **Absorb.** Repositories stay open and pay for the load.

## How to cite
"""

FRONT = "---\ncontrol: host\neffort: config\nstep: built\nside_effects: low\neffect: stated\nacts_on: [naive]\nopenness: [service]\nscenarios: [shared-defence]\n---\n"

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

SCENARIOS = """# Scenarios

### 1. Fortress by default {#fortress}

#### 2a. Vendor-run market {#vendor-market}

#### 2b. Law-driven {#law}

### 3. Sector front door {#front-door}

### 4. Shared defence {#shared-defence}

### 5. Selective supply {#selective-supply}

### 6. Absorb the cost and stay open {#absorb}

## What each scenario changes

| Scenario | Openness changed | Comment |
|---|---|---|
| [1. Fortress](#fortress) | Service, availability | |
| [2a. Vendor-run market](#vendor-market) | Service, rights | |
| [2b. Law-driven](#law) | Rights | |
| [3. Sector front door](#front-door) | Service, rights | |
| [4. Shared defence](#shared-defence) | Service | |
| [5. Selective supply](#selective-supply) | Availability | |
| [6. Absorb the cost](#absorb) | None | |

## Points that cut across the scenarios
"""


DIRECTIONS = """# Directions

### A. Measure first

### B. A way in for research crawlers
"""

PRACTICES = """# Practices

## Practices under each direction

| Practice | A |
|---|---|
| Rate limits | stays |
| Allow-lists | lost |

| Practice | B |
|---|---|
| Rate limits | needs work |
| Allow-lists | needs work |

Notes.

## What the table shows
"""

CLAIMS = """# Claims not yet verified

| # | Claim | Status | Used in | Finding, or how to check |
|---|-------|--------|---------|--------------------------|
| U1 | Cloudflare blocks `GPTBot`[^cf] | Partly checked | 04 | See [pay per crawl](x.md) |
| U2 | COUNTER names | Checked | 05 | Found |
| U16 | Content of the SOO note | Open | 01 | Not public |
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
    write(root, "report/scenarios-from-research.md", SCENARIOS)
    write(root, SOLUTION, front + body)
    write(root, "report/directions.md", DIRECTIONS)
    write(root, "report/practices.md", practices)
    write(root, "research/claims.md", CLAIMS)
    write(root, "gateway/direction.md", GATEWAY)
