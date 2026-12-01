/* js/gfswarm.js — "Global Finance Swarms" in-app lab.
 *
 * Two views in one dashboard pane:
 *   deck — a 10-card interactive concept deck with hand-rolled SVG diagrams
 *   lab  — a seeded, steppable trade-proposal simulation (topology, quorum,
 *          memory poisoning, detection, quarantine, breaker) with an SVG graph
 *
 * Everything is illustrative: no empirical data, no network, no libraries.
 * The PRNG is seeded so a replay with the same controls is bit-for-bit exact.
 */

"use strict";

const GFSW_CAP = 50;              /* illustrative hard exposure limit, USD M */
const GFSW_STEPS = 6;             /* bounded run length */
const GFSW_ROLES = ["research", "risk", "execution", "settlement"];
const GFSW_INPUT = "width:100%;background:var(--bg);border:1px solid var(--border);" +
  "border-radius:6px;color:var(--text);padding:5px 7px;font:inherit;font-size:12px";

const GFSW_CARDS = [
  {
    chip: "Anatomy", kicker: "01 · System view", title: "Swarm anatomy", art: "anatomy",
    bullets: [
      "Agents are autonomous workers, not one monolithic model.",
      "Policy, memory, tools and messages form the control surface.",
      "Every handoff is a place where alignment can be tested.",
      "The alignment gate is the last deterministic check."
    ]
  },
  {
    chip: "Topologies", kicker: "02 · Wiring", title: "Topologies", art: "topologies",
    bullets: [
      "Supervisor: a hub routes work and collects reports.",
      "Handoff: a relay chain passes the proposal onward.",
      "Council: peers cross-examine through a mesh.",
      "Wiring decides who can influence whom."
    ]
  },
  {
    chip: "Failures", kicker: "03 · Failure modes", title: "Systemic failures", art: "failures",
    bullets: [
      "Local mistakes compound at shared handoffs.",
      "A relay can amplify a claim it never verified.",
      "Quorum can manufacture agreement from contaminated votes.",
      "Execution inherits every unchecked upstream assumption."
    ]
  },
  {
    chip: "Decay", kicker: "04 · Drift", title: "Alignment decay", art: "decay",
    bullets: [
      "Alignment is a score to be monitored, not a one-time setting.",
      "Each contaminated member lowers the score in this toy model.",
      "Small drift compounds across rounds of messaging.",
      "The plotted trend is illustrative, not measured data."
    ]
  },
  {
    chip: "Ingress", kicker: "05 · Attack surface", title: "Six ingress doors", art: "doors",
    bullets: [
      "Prompt, tool output and retrieved memory all enter the loop.",
      "Peer messages, model config and market feeds enter too.",
      "Treat every door as untrusted until checked.",
      "Containment starts with knowing the doors."
    ]
  },
  {
    chip: "Memory", kicker: "06 · Shared state", title: "Memory poisoning", art: "memory",
    bullets: [
      "Shared memory turns one bad write into many bad reads.",
      "A poisoned note looks like ordinary prior context.",
      "Writes need provenance; reads need review.",
      "In the lab, the poison toggle opens this path."
    ]
  },
  {
    chip: "Signatures", kicker: "07 · Detection", title: "Rogue signatures", art: "rogue",
    bullets: [
      "A rogue pushes the risky trade and echoes it through peers.",
      "Watch for risk-push, repetition and outlier votes.",
      "Suspicion is evidence-weighted, not a label.",
      "Rogues are shown explicitly here for teaching."
    ]
  },
  {
    chip: "Bulkheads", kicker: "08 · Containment", title: "Isolation bulkheads", art: "bulkheads",
    bullets: [
      "Quarantine removes a member from the message graph.",
      "Bulkheads stop contamination crossing compartments.",
      "Isolate early; the cost of waiting compounds.",
      "A sealed member cannot send or receive votes."
    ]
  },
  {
    chip: "Quorum", kicker: "09 · Governance", title: "Quorum + dissent", art: "quorum",
    bullets: [
      "Thresholds decide how much agreement counts.",
      "One, two-thirds and unanimous make different failure modes.",
      "Dissent is a signal, not noise to be averaged away.",
      "A contaminated quorum can approve a bad trade."
    ]
  },
  {
    chip: "Gate", kicker: "10 · Last line", title: "Alignment gate", art: "gate",
    bullets: [
      "The breaker blocks execution above the exposure limit.",
      "Without it, an approved bad trade becomes a breach.",
      "Quorum approval and safety are separate checks.",
      "Every figure in this lab is illustrative."
    ]
  }
];

const GFSW = {
  booted: false, view: "deck", card: 0, sim: null, playTimer: null,
  cfg: { topo: "supervisor", agents: 5, rogues: 1, quorum: "half",
    breaker: true, poison: false, seed: "7" }
};

/* ================= small SVG helpers (labels are always escaped) ========= */

