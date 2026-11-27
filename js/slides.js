/* js/slides.js — the Slide Decks panel (Overview tab, below the Expander):
 * build widescreen academic slide decks from the books through the
 * server-side /api/slides/* endpoints (serve.py runs tools/build_slides.py,
 * tools/gen_slide_notes.py and tools/build_pptx.py, so the browser never
 * shells out). Axiom-first notes with local fallback, dated outputs.
 * Everything degrades to status text on a static host.
 */
"use strict";

const slidesState = {
  status: null,      /* GET /api/slides/status */
  models: [],        /* GET /api/slides/models?backend= */
  modelsOnline: false,
  backend: "axiom",
  source: "openclaw",
  model: "",
  pdf: true,
  pptx: true,
  job: null,         /* polled /api/slides/job */
  timer: null,
  booted: false
};

function slidesOutCell(o, href) {
  if (!o || !o.exists) return '<span class="muted">missing</span>';
  const label = escHtml(booksFmtSize(o.size)) + ' <span class="muted small">' + escHtml(booksFmtTime(o.mtime)) + "</span>";
  if (href) return '<a href="' + escHtml(href) + '" target="_blank" rel="noopener">' + label + "</a>";
  return label;
}

function slidesJobHtml() {
  const j = slidesState.job;
  if (!j) return "";
  const busy = j.state === "queued" || j.state === "running";
  const chip = busy ? '<span class="chip">● building deck…</span>'
    : j.state === "done" ? '<span class="chip ok">● done</span>'
    : '<span class="chip bad">● ' + escHtml(j.state) + "</span>";
  const total = Number(j.total) || 0, done = Number(j.done) || 0;
  const bar = total > 0
    ? '<div class="meter" style="margin:6px 0"><div class="meter-fill" style="width:' +
      Math.min(100, Math.round(100 * done / total)) + '%"></div></div>' +
      '<div class="muted small">' + escHtml(done) + " / " + escHtml(total) + " notes · " +
      escHtml((j.params && j.params.model) || "") + " on " + escHtml((j.params && j.params.backend) || "") + "</div>"
    : "";
  const steps = (j.steps || []).map(function (s) {
    return "<li>" + escHtml([s.step].filter(Boolean).join(" · ")) +
      " — " + (s.ok ? "ok" : "FAILED") + " (" + escHtml(s.secs) + "s)</li>";
  }).join("");
  const log = (j.log || []).slice(-14).map(escHtml).join("\n");
  const outs = j.outputs || {};
  const outLinks = Object.keys(outs).length ? '<div class="muted small">This run (dated): ' +
    Object.keys(outs).filter(function (k) { return outs[k] && outs[k].exists; }).map(function (k) {
      return '<a class="mono" href="' + escHtml(outs[k].path) + '" target="_blank" rel="noopener">' + escHtml(k) + "</a>";
    }).join(" · ") + "</div>" : "";
  return '<div class="panel" style="margin-top:10px"><h3>Slide job <span class="muted small mono">' +
    escHtml(j.id) + "</span> " + chip + "</h3>" + bar + outLinks +
    (busy ? '<div style="margin:6px 0"><button class="btn sm" data-act="slidesCancel" data-args="' +
      dataArgs(j.id) + '">■ Cancel job</button></div>' : "") +
    (steps ? '<ul class="muted small">' + steps + "</ul>" : "") +
    (log ? '<pre class="mono small" style="max-height:220px;overflow:auto;white-space:pre-wrap">' + log + "</pre>" : "") +
    "</div>";
}

function slidesRunsHtml(d) {
  const runs = (d && d.runs) || [];
  if (!runs.length) return '<span class="muted small">no dated decks yet</span>';
  return runs.slice(0, 3).map(function (r) {
    const f = r.files || {};
    const links = Object.keys(f).filter(function (k) { return f[k] && f[k].exists; }).map(function (k) {
      return '<a class="mono" href="' + escHtml(f[k].path) + '" target="_blank" rel="noopener">' + escHtml(k) + "</a>";
    }).join(" · ");
    return '<div class="muted small"><span class="mono">' + escHtml(r.id) + "</span><br>" + links + "</div>";
  }).join("");
}

