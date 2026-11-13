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
  sample: -1,        /* selected sample index within the run (-1 = none) */
  view: "runs",      /* main view: runs | playbooks */
  pb: null,          /* expanded playbook file in the playbooks view */
  form: { model: "", solver: "", limit: "", exec_node: "local", model_node: "local" },  /* launch form (display-only until Run) */
  server: null,      /* /api/inspect/status (null = unreachable / not fetched) */
  liveRuns: null,    /* /api/inspect/runs doc (null = use baked dataset) */
  jobId: null,       /* followed eval job */
  job: null          /* last polled job state */
};
let irJobTimer = 0;

function irPlaybooks() {
  try {
    const d = (typeof DATA !== "undefined" && DATA && DATA.inspectPlaybooks) || null;
    return (d && Array.isArray(d.playbooks)) ? d.playbooks : [];
  } catch (e) { return []; }
}

function irTotalTasks() {
  try {
    const d = (typeof DATA !== "undefined" && DATA && DATA.inspectPlaybooks) || null;
    if (d && typeof d.total_tasks === "number") return d.total_tasks;
  } catch (e) {}
  return irPlaybooks().reduce((n, p) => n + (p.tasks || []).length, 0);
}

function irNotify(msg, kind) {
  if (typeof showNotif === "function") { try { showNotif(msg, { kind: kind || "info" }); return; } catch (e) {} }
  console.warn("inspect: " + msg);
}

function irRuns() {
  try {
    if (irState.liveRuns && Array.isArray(irState.liveRuns.runs)) return irState.liveRuns.runs;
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
  irState.view = "runs";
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

/* ---------------- playbooks: list + trigger ---------------- */

async function irLoadServer() {
  /* Best-effort: the tab works fully offline from baked data; the server
     only adds live triggering and freshly imported runs. */
  try {
    const [st, rn] = await Promise.all([
      fetch("api/inspect/status").then(r => r.json()),
      fetch("api/inspect/runs").then(r => r.json()).catch(() => null)
    ]);
    irState.server = st;
    if (rn && Array.isArray(rn.runs)) irState.liveRuns = rn;
    if (!irState.form.model && st && st.default_model) irState.form.model = st.default_model;
  } catch (e) { irState.server = null; }
  if (el("inspectMain")) renderInspect();
}

function irView(v) {
  irState.view = (v === "playbooks") ? "playbooks" : "runs";
  renderInspect();
}

function irTogglePb(file) {
  irState.pb = (irState.pb === file) ? null : file;
  renderInspect();
}

function irFormModel(v) { irState.form.model = String(v || ""); }
function irFormSolver(v) { irState.form.solver = String(v || ""); }
function irFormLimit(v) { irState.form.limit = String(v || ""); }

function irNodes() {
  const st = irState.server;
  if (st && Array.isArray(st.nodes) && st.nodes.length) return st.nodes;
  return [{ id: "local", label: "Dashboard host (this server)",
            exec: "local", exec_configured: true, exec_reachable: true,
            model_ollama: "", model_openai: "" }];
}

function irNodeById(id) {
  return irNodes().filter(n => n.id === id)[0] || irNodes()[0];
}

function irNodeChip(n) {
  if (n.id === "local") return '<span class="chip ok">local</span>';
  if (!n.exec_configured) return '<span class="chip">' + escHtml(n.label) + " · not configured</span>";
  if (n.exec_reachable === true) return '<span class="chip ok">' + escHtml(n.label) + " · reachable</span>";
  if (n.exec_reachable === false) return '<span class="chip risk">' + escHtml(n.label) + " · unreachable</span>";
  return '<span class="chip">' + escHtml(n.label) + "</span>";
}

function irFormExecNode(v) { irState.form.exec_node = String(v || "local"); }
function irFormModelNode(v) { irState.form.model_node = String(v || "local"); }

async function irRunPb(file, task) {
  const st = irState.server;
  if (!st || !st.available) {
    irNotify("Eval backend unreachable — run the CLI command instead (see below).", "error");
    return;
  }
  const f = irState.form;
  const body = {
    playbook: file, task: task || "",
    model: (f.model || st.default_model || "mockllm/model").trim(),
    solver: f.solver || "", limit: parseInt(f.limit || "0", 10) || 0,
    exec_node: f.exec_node || "local", model_node: f.model_node || "local"
  };
  let res = null;
  try {
    res = await (await fetch("api/inspect/launch", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    })).json();
  } catch (e) { irNotify("Launch request failed: " + e, "error"); return; }
  if (!res || res.error || (!res.job && !res.busy)) {
    irNotify((res && res.error) || "launch failed", "error");
    return;
  }
  if (res.busy) irNotify("An eval is already running — following it instead.", "warn");
  irState.jobId = res.job;
  irState.job = null;
  irState.view = "playbooks";
  renderInspect();
  irPollJob();
}

async function irCancelJob() {
  if (!irState.jobId) return;
  try {
    await fetch("api/inspect/cancel", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ job: irState.jobId })
    });
  } catch (e) { /* poll will surface the state either way */ }
  irPollJob();
}