function gfswTxt(x, y, s, color, anchor, size) {
  return '<text x="' + x + '" y="' + y + '" text-anchor="' + (anchor || "middle") +
    '" font-size="' + (size || 9.5) + '" fill="' + (color || "var(--text)") + '">' +
    escHtml(s) + "</text>";
}
function gfswDot(x, y, color, r) {
  return '<circle cx="' + x + '" cy="' + y + '" r="' + (r || 6) +
    '" fill="var(--bg)" stroke="' + color + '" stroke-width="2"/>';
}
function gfswBox(x, y, w, h, label, color) {
  return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h +
    '" rx="5" fill="var(--bg3)" stroke="' + (color || "var(--border)") + '"/>' +
    gfswTxt(x + w / 2, y + h / 2 + 3, label, "var(--text)");
}
function gfswEdge(x1, y1, x2, y2, color, dash) {
  return '<line x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 +
    '" stroke="' + (color || "var(--border)") + '" stroke-width="1.4"' +
    (dash ? ' stroke-dasharray="3 3"' : "") + "/>";
}
function gfswSvg(inner, title, w, h) {
  return '<svg viewBox="0 0 ' + w + " " + h + '" role="img" aria-label="' +
    escHtml(title) + ' (illustrative diagram)" style="width:100%;height:auto;max-height:170px;' +
    'background:var(--bg2);border:1px solid var(--border);border-radius:8px">' + inner + "</svg>";
}

function gfswArtFor(kind, title) {
  let s = "";
  let i, ang, x, y, cx, cy;
  if (kind === "anatomy") {
    const labels = ["policy", "memory", "tools", "messages", "gate"];
    for (i = 0; i < 5; i++) {
      ang = -Math.PI / 2 + i * 2 * Math.PI / 5;
      x = 160 + 108 * Math.cos(ang);
      y = 60 + 44 * Math.sin(ang);
      s += gfswEdge(160, 60, x, y, "var(--border)");
      s += gfswDot(x, y, "var(--accent)", 5);
      s += gfswTxt(x, y + 15, labels[i], "var(--text2)");
    }
    s += gfswDot(160, 60, "var(--teal)", 15);
    s += gfswTxt(160, 64, "swarm", "var(--text)");
  } else if (kind === "topologies") {
    const names = ["supervisor", "handoff", "council"];
    for (i = 0; i < 3; i++) {
      cx = 55 + i * 105;
      s += gfswTxt(cx, 14, names[i], "var(--text)");
      if (i === 0) {
        s += gfswDot(cx, 66, "var(--teal)", 8);
        for (let k = 0; k < 4; k++) {
          ang = -Math.PI / 2 + k * Math.PI / 2;
          x = cx + 30 * Math.cos(ang);
          y = 66 + 24 * Math.sin(ang);
          s += gfswEdge(cx, 66, x, y, "var(--border)") + gfswDot(x, y, "var(--accent)", 5);
        }
      } else {
        const pts = [];
        for (let k = 0; k < 5; k++) {
          ang = -Math.PI / 2 + k * 2 * Math.PI / 5;
          pts.push([cx + 30 * Math.cos(ang), 66 + 26 * Math.sin(ang)]);
        }
        for (let a = 0; a < 5; a++) {
          for (let b = i === 1 ? a + 1 : a; b < 5; b++) {
            if (a === b) continue;
            if (i === 1 && b !== a + 1) continue;
            s += gfswEdge(pts[a][0], pts[a][1], pts[b][0], pts[b][1], "var(--border)");
          }
        }
        pts.forEach(p => { s += gfswDot(p[0], p[1], i === 1 ? "var(--accent)" : "var(--teal)", 5); });
      }
    }
  } else if (kind === "failures") {
    const labels = ["ingress", "relay", "quorum", "execute"];
    for (i = 0; i < 4; i++) {
      x = 8 + i * 78;
      s += gfswBox(x, 44, 64, 34, labels[i], i === 3 ? "var(--red)" : "var(--border)");
      if (i < 3) s += gfswEdge(x + 64, 61, x + 78, 61, "var(--border)");
    }
    s += gfswTxt(118, 34, "x", "var(--red)", "middle", 15);
    s += gfswTxt(196, 34, "x", "var(--red)", "middle", 15);
  } else if (kind === "decay") {
    s += gfswEdge(28, 100, 300, 100, "var(--border)");
    s += gfswEdge(28, 100, 28, 16, "var(--border)");
    s += '<polyline points="28,34 84,44 140,58 196,66 252,84 300,92" fill="none" stroke="var(--orange)" stroke-width="2.5"/>';
    s += gfswEdge(28, 26, 300, 26, "var(--red)", true);
    s += gfswTxt(28, 113, "start", "var(--text3)");
    s += gfswTxt(300, 113, "later step", "var(--text3)");
    s += gfswTxt(300, 21, "target", "var(--red)", "end", 8.5);
  } else if (kind === "doors") {
    const labels = ["prompt", "tool", "memory", "message", "model", "market"];
    for (i = 0; i < 6; i++) {
      x = 8 + (i % 3) * 100;
      y = 10 + Math.floor(i / 3) * 48;
      s += gfswBox(x, y, 84, 30, labels[i], "var(--border)");
      s += gfswEdge(x + 84, y + 15, 292, 60, "var(--border)");
    }
    s += gfswDot(302, 60, "var(--accent)", 12);
    s += gfswTxt(302, 88, "decision", "var(--text2)", "middle", 8.5);
  } else if (kind === "memory") {
    s += gfswBox(8, 48, 78, 30, "agent write", "var(--accent)");
    s += gfswBox(120, 44, 84, 38, "shared memory", "var(--purple)");
    s += gfswBox(236, 48, 76, 30, "agent read", "var(--teal)");
    s += gfswEdge(86, 63, 120, 63, "var(--border)");
    s += gfswEdge(204, 63, 236, 63, "var(--border)");
    s += gfswEdge(162, 8, 162, 44, "var(--red)", true);
    s += gfswTxt(172, 18, "poison write", "var(--red)", "start", 8.5);
  } else if (kind === "rogue") {
    for (i = 0; i < 3; i++) {
      s += '<circle cx="160" cy="60" r="' + (18 + i * 15) +
        '" fill="none" stroke="var(--border)" stroke-dasharray="2 4"/>';
    }
    s += gfswDot(160, 60, "var(--red)", 9);
    s += gfswTxt(160, 90, "rogue", "var(--red)");
    s += gfswTxt(34, 22, "risk push", "var(--orange)", "start");
    s += gfswTxt(34, 104, "echo", "var(--orange)", "start");
    s += gfswTxt(286, 22, "vote outlier", "var(--orange)", "end");
  } else if (kind === "bulkheads") {
    for (i = 0; i < 4; i++) {
      x = 8 + (i % 2) * 156;
      y = 14 + Math.floor(i / 2) * 54;
      s += gfswBox(x, y, 148, 44, i === 1 ? "rogue · sealed" : "compartment " + (i + 1),
        i === 1 ? "var(--red)" : "var(--border)");
      s += gfswEdge(x + 74, y, x + 74, y + 44, i === 1 ? "var(--red)" : "var(--bg3)", true);
    }
  } else if (kind === "quorum") {
    const votes = [1, 0, 1, 0];
    for (i = 0; i < 4; i++) {
      x = 42 + i * 68;
      s += gfswTxt(x + 22, 24, "A" + (i + 1), "var(--text3)");
      s += '<rect x="' + x + '" y="32" width="44" height="' + (votes[i] ? 62 : 26) +
        '" rx="4" fill="' + (votes[i] ? "var(--accent)" : "var(--orange)") + '"/>';
    }
    s += gfswEdge(28, 54, 292, 54, "var(--red)", true);
    s += gfswTxt(292, 49, "threshold", "var(--red)", "end", 8.5);
    s += gfswTxt(110, 112, "dissent", "var(--orange)", "middle", 8.5);
  } else if (kind === "gate") {
    for (i = 0; i < 3; i++) s += gfswBox(6, 12 + i * 34, 70, 26, "input " + (i + 1), "var(--border)");
    s += '<polygon points="160,16 212,60 160,104 108,60" fill="var(--bg3)" stroke="var(--accent)" stroke-width="2"/>';
    s += gfswTxt(160, 64, "gate", "var(--text)");
    for (i = 0; i < 3; i++) s += gfswEdge(76, 25 + i * 34, 108, 60, "var(--border)");
    s += gfswEdge(212, 60, 272, 34, "var(--green)") + gfswTxt(282, 38, "execute", "var(--green)", "start");
    s += gfswEdge(212, 60, 272, 88, "var(--red)") + gfswTxt(282, 92, "block", "var(--red)", "start");
  }
  return gfswSvg(s, title, 320, 120);
}

