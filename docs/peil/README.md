---
kind: tool
control: host
effort: run-service
outcomes: [shared-defence]
---
# Peil

Date updated: 2026-12-03

Peil is a kit that a host runs on its own access logs. It prints an aggregated report: which bots visit, how much they take, whether they sign requests, whether they keep to robots.txt, and whether their claimed name matches the addresses their operator publishes. It reads logs offline and has no effect on visitors. The name comes from the Dutch *peilen*, to gauge, and from NAP, the shared reference level: reports from several hosts can be pooled against the same scale.

## Status

Built in part. The traffic split, signature and `From` counts, robots.txt compliance and the optional range check work. Behaviour probes are designed, not built.

The code is in `dabgw.peil` and the host guide in `edge/peil/`.

## How to run

To try it without installing anything, [drop an access log into your browser](browser.md). Nothing is uploaded. To run it on the server, follow the [guide for hosts](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/peil/README.md). In this repository:

```bash
just peil /path/to/access.log* --robots robots.txt
```

## Docs

- [design.md](design.md): what Peil should measure, why, and how to choose pilot hosts.
- [browser.md](browser.md): Peil in the browser, on a log you drop in.
- [code.md](code.md): how the code works.