function irPollJob() {
  if (irJobTimer) { clearTimeout(irJobTimer); irJobTimer = 0; }
  const id = irState.jobId;
  if (!id) return;
  fetch("api/inspect/job?id=" + encodeURIComponent(id)).then(r => r.json()).then(job => {
    irState.job = (job && !job.error) ? job : { state: "unknown", log: [(job && job.error) || "job lost"] };
    const box = el("irJob");
    if (box) box.innerHTML = irJobHtml(irState.job);
    const s = irState.job.state;
    if (s === "running" || s === "queued" || s === "cancelling") {
      irJobTimer = setTimeout(irPollJob, 2000);
    } else if (s === "done" || s === "failed" || s === "cancelled") {
      irRefreshRuns(irState.job);
    }
  }).catch(() => { irJobTimer = setTimeout(irPollJob, 5000); });
}

async function irRefreshRuns(job) {
  try {
    const rn = await (await fetch("api/inspect/runs")).json();
    if (rn && Array.isArray(rn.runs)) irState.liveRuns = rn;
  } catch (e) { /* keep the last good dataset */ }
  if (job && job.run) irState.runId = job.run;
  irState.view = "runs";
  irState.sample = -1;
  renderInspect();
}

function irJobHtml(job) {
  if (!job) return '<p class="muted small">No eval launched yet in this session.</p>';
  const active = (job.state === "running" || job.state === "queued" || job.state === "cancelling");
  const p = job.params || {};
  return '<div class="dp-kvlist">' +
    '<div class="dp-kv"><dt>Job</dt><dd class="mono">' + escHtml(String(job.id || irState.jobId || "?")) + "</dd></div>" +
    (p.exec_node && p.exec_node !== "local" ? '<div class="dp-kv"><dt>Exec node</dt><dd class="mono">' + escHtml(String(p.exec_node)) + (p.remote_job ? " · remote job " + escHtml(String(p.remote_job)) : "") + "</dd></div>" : "") +
    (p.model_node && p.model_node !== "local" ? '<div class="dp-kv"><dt>Model node</dt><dd class="mono">' + escHtml(String(p.model_node)) + "</dd></div>" : "") +
    '<div class="dp-kv"><dt>State</dt><dd><span class="chip' + (job.state === "done" ? " ok" : active ? "" : " risk") + '">' + escHtml(String(job.state)) + "</span></dd></div>" +
    (p.cmd ? '<div class="dp-kv"><dt>Command</dt><dd class="mono">' + escHtml(p.cmd.join(" ")).slice(0, 220) + "</dd></div>" : "") +
    (job.run ? '<div class="dp-kv"><dt>Imported run</dt><dd class="mono">' + escHtml(String(job.run)) + "</dd></div>" : "") +
    "</div>" +
    (active ? '<button class="btn sm" data-act="irCancelJob">Cancel</button>' : "") +
    '<pre class="mono small" style="white-space:pre-wrap">' + escHtml((job.log || []).join("\n") || "—") + "</pre>";
}

