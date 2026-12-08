# Peil in the browser

Date updated: 2026-12-03

Drop an access log here and [Peil](README.md) reports on it in this tab. Nothing is uploaded: your browser reads the log and builds the report, and neither leaves your computer. The page loads Python (Pyodide, about 10 MB) from jsDelivr and the Peil code from this site. That is all it fetches.

It works on the standard nginx or Apache access log, with no setup. If you want the extra columns (signed requests, `From`, conditional requests), [set up the `peil` log format](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/peil/README.md) on your server first.

The report is the one `just peil` prints. It splits AI bots by the use their operator states: training, search, a fetch because a person asked, and use not stated. A User-Agent is a claim, so bots that do not name themselves fall under other bots or browsers. Here it also shows how many of the successful requests of each kind of visitor go to pages. A large part of the trouble is page scraping, and this is where it shows in your own log.

If the log covers two days or more, a small line per kind of visitor shows its requests per day, each on its own scale. Hover it, or read its label, for the lowest and highest day. A log of one day gets no lines.

<link rel="stylesheet" href="peil-web.css">
<div class="peil" id="peil-app">
  <label class="peil-drop" id="peil-drop">
    <input type="file" id="peil-logs" multiple>
    <strong>Drop access logs here</strong>
    <span>or click to choose files. Plain or .gz. Several files are added together.</span>
  </label>
  <ul class="peil-files" id="peil-files"></ul>
  <details class="peil-options">
    <summary>Options</summary>
    <label>robots.txt of the host, to count requests it denies
      <input type="file" id="peil-robots">
    </label>
    <label>Regular expression for download paths
      <input type="text" id="peil-regex" placeholder="Peil's default" spellcheck="false" autocomplete="off">
    </label>
  </details>
  <p class="peil-actions">
    <button class="md-button md-button--primary" id="peil-run" disabled>Analyse</button>
    <button class="md-button" id="peil-sample">Try a made-up sample</button>
    <button class="md-button" id="peil-clear" hidden>Clear</button>
  </p>
  <p class="peil-status" id="peil-status" role="status"></p>
  <progress id="peil-progress" max="1" hidden></progress>
  <div id="peil-result" hidden></div>
</div>
<script type="module" src="peil-web.js"></script>

## What it reads

Access logs of nginx or Apache in the combined format, or in the `peil` format, which adds the headers bots identify themselves with. The [edge/peil kit](https://github.com/slawa-loev/ai-bots-open-content/blob/main/edge/peil/README.md) has the log format for both servers. Lines that do not parse are counted and left out. The counts for signed requests, `From` and conditional requests mean something only for `peil` lines. In the bots table, a thin bar under the count of denied and conditional requests shows its share of that bot's requests. A dash means not measured, for example no robots.txt given or a combined log; it is not a zero.

### What the lines look like

A combined line has the address, time, request, status, size, referrer and user agent. These two are a visitor with a browser and a crawler that names itself (the addresses are from the ranges reserved for documentation):

```
198.51.100.23 - - [02/Oct/2026:10:00:07 +0000] "GET /dataset.xhtml?persistentId=doi:10.99999/DEMO/0042 HTTP/1.1" 200 18342 "-" "Mozilla/5.0 (Windows NT 10.0; rv:130.0) Gecko/20100101 Firefox/130.0"
192.0.2.11 - - [02/Oct/2026:10:00:09 +0000] "GET /dataverse/demo-3 HTTP/1.1" 200 21876 "-" "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; GPTBot/1.2; +https://openai.com/gptbot)"
```

A `peil` line is a combined line plus seven fields, in this order: `Signature-Agent`, `Signature-Input`, `From`, `Accept`, `If-None-Match`, `If-Modified-Since` and the request time. A `-` means the header was not sent. The first line below is the crawler from above, now with its `Accept` header and a request time of 0.213 seconds. The second is a bot that signs its requests and sends `If-None-Match`:

```
192.0.2.11 - - [02/Oct/2026:10:00:09 +0000] "GET /dataverse/demo-3 HTTP/1.1" 200 21876 "-" "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; GPTBot/1.2; +https://openai.com/gptbot)" "-" "-" "-" "text/html" "-" "-" 0.213
192.0.2.150 - - [02/Oct/2026:10:00:12 +0000] "GET /api/access/datafile/1042 HTTP/1.1" 200 2481920 "-" "ExampleAgentBot/1.0 (+https://agent.example)" "\x22https://agent.example\x22" "-" "-" "*/*" "\x22v3\x22" "-" 0.640
```

nginx writes a quote inside a field as `\x22` and the time in seconds with a decimal point, as above. Apache writes `\"` and the time in whole milliseconds. Peil reads both.

The report holds counts and network prefixes (IPv4 /24, IPv6 /48), never a full address or a `From` value. The IP range check (`--ranges`) needs downloads from the bot operators and is not offered here.

## How it works

The page loads Pyodide, unpacks `peil-kit.zip` (the modules of `dabgw.peil`, zipped when the site is built) and imports `dabgw.peil.report` unchanged. A small script, `peil-web.js`, reads each file in pieces, unzips `.gz` files with the browser's own `DecompressionStream`, and passes whole lines to `read_lines()`. Memory use stays small because Peil keeps only running totals.

A very large log takes longer than with `just peil`, because Python runs slower in the browser. The sample log is made up: a repository with invented visitors on documentation addresses. Its numbers say nothing about any real host.
