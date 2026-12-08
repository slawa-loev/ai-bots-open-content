// Peil in the browser (docs/peil/browser.md): an adapter around dabgw.peil.report.
// Peil itself stays free of browser code. This file reads the files, feeds whole lines to
// Python running in Pyodide, and draws the report. Nothing is sent anywhere.

const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.29.5/full/";
const PYODIDE_SRI = "sha384-VR47TfKeAmT7vMej7bwOVg0tHTQLLGMSIpsXtFMCZG5OpKZSIXoSLtGY//qHcxc6";
const CLASSES = {
  "ai-training": "AI, training",
  "ai-search": "AI, search",
  "ai-user": "AI, fetch for a user",
  "ai-unstated": "AI, use not stated",
  search: "Search engines",
  "other-bot": "Other bots",
  browser: "Browsers",
};
const KINDS = ["page", "file", "oai"];
const KIND_NAMES = { page: "Pages", file: "Files", oai: "OAI-PMH" };
const number = new Intl.NumberFormat("en");

const PY = `
import io, json, sys
sys.path.insert(0, "/peil-kit.zip")
from dabgw.peil.report import DEFAULT_FILES, Peil, read_lines, robots_from_text

peil = None

def start(files, robots):
    global peil
    peil = Peil(files or DEFAULT_FILES, robots_from_text(robots) if robots else None)

def feed(text):
    read_lines(peil, io.StringIO(text))

def report():
    return json.dumps(peil.report(), indent=2)
`;

const $ = (id) => document.getElementById(id);
const ui = {
  drop: $("peil-drop"), logs: $("peil-logs"), files: $("peil-files"), robots: $("peil-robots"),
  regex: $("peil-regex"), run: $("peil-run"), sample: $("peil-sample"), clear: $("peil-clear"),
  status: $("peil-status"), progress: $("peil-progress"), result: $("peil-result"),
};

let logs = [];
let python = null;
let running = false;

function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

function say(text, error = false) {
  ui.status.textContent = text;
  ui.status.classList.toggle("error", error);
}

function loadScript(src, integrity) {
  return new Promise((resolve, reject) => {
    const script = el("script", { src, integrity, crossOrigin: "anonymous" });
    script.onload = resolve;
    script.onerror = () => reject(new Error("Could not load Pyodide from jsDelivr."));
    document.head.append(script);
  });
}

// Loaded once, on first use, so the page costs nothing until someone brings a log.
async function loadPython() {
  if (python) return python;
  say("Loading Python (about 10 MB, once)…");
  await loadScript(PYODIDE + "pyodide.js", PYODIDE_SRI);
  const pyodide = await globalThis.loadPyodide({ indexURL: PYODIDE });
  const kit = await fetch("peil-kit.zip");
  if (!kit.ok) throw new Error("Could not load peil-kit.zip from this site.");
  pyodide.FS.writeFile("/peil-kit.zip", new Uint8Array(await kit.arrayBuffer()));
  pyodide.runPython(PY);
  ui.regex.placeholder = pyodide.globals.get("DEFAULT_FILES");
  python = {
    start: pyodide.globals.get("start"),
    feed: pyodide.globals.get("feed"),
    report: pyodide.globals.get("report"),
  };
  return python;
}

// Whole lines of a file, in pieces of about one read each; .gz is unzipped by the browser.
async function* chunks(file, onBytes) {
  const counter = new TransformStream({
    transform(piece, controller) {
      onBytes(piece.length);
      controller.enqueue(piece);
    },
  });
  let stream = file.stream().pipeThrough(counter);
  if (file.name.endsWith(".gz")) stream = stream.pipeThrough(new DecompressionStream("gzip"));
  const reader = stream.getReader();
  const decoder = new TextDecoder();
  let rest = "";
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    const text = rest + decoder.decode(value, { stream: true });
    const cut = text.lastIndexOf("\n") + 1;
    rest = text.slice(cut);
    if (cut) yield text.slice(0, cut);
  }
  rest += decoder.decode();
  if (rest) yield rest + "\n";
}

async function analyse() {
  if (running || !logs.length) return;
  running = true;
  setBusy(true);
  ui.result.hidden = true;
  try {
    const py = await loadPython();
    const robots = ui.robots.files[0] ? await ui.robots.files[0].text() : "";
    py.start(ui.regex.value.trim(), robots);
    const total = logs.reduce((sum, file) => sum + file.size, 0) || 1;
    let done = 0;
    let painted = performance.now();
    ui.progress.value = 0;
    ui.progress.hidden = false;
    for (const file of logs) {
      say(`Reading ${file.name}…`);
      for await (const text of chunks(file, (n) => (done += n))) {
        py.feed(text);
        if (performance.now() - painted > 50) {
          ui.progress.value = done / total;
          await new Promise((resolve) => setTimeout(resolve));
          painted = performance.now();
        }
      }
    }
    show(py.report());
    say("");
  } catch (error) {
    say(error.message || String(error), true);
  } finally {
    ui.progress.hidden = true;
    running = false;
    setBusy(false);
  }
}