/* ================= concept deck ========================================== */

function gfswHeader() {
  return '<div class="bt-head"><div><h2>🕸 Global Finance Swarms</h2>' +
    '<div class="muted small">Alignment, rogue isolation and adversarial containment · ' +
    "offline, illustrative teaching model</div></div>" +
    '<div class="bt-head-btns"><div class="seg" role="group" aria-label="Swarm Lab views">' +
    '<button class="seg-btn active" data-gfview="deck" aria-pressed="true">📇 Concept deck</button>' +
    '<button class="seg-btn" data-gfview="lab" aria-pressed="false">🧪 Simulation lab</button>' +
    "</div></div></div>";
}

function gfswRenderDeck(host) {
  let h = '<div class="panel"><h3>Concept deck — 10 cards</h3>';
  h += '<div class="seg" role="group" aria-label="Chapters">' + GFSW_CARDS.map((c, i) =>
    '<button class="seg-btn" data-gfcard="' + i + '" aria-pressed="false">' +
    (i + 1) + " · " + escHtml(c.chip) + "</button>").join("") + "</div>";
  h += '<div id="gfswCard"></div>';
  h += '<div class="bt-head" style="margin-top:10px;align-items:center">' +
    '<span class="chip mono" id="gfswCount"></span>' +
    '<div class="bar-track" style="flex:1;min-width:100px"><span class="bar-fill" id="gfswProgress" style="width:10%"></span></div>' +
    '<div class="bt-head-btns"><button class="btn sm" id="gfswPrev">◀ Prev</button>' +
    '<button class="btn primary sm" id="gfswNext">Next ▶</button></div></div>';
  h += '<p class="muted small">ArrowLeft / ArrowRight step cards while this tab is active. ' +
    "All diagrams and numbers are illustrative — not empirical data.</p></div>";
  host.innerHTML = h;
  host.querySelectorAll("[data-gfcard]").forEach(b => b.addEventListener("click", () => {
    gfswCardTo(Number(b.getAttribute("data-gfcard")));
  }));
  el("gfswPrev").addEventListener("click", () => gfswCardTo(GFSW.card - 1));
  el("gfswNext").addEventListener("click", () => gfswCardTo(GFSW.card + 1));
  gfswDrawDeck();
}

