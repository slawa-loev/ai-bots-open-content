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
4. **Honoured by bots.** Bots act on it.
5. **Works.** Evidence it helps.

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

### Step

- **None.** No row reached.

### Side effects

- **Low.** Rarely noticed.

## How to cite
"""

FRONT = "---\ncontrol: host\neffort: config\nstep: built\nside_effects: low\n---\n"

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
| Honoured by bots | Not applicable | |
| Works | Not found | |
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