function irPlaybooksView() {
  const pbs = irPlaybooks();
  const st = irState.server;
  const avail = !!(st && st.available);
  const f = irState.form;
  const statusLine = !st
    ? '<span class="chip">server unreachable — CLI only</span>'
    : (avail
      ? '<span class="chip ok">eval backend: ' + escHtml(String(st.inspect || "inspect")) + "</span> " +
        '<span class="chip">default model: ' + escHtml(String(st.default_model || "?")) + "</span> " +
        '<span class="chip">' + escHtml(String(st.imported_runs)) + " imported runs</span> " +
        '<span class="chip">' + escHtml(String((st.recent_logs || []).length)) + " logs on server</span>"
      : '<span class="chip risk">inspect CLI not on server PATH — CLI only</span>');

  const cards = pbs.map(pb => {
    const open = irState.pb === pb.file;
    const tasks = (pb.tasks || []).map(t =>
      '<div class="ir-task"><span class="mono small">' + escHtml(String(t.id)) + "</span> " +
      '<span class="muted small">' + escHtml(String(t.label || "")).slice(0, 90) + "</span> " +
      (avail ? '<button class="btn sm" data-act="irRunPb" data-args=\'' +
        "[" + irArgs(pb.file) + "," + irArgs(t.fn) + "]'" + ">Run</button>" : "") +
      "</div>").join("");
    return '<div class="panel"><h3><span class="mono">' + escHtml(pb.file) + "</span> " +
      '<span class="muted small">' + escHtml(String(pb.title || "")) + " · " + (pb.tasks || []).length + " tasks</span></h3>" +
      '<div><button class="btn sm" data-act="irTogglePb" data-args=\'' + "[" + irArgs(pb.file) + "]'" + ">" +
      (open ? "Collapse" : "Tasks") + "</button> " +
      (avail ? '<button class="btn sm primary" data-act="irRunPb" data-args=\'' +
        "[" + irArgs(pb.file) + "," + irArgs("") + "]'" + ">Run all</button>" : "") +
      "</div>" +
      (open ? '<div style="max-height:320px;overflow:auto;margin-top:8px">' + tasks + "</div>" : "") +
      "</div>";
  }).join("");

  return '<div class="panel"><h3>Eval backend</h3><div style="margin-bottom:8px">' + statusLine + " " +
    irNodes().map(irNodeChip).join(" ") + "</div>" +
    '<div class="ir-form">' +
    '<label>Model<br><input id="irModel" class="input sm" style="max-width:280px" value="' + escHtml(f.model || (st && st.default_model) || "mockllm/model") +
    '" data-input="irFormModel" data-first="value" placeholder="mockllm/model"></label> ' +
    '<label>Solver<br><select id="irSolver" class="input sm" data-change="irFormSolver" data-first="value">' +
    ["", "pattern_baseline", "pattern_react"].map(s =>
      '<option value="' + s + '"' + (f.solver === s ? " selected" : "") + ">" + (s || "playbook default") + "</option>").join("") +
    "</select></label> " +
    '<label>Samples<br><input id="irLimit" class="input sm" type="number" min="0" max="1000" style="max-width:90px" value="' + escHtml(f.limit) +
    '" data-input="irFormLimit" data-first="value" placeholder="all"></label><br>' +
    '<label>Execute on<br><select id="irExecNode" class="input sm" data-change="irFormExecNode" data-first="value">' +
    irNodes().filter(n => n.id === "local" || n.exec_configured).map(n =>
      '<option value="' + escHtml(n.id) + '"' + (f.exec_node === n.id ? " selected" : "") + ">" + escHtml(n.label) + "</option>").join("") +
    "</select></label> " +
    '<label>Model on<br><select id="irModelNode" class="input sm" data-change="irFormModelNode" data-first="value">' +
    irNodes().map(n =>
      '<option value="' + escHtml(n.id) + '"' + (f.model_node === n.id ? " selected" : "") + ">" + escHtml(n.label) + "</option>").join("") +
    "</select></label> " +
    '<span class="muted small">model routing applies to <span class="mono">ollama/…</span> ids (sets <span class="mono">OLLAMA_HOST</span>); other providers use their own env.</span>' +
    "</div>" +
    (avail ? "" : "<p class='muted small'>Triggering needs the server (serve.py) with the inspect CLI installed — otherwise run the playbooks locally and import the logs:</p><pre class='mono small'>inspect eval inspect_harness/playbooks/scenarios.py --model openai/gpt-5\npython3 tools/inspect_log_import.py logs/*.eval</pre>") +
    "</div>" +
    '<div class="panel"><h3>Eval job</h3><div id="irJob">' + irJobHtml(irState.job) + "</div></div>" +
    cards;
}

/* ---------------- render ---------------- */