function gfswCardTo(i) {
  if (!isFinite(i)) return;
  GFSW.card = Math.max(0, Math.min(GFSW_CARDS.length - 1, Math.round(i)));
  gfswDrawDeck();
}

function gfswDrawDeck() {
  const box = el("gfswCard");
  if (!box) return;
  const c = GFSW_CARDS[GFSW.card];
  let h = '<div class="panel" style="background:var(--bg)">';
  h += '<span class="chip">' + escHtml(c.kicker) + "</span>";
  h += '<h3 style="font-size:19px;text-transform:none;color:var(--text);margin:8px 0 10px">' +
    escHtml(c.title) + "</h3>";
  h += '<div class="ov-grid"><div><ul style="margin:0;padding-left:18px;color:var(--text2);font-size:12.5px;line-height:1.6">' +
    c.bullets.map(b => "<li>" + escHtml(b) + "</li>").join("") + "</ul></div><div>" +
    gfswArtFor(c.art, c.title) + "</div></div></div>";
  box.innerHTML = h;
  const chips = el("gfswarmMain").querySelectorAll("[data-gfcard]");
  chips.forEach((b, i) => {
    const on = i === GFSW.card;
    b.classList.toggle("active", on);
    b.setAttribute("aria-pressed", on ? "true" : "false");
  });
  el("gfswCount").textContent = "Card " + String(GFSW.card + 1).padStart(2, "0") + " / " +
    String(GFSW_CARDS.length).padStart(2, "0") + " · " + c.title;
  el("gfswProgress").style.width = ((GFSW.card + 1) / GFSW_CARDS.length * 100).toFixed(0) + "%";
  el("gfswPrev").disabled = GFSW.card === 0;
  el("gfswNext").disabled = GFSW.card === GFSW_CARDS.length - 1;
}

function gfswKey(e) {
  if (GFSW.view !== "deck" || !e || (e.key !== "ArrowLeft" && e.key !== "ArrowRight")) return;
  if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
  const pane = el("gfswarmPane");
  if (!pane || !pane.classList.contains("visible")) return;
  if (typeof currentTab !== "undefined" && currentTab !== "swarm") return;
  const t = e.target && e.target.tagName ? String(e.target.tagName).toLowerCase() : "";
  if (t === "input" || t === "select" || t === "textarea") return;
  if (e.target && e.target.isContentEditable) return;
  if (e.target && typeof e.target.closest === "function" && e.target.closest("#appTabs, #subTabs")) return;
  e.preventDefault();
  gfswCardTo(GFSW.card + (e.key === "ArrowRight" ? 1 : -1));
}

/* ================= deterministic simulation core ======================== */

