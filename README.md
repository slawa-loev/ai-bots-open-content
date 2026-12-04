# DAB gateway PoC

This repository started as a proof of concept for the DAB gateway. It now holds four parts for the working group on bot and AI access to Dutch academic output. The [docs map](docs/README.md) has reading paths per audience.

1. **Report.** The report for the working group and the [directions](docs/report/directions.md) it compares. In [docs/report/](docs/report/).
2. **Research.** The problems bots cause for repositories of open content, the solutions that exist and who uses them. In [docs/research/](docs/research/README.md).
3. **Peil.** A kit that repository teams run on their own access logs to see which bots visit and how they behave. Docs in [docs/peil/](docs/peil/README.md), the guide for repository teams in [edge/peil/](edge/peil/README.md).
4. **Gateway.** The design and proof of concept below. Built, on hold. Docs in [docs/gateway/](docs/gateway/README.md).

## The gateway

The **DAB gateway** is a lean service that lets AI bots and other crawlers use open research output well, while they carry their share of the load and give something back.

A bot is checked in or it is not. A bot that checks in:

1. finds the provider's terms (robots.txt `License:` line → RSL file);
2. checks in for free, with its own key;
3. gets a licence token (RSL Open License Protocol), bound to its key. It is one token for the whole network, valid for 4 hours, and it opens only its own provider's collections;
4. downloads in bulk from a bulk channel (a stand-in for SURF's) instead of crawling the repository;
5. leaves a usage record.

The repository's edge (nginx) checks tokens itself. For bots without a token it applies the repository's own rule: allow, throttle or block. A declared AI bot without a token that asks for a file the channel holds is redirected (302) to the channel's copy. The channel serves single files without a token, rate limited by its own nginx proxy. Give-back is recorded in the ledger; it earns nothing technical.

The design and the reasons behind it are in [docs/gateway/](docs/gateway/README.md). Start with [09 · Target architecture](docs/gateway/09-target-architecture.md) and [10 · PoC path](docs/gateway/10-poc-path.md).

What is built now: [docs/gateway/architecture.md](docs/gateway/architecture.md) (components, ports, edge rules, redirect, keys, code layout) and [docs/gateway/flows.md](docs/gateway/flows.md) (each step's inputs, outputs and failures).

What changed in the direction, and what is built, on hold or dropped, is in [docs/gateway/direction.md](docs/gateway/direction.md).

## Status

Milestones M0–M7 of [doc 10](docs/gateway/10-poc-path.md#milestones) are done, one branch per part, as are the network token and the redirect to the channel. What the PoC showed is in [doc 14](docs/gateway/14-poc-findings.md); the numbers are in [doc 10, "Measured"](docs/gateway/10-poc-path.md#measured).

This is a demo for a laptop. It is not production code: it uses HTTP inside a Docker network, in-memory stores and throwaway keys.

## How to run

You need Docker, [uv](https://docs.astral.sh/uv/) and [just](https://just.systems/).

```bash
just setup     # install Python dependencies
just test      # unit and contract tests
just keys      # write a throwaway issuer key pair to var/keys (`just up` does this too)
just up        # start the stack, run one harvest and reload the origin's nginx so it reads the redirect maps
just e2e       # end-to-end tests against the running stack
just demo      # the demo: scenarios (S1–S6), failure demos (F1–F5) and measurements in one run, numbers in var/demo/results.json
just demo --only S1,F1 --pause  # some scenes, waiting for Enter before each
just crawl 8082 open-data --limit 20   # run the S1 crawler bot against the block rule
just crawl 8082 open-data --origin-only # the same, without the bulk channel
just crawl 8082 open-data --giveback    # S2: commit to a give-back offer (recorded in the ledger) and read the change feed
just terms-change fixtures/terms-variants/toy-repo-s5.yaml  # S5: change the terms while running
just terms-change fixtures/terms/toy-repo.yaml              # and back
just statement   # a provider's statement, checked against the ledger
just ledger-check  # check the ledger's hash chain
just revoke CLIENT_ID  # F4: revoke a bot; edges and the channel refuse its tokens within 10 s, though a token lasts 4 hours
just takedown /files/open-data/open-data-0001.csv  # F5: take an item down
just takedowns   # the takedown feed, with the channels' confirmations
just harvest   # harvest mirrorable collections into the bulk channel again, write the redirect maps and reload the origin's nginx so it redirects declared bots to the copies
just crawl 8082 dvnl-cc-by  # the crawler on real DataverseNL data
just origin-log  # follow the origin's access log
just trace 8082 dvnl-cc0    # the crawler, with every step recorded in var/trace/steps.jsonl
just step token             # run one step again from the saved session (see `just step --help`)
just viewer    # both bots replayed side by side, provider view at http://localhost:8095
just down      # stop it
```

Local ports once the stack is up:

| Port | Service |
|------|---------|
| 8100 | Gateway: RSL terms, check-in, issuer JWKS, OLP licence server (`/olp/{provider}/`), directory (`/directory`), usage reports (`/reports`) |
| 8001 | Edge verifier (nginx calls it; open for debugging) |
| 8080, 8081, 8082 | Toy origin under the allow, throttle and block edge rules. Declared AI bots without a token get a 302 to the channel copy of files it holds |
| 8090 | Bulk channel (service `bulk` is an nginx proxy in front of `bulk-app`): manifests and single files open, requests without a token limited to 5 r/s per address, change feeds need a token |

Inside the Docker network, `crawler-site` serves the crawler bot's public keys as `http://crawler.example.org/jwks.json`. The `crawler` and `harvest` services run only through `just crawl` and `just harvest`. `just up` runs one harvest once the stack is ready. The harvest writes the redirect maps, and `just up` and `just harvest` reload the origin's nginx so it reads them.

The admin endpoints (`/admin/...`) take the token that `just keys` writes to `var/keys/admin.env`. `just terms-change` uses it.

## Real data

Besides the generated fixtures, the origin serves four real files from [DataverseNL](https://dataverse.nl): two under CC0 (`dvnl-cc0`) and two under CC BY 4.0 (`dvnl-cc-by`). They are committed in `fixtures/dataversenl/`, so the stack runs offline. [ATTRIBUTION.md](fixtures/dataversenl/ATTRIBUTION.md) credits the authors.

The files are a fixed snapshot taken from DataverseNL on 2026-10-02. Nothing fetches them again, and nobody edits them by hand. Each index item keeps the source checksum in its `upstream` block, and the end-to-end test checks the served files against it.

## Layout

| Path | What it holds |
|------|---------------|
| `src/dabgw/` | Python package: gateway, verifier, bulk channel, bot client, and Peil (`dabgw.peil`) |
| `edge/` | nginx config for the toy origin's edge and the channel's proxy ([edge kit readme](edge/README.md)) |
| `fixtures/` | Fixture collections and the DataverseNL snapshot that the origin serves |
| `tests/` | Unit, contract and end-to-end tests |
| `docs/report/` | The report and the directions it compares |
| `docs/research/` | Problems, solutions, landscape and legal context; claims not yet verified |
| `docs/peil/` | Peil: design and how the code works |
| `docs/gateway/` | Gateway design and PoC docs |

## Licence

Copyright 2026 SURF. The code is licensed under the Apache License 2.0 ([LICENSE](LICENSE)). The documentation in `docs/` and the fixtures are licensed under CC BY 4.0 ([LICENSE-docs](LICENSE-docs)). The DataverseNL files in `fixtures/dataversenl/` keep their own licences (CC0 1.0 or CC BY 4.0), listed in [ATTRIBUTION.md](fixtures/dataversenl/ATTRIBUTION.md).
