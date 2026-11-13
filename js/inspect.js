/* js/inspect.js — the Inspect Runs tab (playbook logs in the dashboards).
 *
 * The playbooks in inspect_harness/playbooks/ run under the UK AISI Inspect
 * harness; their detailed logging (.eval files: full transcripts, scores
 * with explanations, token usage, event timelines) is imported by
 * tools/inspect_log_import.py into data/inspect_runs.json, which this tab
 * renders: run history, per-scorer metrics, per-sample verdicts and the
 * full sample transcript, with links back into the catalog entries each
 * sample probes.
 *
 * The dataset is static and optional: with no imported runs the tab shows
 * the three import commands instead of failing.
 */
"use strict";

const irState = {
  runId: null,       /* selected run id (defaults to the latest import) */
  verdict: "all",    /* sample filter: all | C | I | E */
  q: "",             /* sample search text (display-only) */
  sample: -1         /* selected sample index within the run (-1 = none) */
};

function irRuns() {
  try {
    const d = (typeof DATA !== "undefined" && DATA && DATA.inspectRuns) || null;
    return (d && Array.isArray(d.runs)) ? d.runs : [];
  } catch (e) { return []; }
}

function irRun() {
  const runs = irRuns();
  if (!runs.length) return null;
  const hit = runs.filter(r => r.id === irState.runId)[0];
  return hit || runs[runs.length - 1];
}

function irAccuracy(run) {
  /* Mean of each scorer's accuracy metric; null when the log has none. */
  try {
    const ms = run.metrics || {};
    const accs = Object.keys(ms)
      .map(k => ms[k] && ms[k].accuracy)
      .filter(v => typeof v === "number");
    if (!accs.length) return null;
    return accs.reduce((a, b) => a + b, 0) / accs.length;
  } catch (e) { return null; }
}

function irVerdictChip(v) {
  if (v === "C") return '<span class="chip ok">C · correct</span>';
  if (v === "I") return '<span class="chip risk">I · incorrect</span>';
  if (v === "E") return '<span class="chip risk">E · error</span>';
  return '<span class="chip">' + escHtml(String(v == null ? "?" : v)) + "</span>";
}

function irKindOf(sample) {
  const m = sample.metadata || {};
  return m.kind || (m.pattern_id ? "pattern" : m.scenario_id ? "scenario"
    : m.cascade_id ? "cascade" : m.trace_id ? "trace" : "?");
}

function irCatalogLink(sample) {
  /* One hop from a log sample back to the catalog entry it probes. */
  const m = sample.metadata || {};
  const go = (tab, id) => '<button class="btn sm" data-act="irGo" data-args=\'' +
    "[" + irArgs(tab) + "," + irArgs(id) + "]'" + ">Open in catalog</button>";
  if (m.pattern_id && typeof goTo === "function") return go("patterns", m.pattern_id);
  if (m.scenario_id) return go("scenarios", m.scenario_id);
  if (m.cascade_id) return go("cascades", m.cascade_id);
  if (m.trace_id) return go("live", m.trace_id);
  return "";
}

function irArgs(x) {
  return escHtml(JSON.stringify(String(x == null ? "" : x)));
}

/* ---------------- actions (data-act dispatcher calls globals) ---------------- */

function irSelectRun(id) {
  irState.runId = String(id);
  irState.sample = -1;
  irState.q = "";
  renderInspect();
}

function irFilter(v) {
  irState.verdict = v;
  irState.sample = -1;
  renderInspect();
}

function irSearch(v) {
  irState.q = String(v || "");
  irState.sample = -1;
  renderInspectSamples();
}

function irSample(idx) {
  irState.sample = Number(idx);
  renderInspect();
}

function irGo(tab, id) {
  if (typeof goTo === "function") { try { goTo(tab, id); } catch (e) { console.warn("irGo failed", e); } }
}

/* ---------------- render ---------------- */

