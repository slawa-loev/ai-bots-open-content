# Peil: how the code works

Status: built on `feat/recon-1-logs` (log report) and `feat/recon-2-identity` (IP range check), as `dabgw.recon`, since renamed. Probes and per-visitor tokens are planned, not built.

## Short version

`dabgw.peil` reads a host's access logs and prints one JSON report. The report covers which bots visit, how much they take, whether they sign requests or send `From`, whether they keep to robots.txt, and whether their claimed name matches the addresses their operator publishes. The design and the questions behind it are in [Peil design](design.md). The guide for hosts is [edge/peil/README.md](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/peil/README.md).

The kit is meant to be handed to hosts, so it stands alone:

- Python 3.12 standard library only;
- no imports from other `dabgw` packages, so it can be copied out as one folder;
- the report runs offline. Only `dabgw.peil.ranges` uses the network.

## Files

| File | What it does |
|---|---|
| [src/dabgw/peil/report.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/peil/report.py) | Parses log lines, classifies User-Agents, keeps running totals, prints the report |
| [src/dabgw/peil/ranges.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/src/dabgw/peil/ranges.py) | Downloads bots' published IP ranges; loads them and checks an address against them |
| [edge/peil/nginx-log.conf](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/peil/nginx-log.conf) | `log_format peil` for nginx |
| [edge/peil/apache-log.conf](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/peil/apache-log.conf) | `LogFormat ... peil` for Apache 2.4.13 or later |
| [edge/peil/README.md](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/peil/README.md) | Steps for hosts, what the report holds, limits |
| [tests/peil/](https://github.com/slawa-loev/ai-bots-open-content/tree/main/tests/peil) | Unit tests for both modules |

`just peil ...` runs the report and `just peil-ranges [DIR]` fetches the ranges (default `var/peil/ranges`, which git ignores).

## Flow

```text
access.log[.gz] ──► parse() ──► Request ──► Peil.add() ──► Peil.report() ──► JSON on stdout
                                              │   ▲
                                 classify() ──┘   ├── robots.txt   (--robots FILE)
                                                  └── Ranges       (--ranges DIR)

python -m dabgw.peil.ranges DIR ──► DIR/<bot>.json   (run once, separately)
```

`read()` opens each log (plain or `.gz`, decoding errors replaced), calls `parse()` per line and counts lines that do not parse as `unparsed_lines`. `main()` wires the command-line options to `Peil`.

## Log lines

`parse()` uses one regular expression (`_LINE`) for two formats:

- **combined**: the default of nginx and Apache. Gives address, time, method, path, status, size and User-Agent.
- **peil**: combined plus seven fields: `Signature-Agent`, `Signature-Input`, `From`, `Accept`, `If-None-Match`, `If-Modified-Since` and the request time. A line with these fields has `extended=True`.

The two servers write the peil fields differently, and the parser handles both:

| | nginx | Apache |
|---|---|---|
| `"` inside a header | `\x22` | `\"` |
| Request time | seconds with a decimal point (`0.250`) | whole milliseconds (`%{ms}T`, `42`) |

`_ms()` tells the time units apart by the decimal point. `_signature_agent()` turns both escapes back into `"` and strips the quotes, because `Signature-Agent` is a quoted string. A header that is missing is logged as `-`; `_present()` treats `-` and empty as absent. A size of `-` counts as 0.

`Request` keeps the full address only until `Peil` reduces it to a prefix. `From` is kept as a yes/no flag (`sender`), never as its value.

## Classification

`classify()` returns a class and a bot name. The first match wins, in this order:

1. a name from `AI_BOTS`, in one of four classes by use: `ai-training`, `ai-search`, `ai-user` (a fetch because a person asked) or `ai-unstated`;
2. `search`: a name from `SEARCH_BOTS`;
3. `other-bot`: an empty User-Agent (named `(empty)`) or a generic match (`*bot*`, `*crawler*`, `*spider*`, `curl`, `wget`, `python-requests`, `python-urllib`, `go-http-client`);
4. `browser`: everything else.

Matching ignores case, and the name in the report is the spelling from the list, so `gptbot` and `GPTBot` count together. `AI_BOTS` is based on `dabgw.spec.agents` plus OpenAI's search and user agents. It is copied rather than imported to keep the kit standalone. It leaves out `Google-Extended` and `Applebot-Extended`, because these are robots.txt tokens only: Google and Apple crawl with `Googlebot` and `Applebot`, so the tokens do not appear in access logs ([robots.txt](../research/solutions/technical/usage-signals/robots-txt.md)).

A User-Agent is a claim, so the use is only the use the operator states for that name. `AI_BOTS` maps a name to a class where the operator's own page states one use for it. One row is a judgement, and the table says so. The operator facts are recorded with their sources in [robots.txt](../research/solutions/technical/usage-signals/robots-txt.md) and [Crawler operator policies](../research/solutions/rules-and-norms/codes-of-conduct/crawler-operator-policies.md).

| Name | Class | Basis |
|---|---|---|
| `GPTBot` | `ai-training` | OpenAI's bots page lists it as the training crawler |
| `ClaudeBot` | `ai-training` | Anthropic's support page lists it as the training crawler |
| `meta-externalagent` | `ai-training` | Meta's page names two uses, to train models or index content. Counting it as training is the authors' judgement |
| `OAI-SearchBot` | `ai-search` | OpenAI's bots page lists it as the search crawler |
| `PerplexityBot` | `ai-search` | Perplexity's page: search, "not used to crawl content for AI foundation models" |
| `ChatGPT-User` | `ai-user` | OpenAI's bots page: actions "initiated by a user" |
| `Amazonbot` | `ai-unstated` | Amazon's page: content "may be used to train Amazon AI models", and no other single use |
| `CCBot` | `ai-unstated` | The research folder records no use that Common Crawl states for its own bot, only that its crawl feeds many third-party training sets |
| `Bytespider` | `ai-unstated` | No ByteDance page was found |

`ai-unstated` holds the bots that have no single stated use. It does not mean the use is unknown to the operator.

## What is counted

`Peil.add()` updates five groups of totals.

**`classes`**: only successful GETs (2xx), per class and per path kind. A request is `oai` if its query string names an OAI-PMH verb (`verb=ListRecords` and the other five), so metadata harvesting shows even though harvesters have no class of their own: their User-Agents are not published. Otherwise a path is a `file` if it matches `--files` (default: Dataverse, DSpace and generic `/download/` paths), else a `page`; the query string is ignored for this. Each cell holds requests, bytes and milliseconds; milliseconds stay 0 for combined lines. Everything else goes to `not_counted` as `"METHOD status"`.

**`days`**: the same successful GETs per UTC date and class, requests only, sorted by date. Only days with a counted request appear, each with all seven classes (0 where none), so a reader that draws a time line treats a missing day as 0. The date is that of the request in UTC, whatever offset the log line carries. It holds counts and no addresses.

**`bots`**: every request from a named bot (any class but `browser`), whatever its method or status, because a refused request still shows that the bot tried. Each bot entry is created once with all its keys:

| Key | Meaning | Null when |
|---|---|---|
| `requests` | All requests in this bot's name | never |
| `verified`, `unverified` | Requests from inside or outside the bot's published ranges | no `--ranges`, or no range file for this bot |
| `disallowed` | Requests to paths robots.txt denies this bot | no `--robots` |
| `fetched_robots` | The bot asked for `/robots.txt` at least once | never |
| `signed`, `sender`, `conditional` | Requests with `Signature-Agent`, `From`, or `If-None-Match`/`If-Modified-Since` | never (but always 0 on combined lines) |

Null means "not checked" and 0 means "checked, none found". Readers must be able to tell those apart, so the code never writes 0 for a check it did not run.

**`signature_agents`**: requests per `Signature-Agent` value. These name a bot operator, not a person.

**`networks`**: the ten busiest prefixes (IPv4 /24, IPv6 /48) per bot class. Browsers are left out.

The report also holds `format` (`dabgw-peil/2`), the first and last log time, line counts, `robots_checked` and `ranges` (the range files used and their `creationTime`). Bots are sorted by request count.

## robots.txt

`robots_from_text()` loads the file into `urllib.robotparser`. `can_fetch()` is called with the canonical bot name rather than the full User-Agent, so the version and extra text in the User-Agent do not matter. A request for `/robots.txt` itself sets `fetched_robots` and is not checked against the rules.

The standard-library parser takes the first matching rule in a group, while RFC 9309 takes the longest match. Files with overlapping `Allow` and `Disallow` lines may be judged differently. This is accepted to keep the kit dependency-free, and the README says so.

## IP ranges

`RANGE_URLS` lists nine operator files, all checked on 2026-11-04: Googlebot, bingbot, GPTBot, OAI-SearchBot, ChatGPT-User, PerplexityBot, Applebot, CCBot and DuckDuckBot. They share Google's format:

```json
{"creationTime": "...", "prefixes": [{"ipv4Prefix": "192.0.2.0/24"}, {"ipv6Prefix": "2001:db8::/32"}]}
```

`fetch()` writes each one to `DIR/<bot>.json`, so the file name is the key that `Ranges` matches against the bot name from `classify()`. Every URL in `RANGE_URLS` must therefore be a name in `AI_BOTS` or `SEARCH_BOTS`; a test checks this. `fetch()`:

- refuses anything but `https://`, because `urlopen` would also open `file:` URLs;
- keeps going when one download fails, writes nothing for it, and returns the failed names. The command then exits with 1;
- sends `User-Agent: dabgw-peil/1`.

`Ranges.load()` reads every `*.json` in the folder. `Ranges.verify(name, ip)` returns `True` or `False`, or `None` when there is no file for that name. An address that does not parse counts as `False`.

Bots without published ranges (ClaudeBot, Amazonbot, YandexBot, Baiduspider at the time of writing) stay null. Reverse DNS could cover some of them, but it would put network lookups into the report run, so it is left out until pilot data shows it is needed. Ranges change: an address that left a range before the download counts as unverified. That is why hosts should fetch near the end of the log period, and why the report records each file's `creationTime` (Bing's is 2024-01-03).