function setBusy(busy) {
  ui.run.disabled = busy || !logs.length;
  ui.sample.disabled = busy;
}

function addLogs(files) {
  if (running) return;
  logs.push(...files);
  ui.files.replaceChildren(
    ...logs.map((file) => el("li", {}, `${file.name} (${number.format(Math.round(file.size / 1024))} kB)`)),
  );
  ui.clear.hidden = !logs.length;
  setBusy(running);
  return analyse();
}

// -- Drawing the report. Log text reaches the page only through textContent. --

const share = (part, whole) => (whole ? `${Math.round((100 * part) / whole)} %` : "–");

function table(head, rows, numericFrom = 1) {
  const cell = (tag, value, i) => el(tag, { className: i >= numericFrom ? "num" : "" }, value);
  return el(
    "div",
    { className: "peil-scroll" },
    el(
      "table",
      {},
      el("thead", {}, el("tr", {}, ...head.map((h, i) => cell("th", h, i)))),
      el("tbody", {}, ...rows.map((row) => el("tr", {}, ...row.map((v, i) => cell("td", v, i))))),
    ),
  );
}

// Requests per day of one class as a small line; a day missing from the report had none.
// Needs at least two days in the report; the caller checks.
function sparkline(days, group, name) {
  const dates = Object.keys(days);
  const first = Date.parse(dates[0] + "T00:00:00Z");
  const span = Math.round((Date.parse(dates[dates.length - 1] + "T00:00:00Z") - first) / 864e5) + 1;
  const counts = Array.from({ length: span }, (_, i) => {
    const day = new Date(first + i * 864e5).toISOString().slice(0, 10);
    return days[day]?.[group] ?? 0;
  });
  const [low, high] = [Math.min(...counts), Math.max(...counts)];
  const text = `${name}: ${number.format(low)} to ${number.format(high)} requests a day over ${span} days`;
  const [w, h] = [96, 24];
  const points = counts.map((n, i) => {
    const y = high ? h - 2 - ((h - 4) * n) / high : h - 2;
    return `${((w * i) / (span - 1)).toFixed(1)},${y.toFixed(1)}`;
  });
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("class", "peil-spark");
  svg.setAttribute("viewBox", `-2 0 ${w + 4} ${h}`);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", text);
  const title = document.createElementNS(svg.namespaceURI, "title");
  title.textContent = text;
  const line = document.createElementNS(svg.namespaceURI, "polyline");
  line.setAttribute("points", points.join(" "));
  svg.append(title, line);
  return svg;
}

function kindsTable(report) {
  const daily = Object.keys(report.days).length > 1; // with one day, a line means nothing
  const rows = Object.entries(CLASSES).map(([group, name]) => {
    const counts = Object.fromEntries(KINDS.map((k) => [k, report.classes[group][k].requests]));
    const total = KINDS.reduce((sum, k) => sum + counts[k], 0);
    const bar = el("div", { className: "peil-bar", title: `${name}: ${share(counts.page, total)} pages` });
    for (const kind of KINDS) {
      const segment = el("span", { title: `${KIND_NAMES[kind]}: ${number.format(counts[kind])}` });
      segment.style.width = total ? `${(100 * counts[kind]) / total}%` : "0";
      bar.append(segment);
    }
    return [
      name,
      el("div", { className: "peil-sharebar" }, el("span", { className: "peil-share" }, share(counts.page, total)), bar),
      ...(daily ? [sparkline(report.days, group, name)] : []),
      number.format(total),
      ...KINDS.map((k) => number.format(counts[k])),
    ];
  });
  const head = ["Visitors", "Share of pages", ...(daily ? ["Per day"] : []), "Requests", ...KINDS.map((k) => KIND_NAMES[k])];
  const wrap = table(head, rows, head.indexOf("Requests"));
  wrap.classList.toggle("peil-daily", daily);
  return wrap;
}

// A count with a thin bar of its share of the bot's requests. A null count was not measured:
// a dash, never an empty bar. `tone` picks the colour: "bad" (warn tokens) or "good" (accent).
function meter(count, requests, tone, what, unmeasured) {
  if (count === null) return el("span", { className: "peil-unmeasured", title: `Not measured: ${unmeasured}` }, "–");
  const text = `${number.format(count)} of ${number.format(requests)} requests ${what} (${share(count, requests)})`;
  const fill = el("span", { className: `peil-fill peil-${tone}` });
  fill.style.width = `${(100 * count) / requests}%`;
  fill.hidden = count === 0;
  return el(
    "div",
    { className: "peil-meter", title: text },
    number.format(count),
    el("span", { className: "peil-track", role: "img", ariaLabel: text }, fill),
  );
}