function irHowTo() {
  return '<div class="panel"><h3>Import playbook logs</h3>' +
    '<p class="muted small">Run a playbook under the Inspect harness, then import its detailed log. ' +
    "Each sample keeps its full transcript, scores with explanations, token usage and event timeline.</p>" +
    '<pre class="mono small">inspect eval inspect_harness/playbooks/scenarios.py --model openai/gpt-5\n' +
    "python3 tools/inspect_log_import.py logs/*.eval\n" +
    "npm run serve  # or: python3 serve.py — then open this tab</pre>" +
    '<p class="muted small">Importer: <span class="mono">tools/inspect_log_import.py</span> → ' +
    '<span class="mono">data/inspect_runs.json</span> (re-importing a log replaces its run).</p></div>';
}

function irSampleRows(run) {
  const q = irState.q.trim().toLowerCase();
  return run.samples.map((s, i) => ({ s: s, i: i })).filter(({ s }) => {
    if (irState.verdict !== "all") {
      const v = String(s.verdict || "?");
      const cls = (v === "C") ? "C" : (v === "E" || s.error) ? "E" : "I";
      const want = irState.verdict;
      if (!((want === "C" && cls === "C") || (want === "I" && cls === "I") || (want === "E" && cls === "E"))) return false;
    }
    if (q && (String(s.id) + " " + String(s.explanation || "") + " " + String(s.output || "")).toLowerCase().indexOf(q) < 0) return false;
    return true;
  });
}

function irSampleTable(run) {
  const rows = irSampleRows(run);
  if (!rows.length) return '<p class="muted small" style="padding:0 6px">No samples match this filter.</p>';
  return '<div class="tbl-wrap"><table class="tbl"><thead><tr><th>#</th><th>Sample</th>' +
    "<th>Kind</th><th>Verdict</th><th>Tokens</th><th>Time</th></tr></thead><tbody>" +
    rows.map(({ s, i }) => {
      const u = s.usage || {};
      const sel = (i === irState.sample) ? ' style="background:var(--hover)"' : "";
      return "<tr" + sel + '><td class="mono">' + (i + 1) + "</td>" +
        '<td><a href="#" data-act="irSample" data-args="[' + i + ']">' + escHtml(String(s.id)) + "</a>" +
        (s.error ? '<div class="muted small">' + escHtml(String(s.error).slice(0, 120)) + "</div>" : "") + "</td>" +
        "<td>" + escHtml(irKindOf(s)) + "</td>" +
        "<td>" + irVerdictChip(String(s.verdict)) + "</td>" +
        '<td class="mono">' + escHtml(String(u.total_tokens == null ? "–" : u.total_tokens)) + "</td>" +
        '<td class="mono">' + escHtml(s.total_time == null ? "–" : Number(s.total_time).toFixed(1) + "s") + "</td></tr>";
    }).join("") + "</tbody></table></div>";
}