function renderSlides() {
  const root = el("slides");
  if (!root) return;
  const st = slidesState.status;
  if (!st) {
    root.innerHTML = '<p class="muted small">Slide-deck status unavailable (this host serves static files only — run <span class="mono">python3 serve.py</span> to build decks).</p>';
    return;
  }
  const busy = slidesState.job && (slidesState.job.state === "queued" || slidesState.job.state === "running");
  const order = ["openclaw", "nemoclaw", "bigbook"];
  const srcOpts = order.filter(function (sid) { return st.decks && st.decks[sid]; }).map(function (sid) {
    const d = st.decks[sid];
    const n = d.notes || {};
    const prog = n.exists ? " (" + escHtml(n.done) + "/" + escHtml(n.total) + " notes)" : "";
    return '<option value="' + escHtml(sid) + '"' + (slidesState.source === sid ? " selected" : "") + ">" +
      escHtml(d.label) + prog + "</option>";
  }).join("");
  const modelOpts = slidesState.models.map(function (m) {
    return '<option value="' + escHtml(m) + '"' + (slidesState.model === m ? " selected" : "") + ">" + escHtml(m) + "</option>";
  }).join("");
  const modelNote = slidesState.modelsOnline
    ? ""
    : '<span class="chip bad">● backend offline</span> <span class="muted small">model list unavailable — check Tailscale / Ollama</span>';
  const rows = order.filter(function (sid) { return st.decks && st.decks[sid]; }).map(function (sid) {
    const d = st.decks[sid];
    const n = d.notes || {};
    const stale = d.stale ? '<span class="chip bad">● stale</span>' : '<span class="chip ok">● fresh</span>';
    const notesCell = n.exists
      ? '<span class="mono small">' + escHtml(n.done) + "/" + escHtml(n.total) + " notes · " +
        escHtml(n.llm) + " llm</span><br><span class=\"muted small\">" + escHtml(n.backend || "?") + "</span>"
      : '<span class="muted">no notes yet</span>';
    const o = d.outputs || {};
    return "<tr><td><b>" + escHtml(d.label) + "</b><br><span class=\"muted small mono\">" +
      escHtml(d.src) + "</span></td>" +
      "<td>" + notesCell + "</td>" +
      "<td>" + slidesOutCell(o.html) + "</td>" +
      "<td>" + slidesOutCell(o.pdf) + "</td>" +
      "<td>" + slidesOutCell(o.pptx) + "</td>" +
      "<td>" + stale + "<br>" + slidesRunsHtml(d) + "</td></tr>";
  }).join("");
  root.innerHTML =
    '<div class="bt-head"><div>' +
    '<p class="muted small" style="margin:0">Sections → speaker notes (Axiom-first, checkpointed) → widescreen HTML + PDF → PPTX with diagram screenshots. Dated outputs, shipped decks untouched.</p></div></div>' +
    '<div class="form-grid" style="margin-top:8px">' +
    '<label>Deck<br><select id="sldSource" class="input">' + srcOpts + "</select></label>" +
    '<label>Backend<br><select id="sldBackend" class="input">' +
    '<option value="axiom"' + (slidesState.backend === "axiom" ? " selected" : "") + ">axiom (Tailscale GPU)</option>" +
    '<option value="local"' + (slidesState.backend === "local" ? " selected" : "") + ">local (this machine)</option>" +
    "</select></label>" +
    '<label>Model<br><select id="sldModel" class="input"' + (slidesState.models.length ? "" : " disabled") + ">" +
    (modelOpts || "<option>—</option>") + "</select></label>" +
    '<label style="align-self:end"><span class="muted small">Outputs</span><br>' +
    '<input type="checkbox" id="sldPdf"' + (slidesState.pdf ? " checked" : "") + (busy ? " disabled" : "") + "> PDF " +
    '<input type="checkbox" id="sldPptx"' + (slidesState.pptx ? " checked" : "") + (busy ? " disabled" : "") + "> PPTX</label>" +
    "</div>" +
    '<div class="bt-head-btns" style="margin-top:8px">' +
    '<button class="btn" data-act="slidesRefresh"' + (busy ? " disabled" : "") + ">↻ Models &amp; status</button>" +
    '<button class="btn primary" data-act="slidesLaunch"' + (busy || !slidesState.models.length ? " disabled" : "") + ">⬇ Build slide deck</button>" +
    "</div>" +
    '<div class="muted small" style="margin-top:6px">default: <span class="mono">' + escHtml(st.default_model || "") +
    "</span> · " + modelNote + "</div>" +
    '<div class="tbl-wrap" style="margin-top:8px"><table class="tbl"><thead><tr><th>Deck</th><th>Speaker notes</th><th>HTML</th><th>PDF</th><th>PPTX</th><th>Freshness + dated decks</th></tr></thead>' +
    "<tbody>" + rows + "</tbody></table></div>" +
    '<div id="slidesJob">' + slidesJobHtml() + "</div>";
  const src = document.getElementById("sldSource");
  if (src) src.addEventListener("change", function () { slidesState.source = src.value; });
  const be = document.getElementById("sldBackend");
  if (be) be.addEventListener("change", function () {
    slidesState.backend = be.value;
    slidesState.model = "";
    slidesFetchModels().then(renderSlides);
  });
  const mo = document.getElementById("sldModel");
  if (mo) mo.addEventListener("change", function () { slidesState.model = mo.value; });
  const pdf = document.getElementById("sldPdf");
  if (pdf) pdf.addEventListener("change", function () { slidesState.pdf = !!pdf.checked; });
  const px = document.getElementById("sldPptx");
  if (px) px.addEventListener("change", function () { slidesState.pptx = !!px.checked; });
}

