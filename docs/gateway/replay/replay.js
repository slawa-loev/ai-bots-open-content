// Replay stub for the gateway viewer (src/dabgw/bots/viewer.html), loaded before the
// viewer's own script. It answers the viewer's /api calls from run.json, recorded by
// `just replay-record`, so the page needs no server. Every answer is one the viewer gave
// while recording: nothing is computed here.
(function () {
  "use strict";
  const realFetch = window.fetch.bind(window);
  const recording = realFetch("run.json").then((r) => r.json());
  const $ = (id) => document.getElementById(id);
  const json = (data, status) =>
    new Response(JSON.stringify(data), { status: status || 200, headers: { "Content-Type": "application/json" } });

  let shown = 0; // the provider snapshot shown while no run is starting
  let started = null; // the run the visitor just started: its recorded pair, its bots, runs served

  const sameConfig = (config, choice) =>
    config.origin === choice.origin && config.collection === choice.collection &&
    config.user_agent === choice.user_agent && config.giveback === choice.giveback;

  const choice = () => ({ origin: $("origin").value, collection: $("collection").value,
    user_agent: $("agent").value, giveback: $("giveback").checked });

  let loaded = null;
  recording.then((rec) => { loaded = rec; });

  // Note which run the visitor starts, before the viewer asks for the provider's view.
  // Synchronous on purpose: the viewer's own click handler asks right after this one.
  function onRun(bots) {
    return () => {
      const pair = loaded && loaded.pairs.find((p) => sameConfig(p.config, choice()));
      started = { pair, bots, served: 0 };
    };
  }

  async function answer(path, body) {
    const rec = await recording;
    if (path === "/api/options") return json(rec.options);
    if (path === "/api/run") {
      const pair = rec.pairs.find((p) => sameConfig(p.config, body));
      if (!pair) return json({ detail: "This combination was not recorded." }, 404);
      if (started) started.served += 1;
      shown = pair.provider[body.bot === "checked_in" ? 1 : 2];
      return json(pair.runs[body.bot]);
    }
    if (path.startsWith("/api/provider/")) {
      // Before the first run of a start: the provider's view just before that bot ran.
      if (started && started.pair && !started.served) {
        return json(rec.snapshots[started.pair.provider[started.bots[0] === "checked_in" ? 0 : 1]]);
      }
      return json(rec.snapshots[shown]);
    }
    return json({ detail: "Not part of the recording." }, 404);
  }

  window.fetch = (input, init) => {
    const url = new URL(typeof input === "string" ? input : input.url, location.href);
    if (!url.pathname.startsWith("/api/")) return realFetch(input, init);
    const body = init && init.body ? JSON.parse(init.body) : null;
    return answer(decodeURIComponent(url.pathname), body);
  };

  document.addEventListener("DOMContentLoaded", () => {
    $("run-both").addEventListener("click", onRun(["checked_in", "not_checked_in"]), true);
    $("run-checked_in").addEventListener("click", onRun(["checked_in"]), true);
    $("run-not_checked_in").addEventListener("click", onRun(["not_checked_in"]), true);
    recording.then((rec) => {
      $("limit").value = rec.limit;
      $("limit").disabled = true;
      const note = document.createElement("p");
      // Styled with the viewer's own colour tokens, so it follows light and dark mode.
      note.style.cssText = "margin: 10px 0; padding: 8px 12px; color: var(--text); background: var(--warn-soft);" +
        "border-left: 4px solid var(--warn); border-radius: 0 6px 6px 0; max-width: 900px;";
      note.append(`A recording, made ${rec.recorded} on the PoC stack with demo keys. Nothing here is live: ` +
        "when you run the bots, the page plays back what they sent and got during the recording. ");
      const back = document.createElement("a");
      back.href = "../replay.html";
      back.textContent = "Back to the docs";
      note.append(back);
      document.querySelector("header h1").after(note);
    });
  });
})();
