# DAB gateway

Date updated: 2026-12-08

The design and proof of concept of the DAB gateway: terms in one file, a bulk channel with a redirect at the repository's edge, and check-in with a key, a local edge check and a ledger. It is built and on hold. It is one implementation of direction G, Issue Licences, one of the seven [directions](../report/directions.md#g-issue-licences) that the report compares. Other directions reuse several of its parts.

Running text calls these docs by number ("doc 10"), so the numbered files keep their numbers.

| Doc | Contents |
|-----|---------------|
| [09 · Target architecture](09-target-architecture.md) | The design: principles, the two states (checked in or not), edge rules, flows |
| [10 · PoC path](10-poc-path.md) | Scenarios, failure demos, milestones and measured numbers |
| [Replay](replay.md) | The gateway viewer without the stack, playing back a recorded run (docs site only) |
| [11 · Open questions, risks and decisions](11-open-questions-risks-and-decisions.md) | Decisions, risks and open questions |
| [12 · Content scope and the channel network](12-content-scope-and-channel-network.md) | Which content may go to the bulk channel, and who runs channels |
| [14 · What the PoC showed](14-poc-findings.md) | What the PoC showed |
| [15 · Four kinds of bots, and crawling at scale](15-bot-groups-and-crawl-scale.md) | Bot groups, how much they crawl, and what to measure in a pilot |
| [architecture.md](architecture.md) | The PoC as built: components, ports, edge rules, redirect, keys, code layout |
| [flows.md](flows.md) | Each flow step by step, with inputs, outputs and failures |
| [direction.md](direction.md) | What changed in the direction, and what is built, on hold or dropped |
