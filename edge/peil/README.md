# Peil

A small kit for repository and library operators who want to know which bots visit their site and how those bots behave. It reads your own access logs and prints an aggregated report. It changes nothing for visitors. The design and the questions behind it are in [Peil design](../../docs/peil/design.md).

This first part answers:

- what share of requests, bytes and time goes to AI bots, search engines, other bots and browsers. AI bots are split by the use their operator states: training, search, a fetch because a person asked, or use not stated;
- which bots send `Signature-Agent` (Web Bot Auth), `From` or conditional requests;
- which bots fetch robots.txt, and how often each asks for paths your robots.txt denies it;
- with the optional range check: how many requests in a bot's name came from the addresses its operator publishes, and how many did not.

## Steps

1. **Optional, but recommended: switch the log format.** Without it the report still works on standard "combined" logs, but it cannot see signatures, `From`, conditional requests or request time.
   - nginx: put [nginx-log.conf](nginx-log.conf) in the `http {}` context and set `access_log ... peil;`.
   - Apache 2.4.13 or later: include [apache-log.conf](apache-log.conf) and set `CustomLog ... peil`.

   Wait a few weeks.
2. **Run the report** on the logs and the robots.txt that applied in that period. It needs Python 3.12 and nothing else:

   ```bash
   python -m dabgw.peil.report /var/log/nginx/access.log* --robots robots.txt > report.json
   ```

   In this repository: `just peil /path/to/access.log* --robots robots.txt`.
   Set `--files` to a regular expression for your download paths if the default (Dataverse, DSpace and generic `/download/` paths) does not fit.

   **Optional: check bot claims.** Download the IP ranges that bot operators publish (Google, Bing, OpenAI, Perplexity, Apple, Common Crawl, DuckDuckGo), then add `--ranges`:

   ```bash
   python -m dabgw.peil.ranges ranges/
   python -m dabgw.peil.report /var/log/nginx/access.log* --robots robots.txt --ranges ranges/ > report.json
   ```

   Download the ranges near the end of the log period: operators change them. This is the only step that uses the network.
3. **Read or share `report.json`.**

## What the report holds, and what it does not

It holds counts, bot names, `Signature-Agent` URLs (these name a bot operator, not a person) and the ten busiest network prefixes per bot class (IPv4 /24, IPv6 /48). It never holds an IP address or a `From` value, both of which can be personal data. The analysis runs on your machine; nothing is sent anywhere.

Limits:

- A User-Agent is a claim. A bot that poses as a browser counts as a browser, and anyone can send a bot's name. `--ranges` checks the name only for operators that publish ranges; others (for example ClaudeBot, Amazonbot, YandexBot, Baiduspider) show `verified` and `unverified` as null. A request from an address that left a range before the download counts as unverified.
- One robots.txt is applied to the whole period. If it changed, run the report per period.
- Python's robots.txt parser takes the first matching rule where RFC 9309 takes the longest. Files with overlapping `Allow` and `Disallow` lines may be judged slightly differently.
- `disallowed` counts every request to a denied path, whatever the answer was: a refused request still shows that the bot tried.
