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

## How to cite
"""

FRONT = "---\ncontrol: host\neffort: config\nstep: built\nside_effects: low\neffect: stated\nacts_on: [naive]\nopenness: [service]\n---\n"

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


def write(root: Path, name: str, text: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def tree(root: Path, front: str = FRONT, body: str = BODY, readme: str = README) -> None:
    write(root, "research/problems.md", PROBLEMS)
    write(root, "research/README.md", readme)
    write(root, SOLUTION, front + body)