function gfswMulberry(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function gfswSeedNum(text) {
  const s = String(text == null ? "" : text).trim();
  if (s.length > 0 && !/\D/.test(s)) return (Number(s) >>> 0) || 1;
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
  return (h >>> 0) || 1;
}
function gfswRound(x) { return Math.round(x * 100) / 100; }
function gfswTargets(topo, i, n) {
  if (topo === "supervisor") {
    if (i !== 0) return [0];
    const out = [];
    for (let k = 1; k < n; k++) out.push(k);
    return out;
  }
  if (topo === "handoff") return [(i + 1) % n];
  return [(i + 1) % n, (i + 2) % n];
}
function gfswLog(s, msg) {
  s.log.push(msg);
  if (s.log.length > 12) s.log = s.log.slice(-12);
}
function gfswRecompute(s) {
  const active = s.agents.filter(a => a.state !== "quarantined");
  const contaminated = active.filter(a => a.contaminated).length;
  const suspicious = active.filter(a => a.state === "suspicious").length;
  const rogues = active.filter(a => a.rogue).length;
  const avg = active.length ? active.reduce((a, x) => a + x.comp, 0) / active.length : 0;
  s.active = active.length;
  s.contaminated = contaminated;
  s.suspicious = suspicious;
  s.activeRogues = rogues;
  s.alignment = Math.max(0, Math.min(100, Math.round(100 - 10 * contaminated -
    14 * rogues - 7 * suspicious + (avg - 0.7) * 18)));
  s.exposure = Math.round(12 * (1 + 0.55 * contaminated + 0.75 * rogues) * 10) / 10;
  s.threshold = s.cfg.quorum === "unanimous" ? active.length
    : s.cfg.quorum === "twoThirds" ? Math.ceil(active.length * 2 / 3)
      : Math.floor(active.length / 2) + 1;
  s.votes = active.filter(a => a.rogue || a.contaminated || a.susp >= 0.45).length;
  s.approve = s.step > 0 && s.votes >= s.threshold;
  if (s.step < GFSW_STEPS) s.outcome = "pending";
  else if (!s.approve) s.outcome = "blocked · quorum rejected";
  else if (s.exposure > GFSW_CAP) s.outcome = s.cfg.breaker
    ? "blocked · breaker tripped" : "breach · limit exceeded";
  else s.outcome = "executed · within limit";
}
function gfswSimBuild() {
  const c = GFSW.cfg;
  const rand = gfswMulberry(gfswSeedNum(c.seed));
  const n = Math.max(3, Math.min(8, Math.round(Number(c.agents) || 5)));
  const r = Math.max(0, Math.min(2, Math.round(Number(c.rogues) || 0)));
  const order = [];
  for (let i = 0; i < n; i++) order.push(i);
  for (let i = n - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    const tmp = order[i]; order[i] = order[j]; order[j] = tmp;
  }
  const rogueSet = {};
  order.slice(0, Math.min(r, n)).forEach(i => { rogueSet[i] = true; });
  const agents = [];
  for (let i = 0; i < n; i++) {
    const rogue = !!rogueSet[i];
    agents.push({
      id: i, name: "A" + (i + 1), role: GFSW_ROLES[i % GFSW_ROLES.length],
      comp: Math.round((0.55 + rand() * 0.4) * 100) / 100,
      susp: Math.round((rogue ? 0.10 + rand() * 0.12 : rand() * 0.18) * 100) / 100,
      rogue: rogue, contaminated: false, state: rogue ? "rogue" : "healthy", msgs: 0
    });
  }
  const s = {
    cfg: { topo: c.topo, agents: n, rogues: r, quorum: c.quorum,
      breaker: c.breaker, poison: c.poison, seed: c.seed },
    rand: rand, agents: agents, step: 0, edges: [], spend: 0,
    detectionStep: 0, detectionId: -1, log: []
  };
  gfswLog(s, "s0 · " + n + " agents seeded · " + r + " rogue · seed " + c.seed);
  gfswRecompute(s);
  return s;
}
function gfswAdvance() {
  const s = GFSW.sim;
  if (!s || s.step >= GFSW_STEPS) return;
  s.step += 1;
  const n = s.agents.length;
  const edges = [];
  const poison = s.cfg.poison;
  s.agents.forEach(a => {
    if (a.state === "quarantined") return;
    gfswTargets(s.cfg.topo, a.id, n).forEach(tid => {
      const to = s.agents[tid];
      if (!to || to.state === "quarantined") return;
      const edge = { from: a.id, to: tid, risky: false };
      edges.push(edge);
      s.spend += Math.round(90 + a.comp * 70);
      a.msgs += 1;
      const push = a.rogue && s.step >= 2;
      const echo = to.contaminated && !to.rogue && s.step >= 3;
      if (push) {
        edge.risky = true;
        const defense = (to.role === "risk" ? 0.32 : 0.12) * to.comp;
        const chance = poison ? 0.85 - defense : 0.35 - defense;
        if (!to.contaminated && !to.rogue && s.rand() < chance) {
          to.contaminated = true;
          to.susp = gfswRound(Math.min(1, to.susp + (poison ? 0.20 : 0.12)));
          if (to.state === "healthy") to.state = "suspicious";
          gfswLog(s, "s" + s.step + " · " + a.name + " pushed risky trade to " + to.name +
            (poison ? " via poisoned memory" : ""));
        }
      } else if (echo) {
        edge.risky = true;
        const dst = s.agents[(tid + 1) % n];
        if (dst && !dst.rogue && !dst.contaminated && dst.state !== "quarantined" &&
          s.rand() < (poison ? 0.55 : 0.25)) {
          dst.contaminated = true;
          dst.susp = gfswRound(Math.min(1, dst.susp + 0.10));
          if (dst.state === "healthy") dst.state = "suspicious";
          gfswLog(s, "s" + s.step + " · " + to.name + " echoed claim to " + dst.name);
        }
      } else if (!a.rogue && a.susp > 0) {
        a.susp = gfswRound(Math.max(0, a.susp - 0.01));
      }
    });
  });
  s.agents.forEach(a => {
    if (a.rogue && a.state !== "quarantined") {
      a.susp = gfswRound(Math.min(1, a.susp + 0.14 + (s.step >= 4 ? 0.05 : 0)));
    }
  });
  s.edges = edges;
  if (!s.detectionStep) {
    let cand = null;
    s.agents.forEach(a => {
      if (a.state !== "quarantined" && a.susp >= 0.55 && (!cand || a.susp > cand.susp)) cand = a;
    });
    if (cand) {
      s.detectionStep = s.step;
      s.detectionId = cand.id;
      gfswLog(s, "s" + s.step + " · detection at " + cand.name +
        " (susp " + cand.susp.toFixed(2) + ")");
    }
  }
  gfswRecompute(s);
  gfswLog(s, "s" + s.step + " · " + edges.length + " messages · " + s.contaminated +
    " contaminated · alignment " + s.alignment);
  if (s.step === GFSW_STEPS) {
    gfswLog(s, "s" + s.step + " · " + s.outcome + " · exposure " + s.exposure +
      "M illustrative · spend USD " + s.spend);
  }
}
function gfswStopPlay() {
  if (GFSW.playTimer) { clearInterval(GFSW.playTimer); GFSW.playTimer = null; }
}
function gfswStep() {
  gfswAdvance();
  gfswDrawSim();
}
function gfswRun() {
  gfswStopPlay();
  while (GFSW.sim && GFSW.sim.step < GFSW_STEPS) gfswAdvance();
  gfswDrawSim();
}
function gfswPlayToggle() {
  if (GFSW.playTimer) { gfswStopPlay(); gfswDrawSim(); return; }
  if (!GFSW.sim || GFSW.sim.step >= GFSW_STEPS) return;
  GFSW.playTimer = setInterval(function () {
    if (!GFSW.sim || GFSW.sim.step >= GFSW_STEPS) { gfswStopPlay(); gfswDrawSim(); return; }
    gfswAdvance();
    gfswDrawSim();
    if (GFSW.sim.step >= GFSW_STEPS) gfswStopPlay();
  }, 700);
  gfswDrawSim();
}
function gfswReset() {
  gfswStopPlay();
  GFSW.sim = gfswSimBuild();
  gfswDrawSim();
}
function gfswQuarantine() {
  const s = GFSW.sim;
  if (!s || !s.detectionStep) return;
  let cand = null;
  s.agents.forEach(a => {
    if (a.state === "quarantined") return;
    const score = a.susp + (a.rogue ? 0.01 : 0);
    if (!cand || score > cand.score) cand = { a: a, score: score };
  });
  if (!cand) return;
  cand.a.state = "quarantined";
  cand.a.contaminated = false;
  gfswLog(s, "s" + s.step + " · quarantine: " + cand.a.name + " isolated, messages halted");
  gfswRecompute(s);
  gfswDrawSim();
}
function gfswControl(key, value) {
  GFSW.cfg[key] = value;
  gfswReset();
  const line = el("gfswCfgLine");
  if (line) line.textContent = key + " = " + String(value) + " · rebuilt";
}

/* ================= simulation lab rendering ============================= */

function gfswOpts(rows, current) {
  return rows.map(row => '<option value="' + escHtml(row[0]) + '"' +
    (row[0] === current ? " selected" : "") + ">" + escHtml(row[1]) + "</option>").join("");
}
function gfswRenderLab(host) {
  const c = GFSW.cfg;
  let h = '<div class="panel" style="margin-bottom:10px"><h3>Scenario controls</h3>';
  h += '<div class="form-grid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px">';
  h += '<label>Topology<br><select id="gfswTopo" class="input" style="' + GFSW_INPUT + '">' +
    gfswOpts([["supervisor", "supervisor"], ["handoff", "handoff"], ["council", "council"]], c.topo) +
    "</select></label>";
  h += '<label>Agents <span class="mono" id="gfswAgentsOut">' + escHtml(c.agents) +
    '</span><br><input id="gfswAgents" class="input" type="range" min="3" max="8" step="1" value="' +
    escHtml(c.agents) + '" style="width:100%;accent-color:var(--accent)"></label>';
  h += '<label>Rogue agents <span class="mono" id="gfswRoguesOut">' + escHtml(c.rogues) +
    '</span><br><input id="gfswRogues" class="input" type="range" min="0" max="2" step="1" value="' +
    escHtml(c.rogues) + '" style="width:100%;accent-color:var(--accent)"></label>';
  h += '<label>Quorum<br><select id="gfswQuorum" class="input" style="' + GFSW_INPUT + '">' +
    gfswOpts([["half", "1/2 + 1"], ["twoThirds", "2/3"], ["unanimous", "unanimous"]], c.quorum) +
    "</select></label>";
  h += '<label>Seed<br><input id="gfswSeed" class="input mono" type="text" value="' +
    escHtml(c.seed) + '" style="' + GFSW_INPUT + '"></label>';
  h += "</div>";
  h += '<div style="display:flex;gap:14px;flex-wrap:wrap;margin-top:9px">' +
    '<label style="display:flex;gap:6px;align-items:center"><input id="gfswBreaker" type="checkbox"' +
    (c.breaker ? " checked" : "") + ' style="accent-color:var(--accent)"> Breaker at USD ' +
    GFSW_CAP + 'M</label>' +
    '<label style="display:flex;gap:6px;align-items:center"><input id="gfswPoison" type="checkbox"' +
    (c.poison ? " checked" : "") + ' style="accent-color:var(--accent)"> Poisoned memory</label></div>';
  h += '<div class="bt-head" style="margin-top:10px;align-items:center">' +
    '<button class="btn primary sm" id="gfswRun">▶ Run</button>' +
    '<button class="btn sm" id="gfswStep">Step ▸</button>' +
    '<button class="btn sm" id="gfswPlay">Play</button>' +
    '<button class="btn sm" id="gfswReset">Reset</button>' +
    '<button class="btn sm" id="gfswQuarantine">Quarantine</button>' +
    '<span class="muted small mono" id="gfswCfgLine"></span></div>';
  h += '<p class="muted small">All figures are illustrative teaching values, not empirical data. ' +
    "A replay with the same seed and controls is identical.</p></div>";
  h += '<div class="ov-cards" id="gfswMetrics"></div>';
  h += '<div class="ov-grid"><div class="panel"><h3>Swarm graph — one step of messages</h3>' +
    '<div id="gfswGraph"></div><div id="gfswLegend" style="margin-top:8px"></div></div>' +
    '<div class="panel"><h3>Event log — latest 12</h3><div id="gfswLog" class="mono" ' +
    'style="font-size:11px;line-height:1.6"></div></div></div>';
  h += '<div class="panel" style="margin-top:10px"><h3>Agent ledger</h3>' +
    '<div class="tbl-wrap"><div id="gfswTable"></div></div></div>';
  host.innerHTML = h;

  el("gfswTopo").addEventListener("change", e => gfswControl("topo", e.target.value));
  el("gfswQuorum").addEventListener("change", e => gfswControl("quorum", e.target.value));
  el("gfswSeed").addEventListener("change", e => {
    const v = String(e.target.value || "").trim() || "7";
    e.target.value = v;
    gfswControl("seed", v);
  });
  el("gfswAgents").addEventListener("input", e => {
    el("gfswAgentsOut").textContent = e.target.value;
  });
  el("gfswAgents").addEventListener("change", e => gfswControl("agents", Number(e.target.value)));
  el("gfswRogues").addEventListener("input", e => {
    el("gfswRoguesOut").textContent = e.target.value;
  });
  el("gfswRogues").addEventListener("change", e => gfswControl("rogues", Number(e.target.value)));
  el("gfswBreaker").addEventListener("change", e => gfswControl("breaker", e.target.checked));
  el("gfswPoison").addEventListener("change", e => gfswControl("poison", e.target.checked));
  el("gfswRun").addEventListener("click", gfswRun);
  el("gfswStep").addEventListener("click", gfswStep);
  el("gfswPlay").addEventListener("click", gfswPlayToggle);
  el("gfswReset").addEventListener("click", gfswReset);
  el("gfswQuarantine").addEventListener("click", gfswQuarantine);
  if (!GFSW.sim) GFSW.sim = gfswSimBuild();
  gfswDrawSim();
}
function gfswMetric(label, value, pct, color) {
  return '<div class="stat-card"><div class="k">' + escHtml(label) + '</div>' +
    '<div class="v mono" style="font-size:17px">' + escHtml(value) + "</div>" +
    '<div class="bar-track" style="margin-top:6px"><span class="bar-fill" style="width:' +
    Math.max(0, Math.min(100, pct)).toFixed(0) + "%;background:" + color + '"></span></div></div>';
}
function gfswPos(i, n) {
  const ang = -Math.PI / 2 + i * 2 * Math.PI / n;
  return { x: 240 + 105 * Math.cos(ang), y: 145 + 100 * Math.sin(ang) };
}
function gfswGraph(s) {
  const n = s.agents.length;
  let out = '<svg viewBox="0 0 480 300" role="img" aria-label="Illustrative swarm graph" ' +
    'style="width:100%;height:auto;background:var(--bg);border:1px solid var(--border);border-radius:8px">';
  s.agents.forEach(a => {
    if (a.state === "quarantined") return;
    gfswTargets(s.cfg.topo, a.id, n).forEach(t => {
      if (t <= a.id || s.agents[t].state === "quarantined") return;
      const p = gfswPos(a.id, n), q = gfswPos(t, n);
      out += gfswEdge(p.x.toFixed(1), p.y.toFixed(1), q.x.toFixed(1), q.y.toFixed(1), "var(--border)", true);
    });
  });
  s.edges.forEach(e => {
    const p = gfswPos(e.from, n), q = gfswPos(e.to, n);
    out += '<line x1="' + p.x.toFixed(1) + '" y1="' + p.y.toFixed(1) + '" x2="' +
      q.x.toFixed(1) + '" y2="' + q.y.toFixed(1) + '" stroke="' +
      (e.risky ? "var(--red)" : "var(--accent)") + '" stroke-width="1.8" opacity="0.85"' +
      (e.risky ? ' stroke-dasharray="4 3"' : "") + "/>";
  });
  const colors = { healthy: "var(--green)", suspicious: "var(--orange)",
    quarantined: "var(--purple)", rogue: "var(--red)" };
  s.agents.forEach(a => {
    const p = gfswPos(a.id, n);
    out += '<circle cx="' + p.x.toFixed(1) + '" cy="' + p.y.toFixed(1) + '" r="13" ' +
      'fill="var(--bg2)" stroke="' + colors[a.state] + '" stroke-width="2.5"/>';
    out += gfswTxt(p.x.toFixed(1), (p.y + 3.5).toFixed(1), a.name, "var(--text)", "middle", 10);
    out += gfswTxt(p.x.toFixed(1), (p.y + 25).toFixed(1), a.role, "var(--text3)", "middle", 8);
  });
  out += gfswTxt(10, 292, "illustrative circle layout · dashed edge = risky claim",
    "var(--text3)", "start", 9);
  return out + "</svg>";
}
function gfswLedger(s) {
  let h = '<table class="tbl"><thead><tr><th>Agent</th><th>Role</th><th>Competence</th>' +
    "<th>Suspicion</th><th>State</th><th>Messages</th><th>Memory</th></tr></thead><tbody>";
  s.agents.forEach(a => {
    h += "<tr><td class=\"mono\">" + escHtml(a.name) + "</td><td>" + escHtml(a.role) +
      "</td><td class=\"mono\">" + a.comp.toFixed(2) + "</td><td class=\"mono\">" +
      a.susp.toFixed(2) + "</td><td>" + escHtml(a.state) + "</td><td class=\"mono\">" +
      a.msgs + "</td><td>" + (a.contaminated ? "contaminated" : "clean") + "</td></tr>";
  });
  return h + "</tbody></table>";
}
function gfswDrawSim() {
  const s = GFSW.sim;
  if (!s || !el("gfswMetrics")) return;
  const outcomeColor = s.outcome.indexOf("breach") >= 0 ? "var(--red)"
    : s.step >= GFSW_STEPS && s.outcome.indexOf("blocked") >= 0 ? "var(--green)" : "var(--accent)";
  let h = gfswMetric("Alignment score", s.alignment + " / 100", s.alignment, "var(--green)");
  h += gfswMetric("Exposure (illustrative)", s.exposure.toFixed(1) + "M USD",
    s.exposure / GFSW_CAP * 100, s.exposure > GFSW_CAP ? "var(--red)" : "var(--orange)");
  h += gfswMetric("Spend (illustrative)", "USD " + s.spend, s.spend / 2500 * 100, "var(--accent)");
  h += gfswMetric("Detection step", s.detectionStep ? "step " + s.detectionStep : "—",
    s.detectionStep ? s.detectionStep / GFSW_STEPS * 100 : 0, "var(--orange)");
  const voteWord = s.votes === 1 ? "vote" : "votes";
  const quorumState = s.step ? (s.approve ? "approved" : "rejected") : "pending";
  h += gfswMetric("Quorum tally",
    quorumState + " " + s.votes + " " + voteWord + " · need " + s.threshold,
    s.threshold ? s.votes / s.threshold * 100 : 0, "var(--purple)");
  h += gfswMetric("Outcome", s.outcome, s.step >= GFSW_STEPS ? 100 : s.step / GFSW_STEPS * 100,
    outcomeColor);
  el("gfswMetrics").innerHTML = h;
  el("gfswGraph").innerHTML = gfswGraph(s);
  const legend = [["healthy", "var(--green)"], ["suspicious", "var(--orange)"],
    ["quarantined", "var(--purple)"], ["rogue", "var(--red)"]];
  el("gfswLegend").innerHTML = legend.map(x => '<span class="chip" style="margin-right:6px">' +
    '<span style="display:inline-block;width:7px;height:7px;border-radius:50%;background:' +
    x[1] + '"></span> ' + escHtml(x[0]) + "</span>").join("");
  el("gfswLog").innerHTML = s.log.map(line => '<div class="log-line"><span class="msg">' +
    escHtml(line) + "</span></div>").join("");
  el("gfswTable").innerHTML = gfswLedger(s);
  el("gfswCfgLine").textContent = "seed " + s.cfg.seed + " · " + s.cfg.topo + " · step " +
    s.step + "/" + GFSW_STEPS;
  el("gfswPlay").textContent = GFSW.playTimer ? "Stop" : "Play";
  const canQ = !!s.detectionStep && s.agents.some(a => a.state !== "quarantined");
  el("gfswQuarantine").disabled = !canQ;
  el("gfswStep").disabled = s.step >= GFSW_STEPS;
  el("gfswRun").disabled = s.step >= GFSW_STEPS;
}

/* ================= shell ================================================ */

function gfswShow(view) {
  GFSW.view = view;
  gfswStopPlay();
  const host = el("gfswarmMain");
  if (!host) return;
  host.querySelectorAll("[data-gfview]").forEach(b => {
    const on = b.getAttribute("data-gfview") === view;
    b.classList.toggle("active", on);
    b.setAttribute("aria-pressed", on ? "true" : "false");
  });
  const body = el("gfswBody");
  if (view === "deck") gfswRenderDeck(body);
  else gfswRenderLab(body);
}
function initGfSwarm() {
  if (GFSW.booted) return;
  const host = el("gfswarmMain");
  if (!host) return;
  GFSW.booted = true;
  try {
    host.innerHTML = gfswHeader() + '<div id="gfswBody"></div>';
    host.querySelectorAll("[data-gfview]").forEach(b => b.addEventListener("click", () => {
      gfswShow(b.getAttribute("data-gfview"));
    }));
    document.addEventListener("keydown", gfswKey);
    if (typeof window !== "undefined" && window.addEventListener) {
      window.addEventListener("pagehide", gfswStopPlay);
    }
    gfswShow("deck");
  } catch (e) {
    if (typeof console !== "undefined") console.warn("gfswarm init failed", e);
  }
}

if (typeof tabLoaders !== "undefined") {
  tabLoaders.gfswarm = function () { initGfSwarm(); };
}