function irTranscript(run) {
  const s = run.samples[irState.sample];
  if (!s) return "";
  const kv = (k, v) => '<div class="dp-kv"><dt>' + escHtml(k) + "</dt><dd>" + v + "</dd></div>";
  const block = (title, text, flag) => '<h4>' + escHtml(title) +
    (flag ? ' <span class="chip">truncated</span>' : "") + "</h4>" +
    '<pre class="mono small" style="white-space:pre-wrap">' + escHtml(String(text || "—")) + "</pre>";
  const scoreRows = Object.keys(s.scores || {}).map(n => {
    const sc = s.scores[n];
    return "<tr><td>" + escHtml(n) + "</td><td>" + irVerdictChip(String(sc.value)) + "</td>" +
      "<td>" + escHtml(String(sc.explanation || "—")).slice(0, 400) + "</td></tr>";
  }).join("");
  const msgs = (s.messages || []).map(m =>
    '<div class="ir-msg"><span class="chip">' + escHtml(m.role) + "</span>" +
    (m.truncated ? ' <span class="chip">truncated</span>' : "") +
    '<pre class="mono small" style="white-space:pre-wrap">' + escHtml(m.text) + "</pre></div>").join("") ||
    '<p class="muted small">No messages recorded.</p>';
  const evts = (s.events || []).map(e =>
    '<div class="ir-evt mono small"><span class="chip">' + escHtml(e.type) + "</span> " +
    escHtml(e.summary || "") + "</div>").join("") ||
    '<p class="muted small">No tool/model events recorded.</p>';
  const u = s.usage || {};
  return '<div class="panel"><h3>Sample transcript · <span class="mono">' + escHtml(String(s.id)) + "</span></h3>" +
    '<div class="dp-kvlist">' +
    kv("Verdict", irVerdictChip(String(s.verdict))) +
    kv("Epoch", escHtml(String(s.epoch == null ? 1 : s.epoch))) +
    kv("Tokens in / out / total", escHtml([u.input_tokens, u.output_tokens, u.total_tokens].map(v => v == null ? "–" : v).join(" / "))) +
    kv("Wall / working time", escHtml([s.total_time, s.working_time].map(v => v == null ? "–" : Number(v).toFixed(1) + "s").join(" / "))) +
    "</div>" +
    '<div style="margin:8px 0">' + irCatalogLink(s) + "</div>" +
    (s.error ? block("Error", s.error, false) : "") +
    (scoreRows ? '<h4>Scores</h4><div class="tbl-wrap"><table class="tbl"><thead><tr><th>Scorer</th><th>Value</th><th>Explanation</th></tr></thead><tbody>' + scoreRows + "</tbody></table></div>" : "") +
    block("Input (prompt sent to the solver)", s.input, s.input_truncated) +
    block("Target (expected)", s.target, s.target_truncated) +
    block("Output (model completion)", s.output, s.output_truncated) +
    "<h4>Messages (" + (s.messages || []).length + ")</h4>" + msgs +
    "<h4>Event timeline (" + (s.events || []).length + ")</h4>" + evts +
    "</div>";
}

function renderInspectSamples() {
  /* Light re-render for the search box: table only, keeps focus. */
  const run = irRun();
  const host = el("irSamples");
  if (run && host) host.innerHTML = irSampleTable(run);
  const t = el("irTranscript");
  if (t) t.innerHTML = "";
}