function botsTable(report) {
  const extended = report.extended_lines > 0;
  const rows = Object.entries(report.bots)
    .slice(0, 25)
    .map(([name, bot]) => [
      name,
      CLASSES[bot.class],
      number.format(bot.requests),
      meter(report.robots_checked ? bot.disallowed : null, bot.requests, "bad", "disallowed", "no robots.txt given"),
      bot.fetched_robots ? "yes" : "no",
      extended ? number.format(bot.signed) : "–",
      extended ? number.format(bot.sender) : "–",
      meter(extended ? bot.conditional : null, bot.requests, "good", "conditional", "combined logs carry no such headers"),
    ]);
  return table(
    ["Bot", "Class", "Requests", "Denied", "Got robots.txt", "Signed", "From", "Conditional"],
    rows,
    2,
  );
}

function show(json) {
  const report = JSON.parse(json);
  const result = ui.result;
  result.className = "peil-result";
  result.replaceChildren();
  if (!report.parsed_lines) {
    result.append(
      el("p", {}, `No line parsed (${number.format(report.unparsed_lines)} did not). Peil reads the combined and the peil log format.`),
    );
    result.hidden = false;
    return;
  }
  const period = `${report.first.slice(0, 10)} to ${report.last.slice(0, 10)}`;
  result.append(
    el("h3", {}, "Requests by visitor and kind"),
    el(
      "p",
      {},
      `${number.format(report.parsed_lines)} lines parsed, ${number.format(report.unparsed_lines)} not, ${period}. ` +
        "Successful GET requests only; the rest are listed below.",
    ),
    kindsTable(report),
    el(
      "div",
      { className: "peil-legend" },
      ...KINDS.map((kind, i) => {
        const swatch = el("i");
        swatch.style.background = `var(--peil-${kind})`;
        return el("span", {}, swatch, KIND_NAMES[kind]);
      }),
    ),
    el("h3", {}, "Bots"),
    botsTable(report),
    el("p", {}, "Denied: requests to paths that robots.txt forbids that bot. From: requests that sent a From header."),
  );
  if (!report.robots_checked) result.append(el("p", {}, "No robots.txt given, so denied requests are not counted."));
  if (!report.extended_lines) {
    result.append(el("p", {}, "No line carries the peil headers, so signed, From and conditional requests are not counted."));
  }
  const notCounted = Object.entries(report.not_counted);
  if (notCounted.length) {
    result.append(
      el("h3", {}, "Not counted above"),
      el("p", {}, notCounted.map(([key, n]) => `${key}: ${number.format(n)}`).join(", ")),
    );
  }
  const link = el("a", { className: "md-button", textContent: "Download report.json" });
  link.href = URL.createObjectURL(new Blob([json], { type: "application/json" }));
  link.download = "peil-report.json";
  result.append(
    el("p", {}, link),
    el("details", {}, el("summary", {}, "The full report (JSON, as just peil prints it)"), el("pre", {}, el("code", {}, json))),
  );
  result.hidden = false;
}

// -- Wiring --

ui.logs.addEventListener("change", () => {
  addLogs([...ui.logs.files]);
  ui.logs.value = "";
});
ui.drop.addEventListener("dragover", (event) => {
  event.preventDefault();
  ui.drop.classList.add("over");
});
ui.drop.addEventListener("dragleave", () => ui.drop.classList.remove("over"));
ui.drop.addEventListener("drop", (event) => {
  event.preventDefault();
  ui.drop.classList.remove("over");
  addLogs([...event.dataTransfer.files]);
});
ui.run.addEventListener("click", analyse);
ui.clear.addEventListener("click", () => {
  logs = [];
  ui.files.replaceChildren();
  ui.clear.hidden = true;
  ui.result.hidden = true;
  say("");
  setBusy(false);
});
ui.sample.addEventListener("click", async () => {
  try {
    const [log, robots] = await Promise.all(
      ["sample-access.log", "sample-robots.txt"].map(async (name) => {
        const response = await fetch(name);
        if (!response.ok) throw new Error(`Could not load ${name}.`);
        return new File([await response.blob()], name);
      }),
    );
    const transfer = new DataTransfer();
    transfer.items.add(robots);
    ui.robots.files = transfer.files;
    logs = [];
    await addLogs([log]);
  } catch (error) {
    say(error.message, true);
  }
});