function irHowTo() {
  return '<div class="panel"><h3>Import playbook logs</h3>' +
    '<p class="muted small">Run a playbook under the Inspect harness, then import its detailed log. ' +
    "Each sample keeps its full transcript, scores with explanations, token usage and event timeline.</p>" +
    '<pre class="mono small" style="white-space:pre-wrap">inspect eval inspect_harness/playbooks/scenarios.py --model openai/gpt-5\n' +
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
  const pbs = irPlaybooks();
  if (!runs.length && !pbs.length) {
    host.innerHTML = '<div class="empty-state"><div class="empty-ico">📥</div>' +
      '<div class="empty-t">No Inspect data yet</div>' +
      '<div class="empty-b">Generate the harness, run a playbook, and import its .eval log.</div></div>' +
      irHowTo();
    return;
  }
  if (!runs.length && irState.view !== "playbooks") irState.view = "playbooks";

  const totalSamples = runs.reduce((n, r) => n + (r.samples || []).length, 0);
  const accs = runs.map(irAccuracy).filter(v => typeof v === "number");
  const meanAcc = accs.length ? (accs.reduce((a, b) => a + b, 0) / accs.length) : null;
  const models = [...new Set(runs.map(r => r.model))];

  const runList = runs.slice().reverse().map(r => {
    const a = irAccuracy(r);
    const on = (irState.runId && r.id === irState.runId) ? ' style="background:var(--hover)"' : "";
    return '<div class="ir-run" role="listitem"' + on + '><a href="#" data-act="irSelectRun" data-args=\'' +
      "[" + irArgs(r.id) + "]'" + '><b>' + escHtml(String(r.task)) + "</b></a>" +
      '<div class="muted small mono">' + escHtml(String(r.model)) + "</div>" +
      '<div class="muted small">' + escHtml(String(r.created || "?")).slice(0, 19).replace("T", " ") +
      " · " + (r.samples || []).length + " samples · " +
      (a == null ? "no accuracy" : "acc " + (a * 100).toFixed(1) + "%") + "</div></div>";
  }).join("");

  const viewBtns = '<button class="btn sm' + (irState.view === "runs" ? " primary" : "") + '" data-act="irView" data-args=\'["runs"]\'>Runs (' + runs.length + ")</button> " +
    '<button class="btn sm' + (irState.view === "playbooks" ? " primary" : "") + '" data-act="irView" data-args=\'["playbooks"]\'>Playbooks (' + irTotalTasks() + " tasks)</button>";

  let main = "";
  if (irState.view === "playbooks" || !runs.length) {
    main = irPlaybooksView();
  } else {
    const run = irRun();
    if (run) irState.runId = run.id;
    main = irRunView(run);
  }

  host.innerHTML =
    '<div class="ov-cards">' +
    '<div class="stat-card"><div class="v">' + runs.length + '</div><div class="k">Imported runs</div></div>' +
    '<div class="stat-card"><div class="v">' + totalSamples + '</div><div class="k">Logged samples</div></div>' +
    '<div class="stat-card"><div class="v">' + (meanAcc == null ? "–" : (meanAcc * 100).toFixed(1) + "%") + '</div><div class="k">Mean accuracy</div></div>' +
    '<div class="stat-card"><div class="v">' + pbs.length + '</div><div class="k">Playbooks</div></div>' +
    "</div>" +
    '<div style="margin:0 0 10px">' + viewBtns + "</div>" +
    '<div class="split"><aside class="side"><h4>Imported runs</h4>' +
    (runList ? '<div role="list">' + runList + "</div>" : '<p class="muted small" style="padding:0 6px">None yet — run a playbook.</p>') +
    '<div style="padding:10px 6px">' + irHowTo() + "</div></aside>" +
    '<div class="main">' + main + "</div></div>";
}

function irRunView(run) {
  if (!run) return '<div class="panel"><p class="muted small">Select a run.</p></div>';
  const m = run.metrics || {};
  const metricChips = Object.keys(m).map(sc => {
    const inner = Object.keys(m[sc]).map(k => escHtml(k) + " " + escHtml(String(m[sc][k]))).join(" · ");
    return '<span class="chip">' + escHtml(sc) + " · " + inner + "</span>";
  }).join(" ") || '<span class="muted small">no scorer metrics</span>';
  return '<div class="panel"><h3><span class="mono">' + escHtml(run.task) + "</span> " +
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
    '<div id="irTranscript">' + irTranscript(run) + "</div>";
}

/* The pane's entry point, named for the tab registry in js/app.js. */
function initInspect() {
  if (!el("inspectMain")) return;
  try {
    renderInspect();
    irLoadServer();
  } catch (e) {
    console.warn("inspect init failed", e);
    el("inspectMain").innerHTML = '<div class="empty-state"><div class="empty-ico">📥</div>' +
      '<div class="empty-t">Inspect Runs could not start</div>' +
      '<div class="empty-b">Something went wrong while loading (' + escHtml(String(e && e.message || e)).slice(0, 140) + "). The catalog is unaffected.</div>";
  }
}

/* The tab loader: the pane is built when the tab is first visited. */
tabLoaders.inspect = function () { initInspect(); };