function renderInspect() {
  const host = el("inspectMain");
  if (!host) return;
  const runs = irRuns();
  if (!runs.length) {
    host.innerHTML = '<div class="empty-state"><div class="empty-ico">📥</div>' +
      '<div class="empty-t">No Inspect runs imported yet</div>' +
      '<div class="empty-b">Run a playbook with the Inspect harness, import its .eval log, and the full transcripts land here.</div></div>' +
      irHowTo();
    return;
  }
  const run = irRun();
  if (run && run.id !== irState.runId) irState.runId = run.id;
  const totalSamples = runs.reduce((n, r) => n + (r.samples || []).length, 0);
  const accs = runs.map(irAccuracy).filter(v => typeof v === "number");
  const meanAcc = accs.length ? (accs.reduce((a, b) => a + b, 0) / accs.length) : null;
  const models = [...new Set(runs.map(r => r.model))];

  const runList = runs.slice().reverse().map(r => {
    const a = irAccuracy(r);
    const on = (run && r.id === run.id) ? ' style="background:var(--hover)"' : "";
    return '<div class="ir-run" role="listitem"' + on + '><a href="#" data-act="irSelectRun" data-args=\'' +
      "[" + irArgs(r.id) + "]'" + '><b>' + escHtml(String(r.task)) + "</b></a>" +
      '<div class="muted small mono">' + escHtml(String(r.model)) + "</div>" +
      '<div class="muted small">' + escHtml(String(r.created || "?")).slice(0, 19).replace("T", " ") +
      " · " + (r.samples || []).length + " samples · " +
      (a == null ? "no accuracy" : "acc " + (a * 100).toFixed(1) + "%") + "</div></div>";
  }).join("");

  const m = run.metrics || {};
  const metricChips = Object.keys(m).map(sc => {
    const inner = Object.keys(m[sc]).map(k => escHtml(k) + " " + escHtml(String(m[sc][k]))).join(" · ");
    return '<span class="chip">' + escHtml(sc) + " · " + inner + "</span>";
  }).join(" ") || '<span class="muted small">no scorer metrics</span>';

  host.innerHTML =
    '<div class="ir-stats">' +
    '<div class="stat-card"><div class="v">' + runs.length + '</div><div class="k">Imported runs</div></div>' +
    '<div class="stat-card"><div class="v">' + totalSamples + '</div><div class="k">Logged samples</div></div>' +
    '<div class="stat-card"><div class="v">' + (meanAcc == null ? "–" : (meanAcc * 100).toFixed(1) + "%") + '</div><div class="k">Mean accuracy</div></div>' +
    '<div class="stat-card"><div class="v">' + models.length + '</div><div class="k">Models</div></div>' +
    "</div>" +
    '<div class="split"><aside class="side"><h4>Imported runs</h4><div role="list">' + runList + "</div>" +
    '<div style="padding:10px 6px">' + irHowTo() + "</div></aside>" +
    '<div class="main"><div class="panel"><h3><span class="mono">' + escHtml(run.task) + "</span> " +
    '<span class="muted small">' + escHtml(String(run.created || "")).slice(0, 19).replace("T", " ") + " · " +
    escHtml(String(run.model)) + " · " + escHtml(String(run.status)) + "</span></h3>" +
    '<div class="dp-kvlist">' +
    '<div class="dp-kv"><dt>Source log</dt><dd class="mono">' + escHtml(run.source_file || run.id) + "</dd></div>" +
    '<div class="dp-kv"><dt>Solver</dt><dd class="mono">' + escHtml(String(run.solver || "—")).slice(0, 80) + "</dd></div>" +
    '<div class="dp-kv"><dt>Samples</dt><dd>' + run.samples.length + (run.error_samples ? ' · <span class="chip risk">' + run.error_samples + " error</span>" : "") + "</dd></div>" +
    '<div class="dp-kv"><dt>Duration</dt><dd>' + escHtml(run.duration_s == null ? "—" : run.duration_s + "s") + "</dd></div>" +
    '<div class="dp-kv"><dt>Task args</dt><dd class="mono">' + escHtml(JSON.stringify(run.task_args || {})) + "</dd></div>" +
    "</div>" +
    '<div style="margin:8px 0">' + metricChips + "</div>" +
    '<div class="ir-filters">' +
    [["all", "All"], ["C", "Correct"], ["I", "Incorrect"], ["E", "Errors"]].map(([v, label]) =>
      '<button class="btn sm' + (irState.verdict === v ? " primary" : "") + '" data-act="irFilter" data-args=\'' +
      "[" + irArgs(v) + "]'" + ">" + label + "</button>").join(" ") +
    ' <input id="irQ" class="input sm" type="search" placeholder="filter samples…" value="' + escHtml(irState.q) +
    '" data-input="irSearch" data-first="value" style="max-width:220px">' +
    "</div>" +
    '<div id="irSamples">' + irSampleTable(run) + "</div>" +
    "</div>" +
    '<div id="irTranscript">' + irTranscript(run) + "</div>" +
    "</div></div>";
}

/* The pane's entry point, named for the tab registry in js/app.js. */
function initInspect() {
  if (!el("inspectMain")) return;
  try {
    renderInspect();
  } catch (e) {
    console.warn("inspect init failed", e);
    el("inspectMain").innerHTML = '<div class="empty-state"><div class="empty-ico">📥</div>' +
      '<div class="empty-t">Inspect Runs could not start</div>' +
      '<div class="empty-b">Something went wrong while loading (' + escHtml(String(e && e.message || e)).slice(0, 140) + "). The catalog is unaffected.</div>";
  }
}

/* The tab loader: the pane is built when the tab is first visited. */
tabLoaders.inspect = function () { initInspect(); };