function slidesFetchModels() {
  return fetch("/api/slides/models?backend=" + encodeURIComponent(slidesState.backend), { cache: "no-store" })
    .then(function (res) { return res.json(); })
    .then(function (data) {
      slidesState.models = (data && data.models) || [];
      slidesState.modelsOnline = !!(data && data.online);
      if (slidesState.models.length && slidesState.models.indexOf(slidesState.model) < 0) {
        const st = slidesState.status;
        const dflt = st && st.default_model;
        slidesState.model = (dflt && slidesState.models.indexOf(dflt) >= 0) ? dflt : slidesState.models[0];
      }
    })
    .catch(function () {
      slidesState.models = [];
      slidesState.modelsOnline = false;
    });
}

function slidesPoll() {
  const j = slidesState.job;
  if (!j || (j.state !== "queued" && j.state !== "running")) {
    if (slidesState.timer) { clearInterval(slidesState.timer); slidesState.timer = null; }
    slidesRefresh();
    return;
  }
  fetch("/api/slides/job?id=" + encodeURIComponent(j.id)).then(function (res) {
    return res.json();
  }).then(function (data) {
    if (data && !data.error) slidesState.job = data;
    const holder = el("slidesJob");
    if (holder) holder.innerHTML = slidesJobHtml();
    if (slidesState.job && slidesState.job.state !== "queued" && slidesState.job.state !== "running") {
      if (slidesState.timer) { clearInterval(slidesState.timer); slidesState.timer = null; }
      showNotif("Slide build " + slidesState.job.state);
      slidesRefresh();
    } else {
      renderSlides();
    }
  }).catch(function () {
    if (slidesState.timer) { clearInterval(slidesState.timer); slidesState.timer = null; }
  });
}

function slidesLaunch() {
  if (!slidesState.model) { showNotif("Pick a model first"); return; }
  fetch("/api/slides/launch", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      source: slidesState.source,
      model: slidesState.model,
      backend: slidesState.backend,
      pdf: slidesState.pdf,
      pptx: slidesState.pptx
    })
  }).then(function (res) {
    return res.json().then(function (data) { return { status: res.status, data: data }; });
  }).then(function (wrapped) {
    const data = wrapped.data || {};
    if (data.job && !data.error) {
      slidesState.job = { id: data.job, state: "running", steps: [], log: [], params: data.params };
      if (data.busy) showNotif("A slide build is already running — following it");
      else showNotif("Slide build started");
      renderSlides();
      if (slidesState.timer) clearInterval(slidesState.timer);
      slidesState.timer = setInterval(slidesPoll, 3000);
      slidesPoll();
    } else {
      showNotif("Slide build not started: " + (data.error || ("HTTP " + wrapped.status)));
    }
  }).catch(function () {
    showNotif("Slides endpoint unreachable (static host?)");
  });
}

function slidesCancel(jid) {
  if (!jid) return;
  fetch("/api/slides/cancel", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ job: jid })
  }).then(function (res) { return res.json(); }).then(function (data) {
    showNotif(data && data.state ? ("Cancel: " + data.state) : ("Cancel failed: " + ((data && data.error) || "unknown")));
    slidesPoll();
  }).catch(function () { showNotif("Cancel endpoint unreachable"); });
}

function slidesRefresh() {
  fetch("/api/slides/status").then(function (res) {
    if (!res.ok) throw new Error("HTTP " + res.status);
    return res.json();
  }).then(function (data) {
    slidesState.status = data;
    renderSlides();
  }).catch(function () {
    slidesState.status = null;
    renderSlides();
  });
}

function initSlides() {
  if (!el("slides")) return;
  if (slidesState.booted) { renderSlides(); return; }
  slidesState.booted = true;
  renderSlides();
  slidesRefresh();
  slidesFetchModels().then(renderSlides);
  fetch("/api/slides/job").then(function (res) {
    return res.json();
  }).then(function (data) {
    if (data && data.id && (data.state === "queued" || data.state === "running")) {
      slidesState.job = data;
      renderSlides();
      if (slidesState.timer) clearInterval(slidesState.timer);
      slidesState.timer = setInterval(slidesPoll, 3000);
    }
  }).catch(function () {});
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", initSlides);
} else {
  initSlides();
}