## Privacy

Access logs hold IP addresses, and `From` can hold an email address. Both can be personal data. The report holds only prefixes, counts, bot names and `Signature-Agent` URLs. A test checks that neither a full address nor a `From` value appears in the JSON. Any new field must keep to this.

## Tests

Tests follow Arrange–Act–Assert, names as subject_condition_outcome, mocks only at the network boundary.

- [test_report.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/tests/peil/test_report.py): parsing of combined, nginx and Apache lines; classification; each counter; nulls when a check is off; privacy; `main()` over plain and `.gz` logs.
- [test_ranges.py](https://github.com/slawa-loev/ai-bots-open-content/blob/main/tests/peil/test_ranges.py): range loading and checks for IPv4 and IPv6; download through an injected `opener`; partial failure; the https rule; `main()` exit code, with `urllib.request.urlopen` replaced.

The log formats were also checked by hand against real `nginx:alpine` and `httpd:2.4` containers, and the range check against the real downloaded files. This is not automated.

## Changing the code

- **New bot name**: add it to `AI_BOTS` or `SEARCH_BOTS`. A name that contains a shorter one is safe if the longer name is in `AI_BOTS`, because the AI list is checked first. Within one list, put the longer name first.
- **New range source**: add it to `RANGE_URLS` under the canonical bot name. It must use Google's format; another format needs its own loader.
- **New or changed report field**: change `FORMAT` if an existing field changes meaning, so reports from different versions are not compared by mistake.
- **New log field**: add it to both server snippets and `_LINE`, and test it with an nginx line and an Apache line.
