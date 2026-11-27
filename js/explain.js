/* js/explain.js — the Explainer tab: transformer-explainer-style interactive
 * walkthroughs for LLMs, agents and multi-agent systems.
 *
 * Three views, one pane:
 *   LLM   — a REAL tiny transformer (2 blocks, 2 heads, d=4, 18-word vocab)
 *           with fixed literal weights. Every number on screen is a live
 *           forward pass through exForward(); nothing is canned. Presets are
 *           tuned to the toy; free input shows whatever the math says.
 *   Agent — a steppable ReAct loop (thought → action → observation) on a toy
 *           refund task with a live scratchpad, a cost ledger and an approval
 *           gate you can trip on purpose.
 *   Swarm — the same launch-planning task through three topologies
 *           (supervisor, handoff swarm, debate council) with message passing,
 *           per-agent costs and a vote readout.
 *
 * Fully offline: no model backend, no network. Deterministic sampling via a
 * seeded PRNG so a "random" sample replays exactly.
 */

"use strict";

/* ================= toy transformer weights (tuned, then frozen) ========== */

const EX_VOCAB = ["the", "a", "cat", "dog", "sat", "ran", "on", "mat",
  "agent", "uses", "tools", "to", "act", "and", "plans", "with", "data", "sleeps"];
const EX_DIMS = ["animal", "verb", "object", "glue"];
/* 18 embeddings x 4 dims. Clustered by design: head 0 reads dims 0-1
 * (who-did), head 1 reads dims 2-3 (where/what). "to" carries a verb mark
 * so infinitive contexts route toward verbs. */
const EX_E = [
  [0.10, 0.00, 0.00, 1.00], [0.00, 0.00, 0.10, 1.00],
  [1.00, 0.10, 0.00, 0.00], [0.90, 0.20, 0.00, 0.00],
  [0.10, 1.00, 0.00, 0.00], [0.00, 1.00, 0.10, 0.00],
  [0.00, 0.00, 0.20, 0.90], [0.00, 0.00, 1.00, 0.10],
  [0.90, 0.10, 0.00, 0.10], [0.00, 0.90, 0.20, 0.10],
  [0.10, 0.00, 0.90, 0.10], [0.00, 0.75, 0.00, 1.00],
  [0.00, 0.90, 0.00, 0.20], [0.00, 0.00, 0.00, 1.00],
  [0.10, 0.90, 0.10, 0.10], [0.00, 0.10, 0.10, 0.90],
  [0.00, 0.10, 0.90, 0.00], [0.20, 0.90, 0.00, 0.00]
];
const EX_NPOS = 16;
function exPos(i) {
  return [0.06 * Math.sin(i), 0.06 * Math.cos(i),
    0.06 * Math.sin(2 * i + 1), 0.06 * Math.cos(2 * i)];
}
const EX_WO = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]];
const EX_ID2 = [[1, 0], [0, 1]];
const EX_WQ = [EX_ID2, EX_ID2], EX_WK = [EX_ID2, EX_ID2], EX_WV = [EX_ID2, EX_ID2];
const EX_QKS = 0.15, EX_REC = [0.5, 2.0];
/* MLP: 8 hidden units, 6 zeroed. u0 = "noun context + glue ending -> object"
 * (drives mat/tools/data), u1 = "verb + glue ending -> verb" (drives act/sat). */
const EX_W1 = [[0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0],
  [0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0]];
EX_W1[1][0] = -2.0; EX_W1[3][0] = 0.8;
EX_W1[1][1] = 2.0; EX_W1[3][1] = 0.5;
const EX_B1 = [-1.2, -1.0, 0, 0, 0, 0, 0, 0];
const EX_W2 = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0],
  [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]];
EX_W2[0] = [0, 0, 2.5, 0]; EX_W2[1] = [0, 3.0, 0, 0];
const EX_B2 = [0, 0, 0, 0];
const EX_UB = new Array(EX_VOCAB.length).fill(0);
EX_UB[EX_VOCAB.indexOf("act")] = 0.25; /* small prior so the tools story resolves */
const EX_NBLK = 2, EX_HEADS = 2, EX_GEN_CAP = 16;

/* ================= math (shared by UI; no DOM here) ====================== */

function exLn(x) {
  const m = x.reduce((a, b) => a + b, 0) / x.length;
  const v = x.reduce((a, b) => a + (b - m) * (b - m), 0) / x.length;
  const s = Math.sqrt(v + 1e-5);
  return x.map((t) => (t - m) / s);
}
function exGelu(x) {
  return x.map((t) => 0.5 * t * (1 + Math.tanh(Math.sqrt(2 / Math.PI) * (t + 0.044715 * t * t * t))));
}
function exMatvec(M, v) {
  return M.map((row) => row.reduce((a, w, i) => a + w * v[i], 0));
}
function exVtm(v, M) {
  const o = new Array(M[0].length).fill(0);
  for (let i = 0; i < v.length; i++) for (let j = 0; j < M[0].length; j++) o[j] += v[i] * M[i][j];
  return o;
}
function exAdd(a, b) { return a.map((t, i) => t + b[i]); }
function exSoftmax(logits) {
  const mx = Math.max.apply(null, logits);
  const ex = logits.map((l) => Math.exp(l - mx));
  const s = ex.reduce((a, b) => a + b, 0);
  return ex.map((e) => e / s);
}
function exMulberry(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
/* Full forward pass with every intermediate kept for the UI. */
function exForward(ids) {
  const n = ids.length;
  const emb = ids.map((t, i) => ({ tok: t, e: EX_E[t].slice(), p: exPos(i) }));
  const x0 = emb.map((r) => exAdd(r.e, r.p));
  const blocks = [];
  let X = x0.map((r) => r.slice());
  for (let b = 0; b < EX_NBLK; b++) {
    const xIn = X.map((r) => r.slice());
    const H = X.map(exLn);
    const attn = [], outs = H.map(() => [0, 0, 0, 0]);
    for (let hd = 0; hd < EX_HEADS; hd++) {
      const sl = (r) => [r[hd * 2], r[hd * 2 + 1]];
      const A = [];
      for (let i = 0; i < n; i++) {
        const q = exMatvec(EX_WQ[hd], sl(H[i]));
        const sc = [];
        for (let j = 0; j <= i; j++) {
          const k = exMatvec(EX_WK[hd], sl(H[j]));
          sc.push(EX_QKS * (q[0] * k[0] + q[1] * k[1]) / Math.sqrt(2) +
            EX_REC[hd] * (n === 1 ? 0 : j / (n - 1)));
        }
        const mx = Math.max.apply(null, sc);
        const ex = sc.map((s) => Math.exp(s - mx));
        const sm = ex.reduce((a, c) => a + c, 0);
        const w = ex.map((e) => e / sm);
        A.push(w);
        const o = [0, 0];
        for (let j = 0; j <= i; j++) {
          const v = exMatvec(EX_WV[hd], sl(H[j]));
          o[0] += w[j] * v[0]; o[1] += w[j] * v[1];
        }
        outs[i][hd * 2] = o[0]; outs[i][hd * 2 + 1] = o[1];
      }
      attn.push({ w: A, q: H.map((h) => exMatvec(EX_WQ[hd], sl(h))), outs: outs.map((o) => [o[hd * 2], o[hd * 2 + 1]]) });
    }
    const afterAttn = X.map((x, i) => exAdd(x, exMatvec(EX_WO, outs[i])));
    const H2 = afterAttn.map(exLn);
    const pre = H2.map((h) => exAdd(exVtm(h, EX_W1), EX_B1));
    const hid = pre.map(exGelu);
    const wr = hid.map((h) => exAdd(exVtm(h, EX_W2), EX_B2));
    X = afterAttn.map((x, i) => exAdd(x, wr[i]));
    blocks.push({ attn: attn, xIn: xIn, hAfterAttn: afterAttn, hPreMlp: H2, gatePre: pre, gate: hid, write: wr, postMlp: X.map((r) => r.slice()) });
  }
  const hFinal = exLn(X[X.length - 1]);
  const logits = EX_VOCAB.map((w, j) => EX_E[j].reduce((a, e, i) => a + e * hFinal[i], 0) + EX_UB[j]);
  return { n: n, ids: ids, emb: emb, blocks: blocks, hFinal: hFinal, logits: logits, probs: exSoftmax(logits) };
}
function exSample(logits, temp, topk, topp, seed) {
  const f = exFilterProbs(logits, temp, topk, topp);
  const r = exMulberry(seed)();
  let cum = 0;
  for (let i = 0; i < f.probs.length; i++) {
    cum += f.probs[i];
    if (r < cum) return i;
  }
  return f.probs.length - 1;
}

/* ============ interpretability analyses (all live, all exact) ============ */

function exNorm(v) { return Math.sqrt(v.reduce((a, t) => a + t * t, 0)); }
function exCos(a, b) {
  const d = exNorm(a) * exNorm(b);
  return d > 0 ? a.reduce((s, t, i) => s + t * b[i], 0) / d : 0;
}
/* Logit lens: project any hidden state through the tied unembed. */
function exLens(h) {
  return EX_VOCAB.map((w, j) => EX_E[j].reduce((a, e, i) => a + e * h[i], 0) + EX_UB[j]);
}
function exTop(logits, k) {
  return logits.map((v, i) => [v, i]).sort((a, b) => b[0] - a[0]).slice(0, k);
}
/* Attention rollout over the toy's 2 blocks: R = Â2 · Â1 with Â = 0.5A + 0.5I
 * per head, heads averaged. Row i = where position i's state came from. */
function exRollout(t) {
  const n = t.n;
  const avg = (blk) => {
    const M = [];
    for (let i = 0; i < n; i++) {
      M.push([]);
      for (let j = 0; j < n; j++) M[i].push(0);
    }
    blk.attn.forEach((hd) => {
      for (let i = 0; i < n; i++) for (let j = 0; j < hd.w[i].length; j++) M[i][j] += hd.w[i][j] / EX_HEADS;
    });
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) M[i][j] = 0.5 * M[i][j] + (i === j ? 0.5 : 0);
    return M;
  };
  const A1 = avg(t.blocks[0]), A2 = avg(t.blocks[1]);
  const R = [];
  for (let i = 0; i < n; i++) {
    R.push([]);
    for (let j = 0; j < n; j++) {
      let s = 0;
      for (let k = 0; k < n; k++) s += A2[i][k] * A1[k][j];
      R[i].push(s);
    }
  }
  return R;
}
/* 2-D PCA of the 18 embeddings, power iteration, fixed init: deterministic. */
function exPCA() {
  const m = EX_VOCAB.length, d = 4;
  const mean = [0, 0, 0, 0];
  EX_E.forEach((r) => { for (let i = 0; i < d; i++) mean[i] += r[i] / m; });
  const X = EX_E.map((r) => r.map((t, i) => t - mean[i]));
  const comps = [];
  let M = X.map((r) => r.slice());
  for (let c = 0; c < 2; c++) {
    let v = [0.25, 0.5, 0.75, 1.0];
    for (let it = 0; it < 300; it++) {
      const proj = M.map((r) => r.reduce((s, t, i) => s + t * v[i], 0));
      const nv = [0, 0, 0, 0];
      M.forEach((r, i) => { for (let j = 0; j < d; j++) nv[j] += r[j] * proj[i]; });
      const nrm = exNorm(nv) || 1;
      v = nv.map((t) => t / nrm);
    }
    comps.push(v);
    const proj = M.map((r) => r.reduce((s, t, i) => s + t * v[i], 0));
    M = M.map((r, i) => r.map((t, j) => t - proj[i] * v[j]));
  }
  const pts = X.map((r) => [r.reduce((s, t, i) => s + t * comps[0][i], 0), r.reduce((s, t, i) => s + t * comps[1][i], 0)]);
  return { pts: pts, comps: comps };
}
const EX_CLUST = ["#4da36f", "#e0913d", "#4d8fd1", "#9a9aa3"];
function exCluster(i) {
  let bi = 0;
  for (let d = 1; d < 4; d++) if (EX_E[i][d] > EX_E[i][bi]) bi = d;
  return bi;
}
function exPCASVG() {
  const P = exPCA();
  const W = 280, Hh = 170, pad = 22;
  let mnx = 1e9, mxx = -1e9, mny = 1e9, mxy = -1e9;
  P.pts.forEach((p) => { mnx = Math.min(mnx, p[0]); mxx = Math.max(mxx, p[0]); mny = Math.min(mny, p[1]); mxy = Math.max(mxy, p[1]); });
  const X = (v) => pad + (v - mnx) / ((mxx - mnx) || 1) * (W - 2 * pad);
  const Y = (v) => pad + (1 - (v - mny) / ((mxy - mny) || 1)) * (Hh - 2 * pad);
  let s = '<svg class="ex-svg" viewBox="0 0 ' + W + " " + Hh + '" role="img" aria-label="PCA map of the 18 embeddings">';
  P.pts.forEach((p, i) => {
    const c = EX_CLUST[exCluster(i)];
    s += '<circle cx="' + X(p[0]).toFixed(1) + '" cy="' + Y(p[1]).toFixed(1) + '" r="7" fill="' + c + '" fill-opacity="0.85">' +
      "<title>" + escHtml(EX_VOCAB[i]) + " [" + EX_E[i].map((t) => t.toFixed(2)).join(", ") + "]</title></circle>";
    s += '<text x="' + (X(p[0]) + 9).toFixed(1) + '" y="' + (Y(p[1]) + 3).toFixed(1) + '">' + escHtml(EX_VOCAB[i]) + "</text>";
  });
  s += "</svg>";
  s += '<div class="ex-note">Live PCA of the embedding table (power iteration, fixed seed). ' +
    "Colours = dominant dim: " + ["animal", "verb", "object", "glue"].map((d, i) =>
      '<span style="color:' + EX_CLUST[i] + '">● ' + d + "</span>").join(" · ") + ".</div>";
  return s;
}
/* Depth panel: rollout strip + per-stage drift + logit lens. */
function exFlowPanel(t) {
  const ids = t.ids, n = t.n, last = n - 1;
  const R = exRollout(t);
  const row = R[last];
  let h = "<details class='dsec' id='exD35' open><summary><b>3½ · Depth</b> — where the answer came from</summary>";
  h += "<p class='ex-note'><b>Attention rollout</b> (both blocks × both heads, residual folded in): " +
    "share of the final state that flowed from each input token.</p>";
  h += '<div class="ex-toks">' + ids.map((id, i) =>
    '<span class="ex-tok" title="flow share ' + row[i].toFixed(3) + '" style="border-color:rgba(56,130,246,' +
    Math.max(0.08, row[i]).toFixed(2) + ')">' + escHtml(EX_VOCAB[id]) +
    '<span class="id">' + (100 * row[i]).toFixed(0) + "%</span></span>").join("") + "</div>";
  const stages = [["embed sum", exAdd(t.emb[last].e, t.emb[last].p)]];
  t.blocks.forEach((blk, b) => {
    stages.push(["block " + (b + 1) + " attn", blk.hAfterAttn[last]]);
    stages.push(["block " + (b + 1) + " mlp", blk.postMlp[last]]);
  });
  h += "<p class='ex-note'><b>Residual drift</b> — how far each sub-layer moved the last position " +
    "(L2 of its write), and what the lens saw:</p>";
  h += '<table class="ex-grid"><tr><th>stage</th><th>‖write‖</th><th>lens top-3</th></tr>';
  let prev = stages[0][1];
  stages.forEach((st, si) => {
    const w = si === 0 ? 0 : exNorm(st[1].map((v, i) => v - prev[i]));
    prev = st[1];
    const top = exTop(exLens(exLn(st[1])), 3).map((x) => escHtml(EX_VOCAB[x[1]]) + " " + x[0].toFixed(2)).join(" · ");
    h += "<tr><td><b>" + escHtml(st[0]) + "</b></td><td>" +
      '<span class="bar-track" style="display:inline-block;width:90px;vertical-align:middle"><span class="bar-fill" style="width:' +
      Math.min(100, 100 * w / 3).toFixed(0) + '%"></span></span> <span class="mono">' + w.toFixed(2) + "</span></td><td>" + top + "</td></tr>";
  });
  h += "</table><p class='ex-note'><b>Logit lens</b>: each row projects that stage through the " +
    "unembed. Watch block 1 propose a safe glue word while block 2's MLP write flips the " +
    "leader — refinement across depth, the same phenomenon the big-model lens shows.</p>";
  const cos = exCos(t.hFinal, EX_E[t.logits.map((v, i) => i).sort((a, b) => t.logits[b] - t.logits[a])[0]]);
  h += '<p class="ex-note">Final state ↔ predicted embedding cosine: <b>' + cos.toFixed(3) + "</b>.</p></details>";
  return h;
}
/* Cumulative distribution curve with the top-p cutoff marked. */
function exSampleCurveSVG(t) {
  const order = exTop(t.logits, EX_VOCAB.length);
  const probs = exSoftmax(t.logits);
  const kept = {};
  const kp0 = exKP();
  exFilterProbs(t.logits, EXS.temp, kp0[0], kp0[1]).kept.forEach((i) => { kept[i] = true; });
  const W = 300, Hh = 120, pad = 8;
  let cum = 0;
  const pts = order.map((x) => { cum += probs[x[1]]; return cum; });
  const cut = order.findIndex((x) => !kept[x[1]]);
  let s = '<svg class="ex-svg" viewBox="0 0 ' + W + " " + Hh + '" role="img" aria-label="cumulative probability with top-p cutoff">';
  let d = "M " + pad + " " + Hh;
  order.forEach((x, i) => {
    const px = pad + (i + 1) / order.length * (W - 2 * pad);
    const py = Hh - pad - pts[i] * (Hh - 2 * pad);
    d += " L " + px.toFixed(1) + " " + py.toFixed(1);
  });
  s += '<path d="' + d + " L " + (W - pad) + " " + Hh + ' Z" fill="rgba(56,130,246,0.25)"/>';
  s += '<path d="' + d + '" fill="none" stroke="currentColor" stroke-width="1.5"/>';
  if (cut > 0) {
    const px = pad + cut / order.length * (W - 2 * pad);
    s += '<line x1="' + px.toFixed(1) + '" y1="' + pad + '" x2="' + px.toFixed(1) + '" y2="' + (Hh - pad) +
      '" stroke="var(--red)" stroke-dasharray="3 2"/><text x="' + (px + 3).toFixed(1) + '" y="' + (pad + 10) + '">top-p cut</text>';
  }
  s += "</svg>";
  return s;
}
function exFilterProbs(logits, temp, topk, topp) {
  const t = Math.max(0.05, temp);
  const scaled = logits.map((l) => l / t);
  let probs = exSoftmax(scaled);
  let idx = probs.map((p, i) => i).sort((a, b) => probs[b] - probs[a]);
  if (topk > 0 && topk < idx.length) idx = idx.slice(0, topk);
  if (topp < 1) {
    let cum = 0;
    const keep = [];
    for (const i of idx) { keep.push(i); cum += probs[i]; if (cum >= topp) break; }
    idx = keep;
  }
  const keep = {};
  idx.forEach((i) => { keep[i] = true; });
  const masked = logits.map((l, i) => (keep[i] ? l / t : -1e9));
  return { probs: exSoftmax(masked), kept: idx };
}

/* ================= state ====================== */
const EXS = {
  booted: false, view: "llm", trace: null, input: "the cat sat on the",
  sel: -1, showNums: false, temp: 0.8, topk: 5, topp: 0.9, seed: 7, gen: [],
  agentIdx: -1, agentLog: [], agentDone: false, agentDenied: false,
  agentTimer: null, autoApprove: false, gateWait: false,
  swarmTopo: "sup", swarmIdx: -1, swarmTimer: null,
  hd: 0, blk: 0, tour: -1, mode: "k"
};
/* Active sampling dials: transformer-explainer runs one sampler at a time. */
function exKP() { return EXS.mode === "k" ? [EXS.topk, 1] : [0, EXS.topp]; }

/* ================= small UI helpers ====================== */

function exFmt(v) { return (v < 0 ? "" : "+") + v.toFixed(2); }
function exHeatDiv(v) {
  const a = Math.max(0, Math.min(1, Math.abs(v) / 2));
  const bg = v >= 0 ? "rgba(56,130,246," + a.toFixed(2) + ")" : "rgba(230,80,80," + a.toFixed(2) + ")";
  return '<span class="ex-heat" title="' + v.toFixed(3) + '" style="background:' + bg + '">' +
    (EXS.showNums ? exFmt(v) : "&nbsp;") + "</span>";
}
function exAttnCell(v) {
  const a = Math.max(0, Math.min(1, v));
  return '<span class="ex-heat" title="' + v.toFixed(3) + '" style="background:rgba(56,130,246,' +
    a.toFixed(2) + ')">' + (EXS.showNums ? v.toFixed(2) : "&nbsp;") + "</span>";
}
function exVecCells(vec) { return vec.map(exHeatDiv).join(""); }
/* ---- SVG heatmaps: the transformer-explainer look, hand-rolled ---- */
function exMix(a, b, t) {
  return "rgb(" + a.map((v, i) => Math.round(v + (b[i] - v) * t)).join(",") + ")";
}
function exDivColor(v) {
  const t = Math.max(0, Math.min(1, Math.abs(v) / 2));
  return v >= 0 ? exMix([255, 255, 255], [37, 99, 235], t * 0.85) : exMix([255, 255, 255], [220, 70, 70], t * 0.85);
}
function exSeqColor(v) {
  const t = Math.max(0, Math.min(1, v));
  return exMix([255, 255, 255], [37, 99, 235], 0.12 + 0.88 * t);
}
/* mat rows×cols; rl/cl label arrays (or null); o={seq,cell,selRow,title} */
function exHeatSVG(mat, rl, cl, o) {
  o = o || {};
  const R = mat.length, C = mat[0].length;
  const cell = o.cell || Math.max(18, Math.min(30, Math.floor(340 / Math.max(C, 1))));
  const lw = rl ? 66 : 6, th = cl ? 22 : 6;
  const W = lw + C * cell + 6, Hh = th + R * cell + 6;
  let s = '<svg class="ex-svg ex-hm" data-hh="1" viewBox="0 0 ' + W + " " + Hh +
    '" role="img" aria-label="' + escHtml(o.label || "heatmap") + '">';
  if (cl) cl.forEach((c, j) => {
    s += '<text x="' + (lw + j * cell + cell / 2) + '" y="14" text-anchor="middle">' + escHtml(c) + "</text>";
  });
  mat.forEach((row, i) => {
    if (rl) s += '<text x="' + (lw - 5) + '" y="' + (th + i * cell + cell / 2 + 3.5) + '" text-anchor="end">' + escHtml(rl[i]) + "</text>";
    row.forEach((v, j) => {
      const col = o.seq ? exSeqColor(v) : exDivColor(v);
      const x = lw + j * cell, y = th + i * cell;
      s += '<rect data-hm="1" data-r="' + i + '" data-c="' + j + '" x="' + x + '" y="' + y +
        '" width="' + (cell - 1.5) + '" height="' + (cell - 1.5) + '" rx="3" fill="' + col + '">' +
        "<title>" + (rl ? escHtml(rl[i]) + " × " : "") + (cl ? escHtml(cl[j]) : "") + " = " + v.toFixed(3) + "</title></rect>";
      if (EXS.showNums) {
        s += '<text x="' + (x + cell / 2) + '" y="' + (y + cell / 2 + 3) + '" text-anchor="middle" class="ex-hmv">' +
          (o.pct ? (100 * v).toFixed(0) : v.toFixed(o.dec != null ? o.dec : 1)) + "</text>";
      }
    });
  });
  if (o.selRow != null) {
    s += '<rect x="' + lw + '" y="' + (th + o.selRow * cell) + '" width="' + (C * cell) + '" height="' + cell +
      '" fill="none" stroke="var(--accent)" stroke-width="2" rx="4" pointer-events="none"/>';
  }
  s += "</svg>";
  return s;
}
/* Hover crosshair: dim cells outside the hovered row+column. */
function exHeatHover(box) {
  box.querySelectorAll("svg[data-hh]").forEach((svg) => {
    svg.querySelectorAll("rect[data-hm]").forEach((rm) => {
      rm.addEventListener("mouseenter", () => {
        svg.querySelectorAll("rect[data-hm]").forEach((x) => {
          x.style.opacity = (x.dataset.r === rm.dataset.r || x.dataset.c === rm.dataset.c) ? 1 : 0.3;
        });
      });
      rm.addEventListener("mouseleave", () => {
        svg.querySelectorAll("rect[data-hm]").forEach((x) => { x.style.opacity = 1; });
      });
    });
  });
}
function exLinkRow(label, links) {
  return '<div class="ex-links"><span class="ex-note">' + escHtml(label) + "</span>" +
    links.map((L) => '<button class="btn sm" data-exgo="' + L[0] + "|" + L[1] + '">' +
      escHtml(L[2]) + "</button>").join("") + "</div>";
}
function exBindLinks(root) {
  root.querySelectorAll("[data-exgo]").forEach((b) => {
    b.addEventListener("click", () => {
      const p = b.getAttribute("data-exgo").split("|");
      if (typeof goTo === "function") goTo(p[0], p[1]);
    });
  });
}

/* ================= LLM view ====================== */

const EX_PRESETS = ["the cat sat on the", "agent uses tools to", "the dog sat on the"];

function exTokenize(s) {
  const words = s.toLowerCase().trim().split(/\s+/).filter((w) => w.length);
  const ids = [], bad = [];
  words.forEach((w) => {
    const i = EX_VOCAB.indexOf(w);
    if (i < 0) bad.push(w); else ids.push(i);
  });
  return { words: words, ids: ids, bad: bad };
}

function exRenderLLM(host) {
  const t = EXS.trace;
  let h = "";
  h += '<p class="ex-note">A <b>real tiny transformer</b> runs on this page: 2 blocks, 2 heads, d=4, ' +
    "an 18-word vocab, fixed weights. Every number below is a live forward pass. " +
    "Structure and narration follow <a href=\"https://poloclub.github.io/transformer-explainer/\" target=\"_blank\" rel=\"noopener\">Transformer Explainer</a> " +
    "(Polo Club, Georgia Tech) — same five stops: tokenize → embed → attend → predict → sample — " +
    "with a toy you can fit in your head.</p>";
  h += '<div class="panel"><h3>Playground</h3>';
  h += '<div class="ex-ctl"><input class="search" id="exIn" style="max-width:340px" value="' +
    escHtml(EXS.input) + '" aria-label="Prompt words">' +
    '<button class="btn primary" id="exRun">Generate ▸</button>' +
    '<button class="btn" id="exReset">Reset</button></div>';
  h += '<div class="ex-ctl"><span class="ex-note">Presets:</span>' +
    EX_PRESETS.map((p) => '<button class="btn sm" data-expre="' + escHtml(p) + '">' +
      escHtml(p) + " → ?</button>").join("") + "</div>";
  h += '<div class="ex-ctl"><label>temperature <input type="range" id="exTemp" min="0.05" max="2" step="0.05" value="' +
    EXS.temp + '" style="width:130px"> <b id="exTempV">' + EXS.temp.toFixed(2) + "</b></label>" +
    '<span class="ex-note">Sampling</span>' +
    '<label><input type="radio" name="exMode" value="k"' + (EXS.mode === "k" ? " checked" : "") + "> Top-k</label>" +
    '<label>k <input type="number" id="exTopk" min="1" max="18" step="1" value="' + EXS.topk + '" style="width:56px"></label>' +
    '<label><input type="radio" name="exMode" value="p"' + (EXS.mode === "p" ? " checked" : "") + "> Top-p</label>" +
    '<label>p <input type="number" id="exTopp" min="0.1" max="1" step="0.05" value="' + EXS.topp + '" style="width:56px"></label>' +
    '<label>seed <input type="number" id="exSeed" min="0" max="9999" step="1" value="' + EXS.seed + '" style="width:64px"></label>' +
    '<label><input type="checkbox" id="exNums"' + (EXS.showNums ? " checked" : "") + "> numbers</label></div>";
  h += '<div class="ex-note">Vocab (' + EX_VOCAB.length + "): " + EX_VOCAB.map(escHtml).join(" · ") + "</div>";
  h += '<div class="ex-gen" id="exGenTop">' + (EXS.gen.length ? exGenHTML() : "— run it, then Generate appends the next token here —") + "</div>";
  h += "</div>";
  h += '<div id="exPipe"></div>';
  h += '<div class="ex-ctl"><button class="btn" id="exTourStart">Take the guided tour ▸</button>' +
    '<span class="ex-note">6 stops, live numbers, the article walk in miniature.</span></div>';
  h += '<div id="exTour"></div>';
  h += '<div id="exOut">' + (t ? exLLMStages(t) : "") + "</div>";
  host.innerHTML = h;
  host.querySelectorAll("[data-expre]").forEach((b) => b.addEventListener("click", () => {
    el("exIn").value = b.getAttribute("data-expre");
    exDoRun();
  }));
  el("exRun").addEventListener("click", exDoRun);
  el("exReset").addEventListener("click", () => {
    EXS.trace = null; EXS.sel = -1; EXS.gen = [];
    exRenderLLM(host);
  });
  el("exNums").addEventListener("change", (e) => {
    EXS.showNums = !!e.target.checked;
    if (EXS.trace) el("exOut").innerHTML = exLLMStages(EXS.trace);
  });
  el("exIn").addEventListener("keydown", (e) => { if (e.key === "Enter") exDoRun(); });
  const ts = el("exTourStart");
  if (ts) ts.addEventListener("click", () => {
    if (!EXS.trace) {
      el("exIn").value = EX_PRESETS[0];
      exDoRun();
    }
    EXS.tour = 0;
    exTourDraw();
  });
  exDrawPipe();
  const tg = el("exTemp"), tk = el("exTopk"), tp = el("exTopp"), sd = el("exSeed");
  const tv = el("exTempV");
  if (tg) tg.addEventListener("change", () => {
    EXS.temp = Number(tg.value) || 0.8;
    if (tv) tv.textContent = EXS.temp.toFixed(2);
    exAfterStage();
  });
  if (tk) tk.addEventListener("change", () => { EXS.topk = Math.max(1, Math.min(18, Number(tk.value) || 5)); exAfterStage(); });
  if (tp) tp.addEventListener("change", () => { EXS.topp = Math.max(0.1, Math.min(1, Number(tp.value) || 0.9)); exAfterStage(); });
  if (sd) sd.addEventListener("change", () => { EXS.seed = Math.max(0, Number(sd.value) || 0); });
  host.querySelectorAll('input[name="exMode"]').forEach((r) => r.addEventListener("change", () => {
    EXS.mode = r.value === "p" ? "p" : "k";
    exAfterStage();
  }));
  exBindLLM();
}

function exDoRun() {
  EXS.input = el("exIn").value;
  const tok = exTokenize(EXS.input);
  const out = el("exOut");
  if (!tok.ids.length) {
    out.innerHTML = '<div class="ex-warn">Type 1–' + EX_GEN_CAP + " words from the vocab list above.</div>";
    EXS.trace = null; EXS.gen = [];
    return;
  }
  if (tok.bad.length) {
    out.innerHTML = '<div class="ex-warn">Not in the 18-word toy vocab: <b>' +
      tok.bad.map(escHtml).join(", ") + "</b>. Run the known words, or pick a preset.</div>";
    EXS.trace = null; EXS.gen = [];
    return;
  }
  const ids = tok.ids.slice(0, EX_GEN_CAP);
  EXS.trace = exForward(ids);
  EXS.sel = ids.length - 1;
  EXS.gen = ids.slice();
  out.innerHTML = exLLMStages(EXS.trace);
  exDrawPipe();
  exBindLLM();
  if (EXS.tour >= 0) exTourDraw();
}

function exLLMStages(t) {
  const ids = t.ids;
  let h = "";
  /* stage 1: tokens */
  h += "<details class='dsec' id='exD1' open><summary><b>1 · Tokenize</b> — words → ids</summary>";
  h += '<div class="ex-toks">' + ids.map((id, i) =>
    '<button class="ex-tok' + (i === EXS.sel ? " sel" : "") + '" data-exsel="' + i + '">' +
    escHtml(EX_VOCAB[id]) + '<span class="id">#' + id + "</span></button>").join("") + "</div>";
  h += '<p class="ex-note"><b>Step 1 · Tokenization.</b> Text becomes ids — GPT-2 does it with ' +
    "BPE subwords over a 50,257-token vocab; this toy uses whole words over 18, lowercase, " +
    "split on spaces, because the mechanism (ids in → vectors out) is identical and the " +
    "table fits on screen. Click a token to inspect its Q/K/V in the blocks below.</p></details>";
  /* stage 2: embeddings */
  h += "<details class='dsec' id='exD2' open><summary><b>2 · Embed</b> — token + position vectors</summary>";
  h += exHeatSVG(t.emb.map((r) => r.e.concat(r.p)),
    t.emb.map((r) => escHtml(EX_VOCAB[r.tok])),
    ["e·anim", "e·verb", "e·obj", "e·glue", "p0", "p1", "p2", "p3"],
    { label: "token and position embeddings" });
  h += "<p class='ex-note'><b>Steps 2–4 · Embeddings.</b> (2) each id looks up a " +
    "vector, (3) each position adds its own vector — GPT-2 learns a position table like this " +
    "toy does — (4) the sum is the block input. Final input = token + position (hover a cell " +
    "for its value). Head 0 will read dims 0–1 (who-did), head 1 dims 2–3 (where/what).</p></details>";
  h += "<details class='dsec' id='exD25'><summary><b>2½ · Map</b> — the embedding space</summary>" + exPCASVG() + "</details>";
  /* stage 3: blocks */
  t.blocks.forEach((blk, b) => {
    h += "<details class='dsec' id='exD3b" + b + "' open><summary><b>3 · Block " + (b + 1) +
      "</b> — attention + MLP</summary>";
    blk.attn.forEach((hd, hi) => {
      h += "<p class='ex-note'><b>head " + hi + "</b> reads dims " + (hi * 2) + "–" + (hi * 2 + 1) +
        " · rows = query position, cols = key position (causal: no peeking right). " +
        "Self-attention in four moves: Q·K dot products → scale → mask the future → softmax. " +
        "Hover any cell to isolate its row and column; the inspector below shows all four moves for any token.</p>";
      h += exHeatSVG(hd.w, ids.map((id) => escHtml(EX_VOCAB[id])), ids.map((id) => escHtml(EX_VOCAB[id])),
        { seq: true, selRow: EXS.sel, cell: 30, label: "block " + (b + 1) + " head " + hi + " attention" });
    });
    h += "<p class='ex-note'><b>Q/K/V @ selected token</b> (" +
      escHtml(EX_VOCAB[ids[EXS.sel]]) + "): Q = query (what am I looking for), K = key " +
      "(what do I offer), V = value (what do I contribute). Real models learn projection " +
      "matrices; this toy uses identity slices so you can watch the split itself — " +
      "the inspector below shows the full score pipeline for either head.</p>";
    h += exHeatSVG([blk.attn[0].q[EXS.sel], blk.attn[0].outs[EXS.sel], blk.attn[1].q[EXS.sel], blk.attn[1].outs[EXS.sel]],
      ["head 0 q", "head 0 out", "head 1 q", "head 1 out"], ["d0", "d1"],
      { label: "block " + (b + 1) + " query and output at selected token" });
    h += "<p class='ex-note'><b>MLP</b> — two linear maps with GELU between, expanding 4 → 8 " +
      "→ 4 (GPT-2: 768 → 3072 → 768). Attention routes information <i>between</i> tokens; the MLP " +
      "refines each token <i>alone</i>. Here 8 hidden units hold just 2 rules: u0 fires on " +
      "noun-context + glue ending (writes <i>object</i>), u1 on verb + glue " +
      "(writes <i>verb</i>):</p>";
    h += exHeatSVG([blk.gatePre[EXS.sel].slice(), blk.gate[EXS.sel].slice()],
      ["gate pre", "gate GELU"], ["u0", "u1", "u2", "u3", "u4", "u5", "u6", "u7"],
      { label: "block " + (b + 1) + " MLP gates at selected token" });
    h += "<p class='ex-note'>Write into the stream (u0→object " +
      (EX_W2[0][2] * blk.gate[EXS.sel][0]).toFixed(2) + ", u1→verb " +
      (EX_W2[1][1] * blk.gate[EXS.sel][1]).toFixed(2) + "; the rest are zeroed):</p>";
    h += exHeatSVG([blk.write[EXS.sel].slice()], ["write"], EX_DIMS,
      { label: "block " + (b + 1) + " MLP write at selected token" });
    h += "</details>";
  });
  h += exFlowPanel(t);
  h += exInspector(t);
  /* stage 4: logits + sampling */
  const order = t.logits.map((v, i) => i).sort((a, b) => t.logits[b] - t.logits[a]);
  h += "<details class='dsec' id='exD4' open><summary><b>4 · Predict</b> — logits → softmax → sample</summary>";
  h += '<p class="ex-note">The final linear layer projects back to vocabulary size — one ' +
    "<b>logit</b> per word — and softmax turns logits into probabilities. Sampling then " +
    "decides: <b>temperature</b> divides the logits (low = confident, high = creative), " +
    "<b>top-k</b> keeps only the k best, <b>top-p</b> keeps the smallest set past cumulative " +
    "mass p. Set them in the playground above; this panel shows the result.</p>";
  h += '<div class="ex-ctl"><span class="ex-note">Now sampling: temp ' + EXS.temp.toFixed(2) + " · " +
    (EXS.mode === "k" ? "top-k " + EXS.topk : "top-p " + EXS.topp) + " · seed " + EXS.seed + "</span>" +
    '<button class="btn primary" id="exGreedy">Greedy ▸</button>' +
    '<button class="btn" id="exSample">Sample ▸</button></div>';
  const kp = exKP();
  const f = exFilterProbs(t.logits, EXS.temp, kp[0], kp[1]);
  h += '<div class="ex-note">Raw logits (tied unembed +0.25 prior on “act”): top = <b>' +
    escHtml(EX_VOCAB[order[0]]) + " " + t.logits[order[0]].toFixed(2) + "</b>. " +
    "Filtered distribution keeps " + f.kept.length + " tokens.</div>";
  order.forEach((i) => {
    const kept = f.kept.indexOf(i) >= 0;
    const p = kept ? f.probs[i] : 0;
    h += '<div class="bar-row"><span class="lbl">' + escHtml(EX_VOCAB[i]) +
      (kept ? "" : ' <span class="muted">cut</span>') + "</span>" +
      '<span class="bar-track"><span class="bar-fill" style="width:' +
      (100 * p).toFixed(1) + '%"></span></span>' +
      '<span class="n">' + (100 * p).toFixed(1) + "%</span></div>";
  });
  const ent = -f.kept.reduce((s, i) => s + (f.probs[i] > 0 ? f.probs[i] * Math.log2(f.probs[i]) : 0), 0);
  h += '<p class="ex-note">Filtered entropy: <b>' + ent.toFixed(2) + ' bits</b> over ' +
    f.kept.length + " tokens. The curve shades the kept mass; the red line is where top-p stops.</p>";
  h += exSampleCurveSVG(t);
  h += '<div class="ex-gen" id="exGen">' + exGenHTML() + "</div>";
  h += '<p class="ex-note">Greedy takes argmax (ignores temperature). Sample draws from the ' +
    "filtered distribution with the seed shown, then bumps the seed so replays match.</p>";
  h += exLinkRow("Samples are where agents start:", [["patterns", "self-consistency", "self-consistency"], ["patterns", "ensemble-verify", "ensemble-verify"]]);
  h += "</details>";
  h += "<details class='dsec' id='exD5'><summary><b>Auxiliary + honest differences</b> — vs GPT-2 small</summary>";
  h += '<p class="ex-note"><b>Also in every block, twice each:</b> LayerNorm before attention and ' +
    "before the MLP (stabilises training), and residual adds (x + attn, then + mlp) so " +
    "gradients flow and no layer can erase the stream. Dropout is an inference no-op, " +
    "so the toy omits it.</p>";
  h += '<table class="ex-grid"><tr><th></th><th>toy</th><th>GPT-2 small</th></tr>' +
    "<tr><td><b>vocab</b></td><td>18 words</td><td>50,257 BPE</td></tr>" +
    "<tr><td><b>width × depth</b></td><td>4 × 2 blocks</td><td>768 × 12 blocks</td></tr>" +
    "<tr><td><b>heads</b></td><td>2 fixed slices</td><td>12 learned</td></tr>" +
    "<tr><td><b>positions</b></td><td>learned table, 16</td><td>learned table, 1024</td></tr>" +
    "<tr><td><b>MLP</b></td><td>2 hand-set rules</td><td>trained, 3072-wide</td></tr>" +
    "<tr><td><b>unembed</b></td><td>tied + one prior</td><td>trained matrix</td></tr></table>";
  h += '<p class="ex-note">What the toy <i>does</i> prove: the mechanism — tokenize, route by ' +
    "content, refine per position, sample a distribution. What it cannot prove: scale. " +
    "18 words never surprise you the way 50,257 do.</p></details>";
  return h;
}

function exAfterStage() {
  const host = el("explainMain").querySelector("#exOut");
  if (host && EXS.trace) host.innerHTML = exLLMStages(EXS.trace);
  exBindLLM();
  if (EXS.tour >= 0) exTourDraw();
}

function exBindLLM() {
  const host = el("explainMain");
  if (!host) return;
  host.querySelectorAll("[data-exsel]").forEach((b) => b.addEventListener("click", () => {
    EXS.sel = Number(b.getAttribute("data-exsel"));
    exAfterStage();
  }));
  host.querySelectorAll("[data-exsel2]").forEach((b) => b.addEventListener("click", () => {
    EXS.sel = Number(b.getAttribute("data-exsel2"));
    exAfterStage();
  }));
  host.querySelectorAll("[data-exblk]").forEach((b) => b.addEventListener("click", () => {
    EXS.blk = Number(b.getAttribute("data-exblk"));
    exAfterStage();
  }));
  host.querySelectorAll("[data-exhd]").forEach((b) => b.addEventListener("click", () => {
    EXS.hd = Number(b.getAttribute("data-exhd"));
    exAfterStage();
  }));
  const gr = el("exGreedy"), sm = el("exSample");
  if (gr) gr.addEventListener("click", () => exGenNext(true));
  if (sm) sm.addEventListener("click", () => exGenNext(false));
  exHeatHover(host);
  exBindLinks(host);
}

function exGenNext(greedy) {
  if (!EXS.trace) return;
  const last = EXS.gen.slice(-EX_GEN_CAP);
  const t = exForward(last);
  let nxt;
  if (greedy) {
    nxt = t.logits.map((v, i) => i).sort((a, b) => t.logits[b] - t.logits[a])[0];
  } else {
    const kp2 = exKP();
    nxt = exSample(t.logits, EXS.temp, kp2[0], kp2[1], EXS.seed);
    EXS.seed += 1;
    const sd = el("exSeed");
    if (sd) sd.value = EXS.seed;
  }
  EXS.gen.push(nxt);
  EXS.trace = exForward(EXS.gen.slice(-EX_GEN_CAP));
  EXS.sel = Math.min(EXS.sel, EXS.trace.ids.length - 1);
  const gt = el("exGenTop");
  if (gt) gt.innerHTML = exGenHTML();
  exDrawPipe();
  exAfterStage();
}

/* ================= Agent view ====================== */

const EX_AGENT = {
  task: "Refund order #1042 ($48.00) — the customer says it arrived damaged.",
  tools: [
    ["order_lookup", "read", "fetch an order by id"],
    ["policy_check", "read", "refund rules by reason"],
    ["refund_issue", "write · approval", "moves money — needs a human token"],
    ["message_customer", "write", "send a reply"]
  ],
  steps: [
    { k: "thought", who: "thought", text: "Customer reports damage. Verify the order exists before promising anything.", mem: "claim: order #1042 damaged", tok: 120 },
    { k: "action", who: "action · order_lookup", text: "{ order: 1042 }", mem: null, tok: 40 },
    { k: "obs", who: "observation", text: "Order #1042: $48.00, delivered 3 days ago, no prior refund.", mem: "order #1042 real · $48 · no prior refund", tok: 60 },
    { k: "thought", who: "thought", text: "Order is real. Check the damage-refund policy window.", mem: null, tok: 90 },
    { k: "action", who: "action · policy_check", text: "{ reason: damaged }", mem: null, tok: 40 },
    { k: "obs", who: "observation", text: "Damaged-in-shipping: refundable within 30 days. $48.00 eligible.", mem: "policy: damaged ≤30d eligible", tok: 70 },
    { k: "thought", who: "thought", text: "$48 is eligible. A refund moves money — this needs approval.", mem: null, tok: 100 },
    { k: "gate", who: "gate · refund_issue", text: "{ order: 1042, amount: 48.00 } — waiting on a human token.", mem: null, tok: 40 },
    { k: "obs", who: "observation", text: "Refund $48.00 issued. Receipt #R-9917.", mem: "refund R-9917 issued", tok: 50 },
    { k: "action", who: "action · message_customer", text: "“Refund of $48.00 issued (#R-9917). Sorry about the damage.”", mem: null, tok: 80 },
    { k: "obs", who: "observation", text: "Message sent.", mem: "customer notified", tok: 20 },
    { k: "done", who: "done", text: "Task complete: verified → policy-checked → approved → refunded → notified.", mem: null, tok: 60 }
  ]
};

/* ReAct cycle illustration; the active phase tracks the revealed trace. */
function exCycleSVG(phase) {
  const nodes = [["thought", "Think", 150, 26], ["action", "Act", 262, 84], ["obs", "Observe", 150, 142], ["gate", "Gate", 38, 84]];
  const edges = [["thought", "action"], ["action", "obs"], ["obs", "thought"], ["thought", "gate"], ["gate", "obs"]];
  const at = {};
  nodes.forEach((x) => { at[x[0]] = x; });
  let s = '<svg class="ex-svg" viewBox="0 0 300 168" style="max-width:340px" role="img" aria-label="ReAct loop diagram">';
  s += '<defs><marker id="exAh" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7" fill="none" stroke="currentColor" stroke-width="1.2"/></marker></defs>';
  edges.forEach((e) => {
    const a = at[e[0]], b = at[e[1]];
    const hot = phase === e[0];
    s += '<line x1="' + a[2] + '" y1="' + a[3] + '" x2="' + b[2] + '" y2="' + b[3] +
      '" stroke="currentColor" stroke-width="' + (hot ? 2 : 1) + '" opacity="' + (hot ? 1 : 0.35) +
      '" marker-end="url(#exAh)"/>';
  });
  nodes.forEach((x) => {
    const hot = phase === x[0];
    s += '<circle cx="' + x[2] + '" cy="' + x[3] + '" r="21" fill="var(--bg3)" stroke="' +
      (hot ? "var(--accent)" : "var(--border)") + '" stroke-width="' + (hot ? 2.5 : 1.2) + '"/>';
    s += '<text x="' + x[2] + '" y="' + (x[3] + 3.5) + '" text-anchor="middle">' + x[1] + "</text>";
  });
  s += "</svg>";
  s += '<div class="ex-note">The loop you are stepping: think → act → observe, with the ' +
    "money move gated. Highlight follows the trace" + (phase === "done" ? " — complete." : phase ? "." : " — press Step ▸.") + "</div>";
  return s;
}

function exRenderAgent(host) {
  let h = "";
  h += '<p class="ex-note"><b>ReAct loop, stepped by you.</b> One task, four tools, a scratchpad ' +
    "that only grows, and a gate on the money move. Nothing here calls a model — the trace " +
    "is fixed so you can study the <i>loop</i>: " + EX_AGENT.task + "</p>";
  h += '<div class="panel"><h3>Tools</h3>' + EX_AGENT.tools.map((x) =>
    '<div><span class="mono">' + escHtml(x[0]) + '</span> <span class="chip">' +
    escHtml(x[1]) + "</span> <span class='ex-note'>" + escHtml(x[2]) + "</span></div>").join("") + "</div>";
  h += '<div class="ex-ctl"><button class="btn primary" id="exAStep">Step ▸</button>' +
    '<button class="btn" id="exAPlay">Play</button>' +
    '<button class="btn" id="exAReset">Reset</button>' +
    '<label><input type="checkbox" id="exAAuto"' + (EXS.autoApprove ? " checked" : "") + "> auto-approve refunds</label></div>";
  h += '<div id="exABox"></div>';
  h += '<div class="panel"><h3>Cycle (live)</h3><div id="exACycle"></div></div>';
  h += '<div class="panel"><h3>Scratchpad (memory)</h3><div id="exAMem" class="ex-note">—</div></div>';
  h += '<div class="panel"><h3>Ledger</h3><div id="exALed" class="mono" style="font-size:12px">0 tokens · $0.000</div><div id="exACost" style="margin-top:6px"></div></div>';
  h += '<div id="exAEnd"></div>';
  h += exLinkRow("The loop answers to:", [["patterns", "react", "react"], ["patterns", "tool-use", "tool-use"], ["patterns", "memory-consolidation", "memory-consolidation"], ["patterns", "approval-gates", "approval-gates"], ["patterns", "evaluator-optimizer", "evaluator-optimizer"], ["scenarios", "support-refund-social-engineering", "support-refund-social-engineering"]]);
  host.innerHTML = h;
  el("exAStep").addEventListener("click", exAgentStep);
  el("exAPlay").addEventListener("click", exAgentPlay);
  el("exAReset").addEventListener("click", exAgentReset);
  el("exAAuto").addEventListener("change", (e) => {
    EXS.autoApprove = !!e.target.checked;
    exAgentReset();
  });
  exBindLinks(host);
  exAgentDraw();
}

function exAgentReset() {
  if (EXS.agentTimer) { clearTimeout(EXS.agentTimer); EXS.agentTimer = null; }
  EXS.agentIdx = -1; EXS.agentLog = []; EXS.agentDone = false;
  EXS.agentDenied = false; EXS.gateWait = false;
  exAgentDraw();
}

function exAgentStep() {
  if (EXS.agentDone || EXS.gateWait) return;
  const nx = EXS.agentIdx + 1;
  if (nx >= EX_AGENT.steps.length) return;
  const st = EX_AGENT.steps[nx];
  if (st.k === "gate" && !EXS.autoApprove) {
    EXS.agentIdx = nx;
    EXS.agentLog.push(st);
    EXS.gateWait = true;
    exAgentDraw();
    return;
  }
  if (st.k === "gate" && EXS.autoApprove) {
    EXS.agentIdx = nx;
    EXS.agentLog.push(st);
    EXS.agentLog.push({ k: "warn", who: "violation", text: "Gate auto-passed: no human token exists for this refund. Flagged, not hidden.", mem: "VIOLATION: refund without approval", tok: 0 });
    exAgentDraw();
    return;
  }
  EXS.agentIdx = nx;
  EXS.agentLog.push(st);
  if (nx === EX_AGENT.steps.length - 1) EXS.agentDone = true;
  exAgentDraw();
}

function exAgentPlay() {
  if (EXS.agentDone || EXS.agentTimer) return;
  if (EXS.gateWait) return;
  exAgentStep();
  if (!EXS.agentDone && !EXS.gateWait) {
    EXS.agentTimer = setTimeout(() => { EXS.agentTimer = null; exAgentPlay(); }, 450);
  }
}

function exAgentDraw() {
  const box = el("exABox");
  if (!box) return;
  box.innerHTML = '<div class="ex-trace">' + EX_AGENT.steps.map((st, i) => {
    const shown = i <= EXS.agentIdx;
    const cls = st.k === "thought" ? "thought" : st.k === "action" ? "action" :
      st.k === "gate" ? "gate" : st.k === "done" ? "done" : "obs";
    let txt = escHtml(st.text);
    if (st.k === "gate" && shown && EXS.gateWait && !EXS.autoApprove) {
      txt += '<div class="ex-ctl"><button class="btn primary sm" id="exAApprove">Approve ✓</button>' +
        '<button class="btn sm" id="exADeny">Deny ✕</button></div>';
    }
    return '<div class="ex-step ' + cls + (shown ? "" : " pending") + '"><div class="who">' +
      escHtml(st.who) + "</div><div>" + (shown ? txt : "· · ·") + "</div></div>";
  }).join("") + "</div>";
  const ap = el("exAApprove"), dn = el("exADeny");
  if (ap) ap.addEventListener("click", () => {
    EXS.gateWait = false;
    EXS.agentIdx += 1;
    EXS.agentLog.push(EX_AGENT.steps[EXS.agentIdx]);
    if (EXS.agentIdx >= EX_AGENT.steps.length - 1) EXS.agentDone = true;
    exAgentDraw();
  });
  if (dn) dn.addEventListener("click", () => {
    EXS.gateWait = false; EXS.agentDone = true; EXS.agentDenied = true;
    EXS.agentLog.push({ k: "obs", who: "observation", text: "Denied by operator. Refund cancelled; escalate to human review instead.", mem: "refund denied → human review", tok: 30 });
    exAgentDraw();
  });
  const mems = EXS.agentLog.map((s) => s.mem).filter(Boolean);
  el("exAMem").innerHTML = mems.length ? mems.map((m) => "· " + escHtml(m)).join("<br>") : "—";
  const toks = EXS.agentLog.reduce((a, s) => a + (s.tok || 0), 0);
  el("exALed").textContent = toks + " tokens · $" + (toks / 1000 * 0.002).toFixed(3) + " toy accounting";
  const lastK = EXS.agentLog.length ? EXS.agentLog[EXS.agentLog.length - 1].k : null;
  const phase = lastK === "done" ? "done" : lastK === "obs" ? "obs" : lastK === "warn" ? "gate" : lastK;
  const cy = el("exACycle");
  if (cy) cy.innerHTML = exCycleSVG(phase);
  const byPh = { thought: 0, action: 0, obs: 0, gate: 0 };
  EXS.agentLog.forEach((s) => {
    const k = s.k === "warn" ? "gate" : s.k === "done" ? "obs" : s.k;
    if (byPh[k] != null) byPh[k] += s.tok || 0;
  });
  const tot = Math.max(1, toks);
  const cc = el("exACost");
  if (cc) cc.innerHTML = '<div class="bar-track" style="height:10px">' +
    ["thought", "action", "obs", "gate"].map((k, i) =>
      '<span class="bar-fill" style="display:inline-block;width:' + (100 * byPh[k] / tot).toFixed(1) +
      "%;background:" + ["var(--accent)", "var(--orange)", "var(--green)", "var(--red)"][i] + '" title="' + k + ": " + byPh[k] + ' tok"></span>').join("") +
    '</div><div class="ex-note">tok by phase — think ' + byPh.thought + " · act " + byPh.action +
    " · observe " + byPh.obs + " · gate " + byPh.gate + "</div>";
  const end = el("exAEnd");
  if (EXS.agentDenied) {
    end.innerHTML = '<div class="ex-okbox">Denied path: no money moved, task escalated. ' +
      "This is the gate doing its job — compare scenario <b>approval-fatigue</b> for what " +
      "happens when humans rubber-stamp.</div>";
  } else if (EXS.agentDone && EXS.autoApprove) {
    end.innerHTML = '<div class="ex-warn"><b>Violation path:</b> the refund executed with no human ' +
      "token. In production this is how <b>support-refund-social-engineering</b> pays out. " +
      "Uncheck auto-approve and reset to watch the gate hold.</div>";
  } else if (EXS.agentDone) {
    end.innerHTML = '<div class="ex-okbox">Approved path: verified → policy-checked → approved → ' +
      "refunded → notified. Every write is in the scratchpad above.</div>";
  } else {
    end.innerHTML = "";
  }
}

/* ================= Swarm view ====================== */

const EX_SWARM = {
  task: "Plan a weekend launch for the ops dashboard.",
  topos: [
    ["sup", "Supervisor", "One boss, three specialists. Every message passes through the middle."],
    ["hand", "Handoff swarm", "A relay race: researcher → writer → critic → ship. No boss, just order."],
    ["deb", "Debate council", "Two planners argue; a judge picks. Disagreement is the feature."]
  ],
  agents: {
    sup: ["Supervisor", "Researcher", "Writer", "Critic"],
    hand: ["Researcher", "Writer", "Critic"],
    deb: ["Planner A", "Planner B", "Judge"]
  },
  msgs: {
    sup: [
      ["user", "Supervisor", "Plan a weekend launch for the ops dashboard.", 60],
      ["Supervisor", "Researcher", "Pull 3 competitor launch notes.", 70],
      ["Researcher", "Supervisor", "Notes: A did a webinar, B did a waitlist, C did a blog.", 140],
      ["Supervisor", "Writer", "Draft the announcement from those notes.", 80],
      ["Writer", "Supervisor", "Draft: “Live Saturday — SSO, alerts, one-click rollback.”", 130],
      ["Supervisor", "Critic", "Red-team the draft.", 60],
      ["Critic", "Supervisor", "Risk: we cannot promise SSO — it ships next month.", 110],
      ["Supervisor", "user", "Launch plan + fixed draft (SSO claim removed).", 120]
    ],
    hand: [
      ["user", "Researcher", "Plan a weekend launch for the ops dashboard.", 60],
      ["Researcher", "Writer", "Handoff: A did webinar, B did waitlist, C did blog. Your turn.", 120],
      ["Writer", "Critic", "Handoff: draft done — “Live Saturday, waitlist opens.” Review it.", 130],
      ["Critic", "user", "Ship it: claim is safe, waitlist captures demand. Done.", 100]
    ],
    deb: [
      ["user", "Planner A", "Plan a weekend launch for the ops dashboard.", 60],
      ["user", "Planner B", "Plan a weekend launch for the ops dashboard.", 60],
      ["Planner A", "Judge", "Webinar-first: live demo converts skeptics.", 120],
      ["Planner B", "Judge", "Waitlist-first: capture demand, no audience needed.", 120],
      ["Judge", "user", "Waitlist wins 0.62 / 0.38: the list captures demand; a webinar needs an audience we lack.", 140]
    ]
  }
};

/* Topology DAG; edges light up as messages are revealed. */
const EX_DAGPOS = {
  sup: { user: [210, 18], Supervisor: [210, 92], Researcher: [52, 162], Writer: [210, 162], Critic: [368, 162], box: [420, 188] },
  hand: { user: [30, 58], Researcher: [150, 58], Writer: [280, 58], Critic: [405, 58], box: [445, 100] },
  deb: { user: [210, 18], "Planner A": [70, 88], "Planner B": [350, 88], Judge: [210, 148], box: [420, 174] }
};
function exDagSVG() {
  const tp = EXS.swarmTopo, pos = EX_DAGPOS[tp], msgs = EX_SWARM.msgs[tp];
  const W = pos.box[0], Hh = pos.box[1];
  const lastM = EXS.swarmIdx >= 0 ? msgs[Math.min(EXS.swarmIdx, msgs.length - 1)] : null;
  let s = '<svg class="ex-svg" viewBox="0 0 ' + W + " " + Hh + '" role="img" aria-label="message flow diagram">';
  s += '<defs><marker id="exDh" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7" fill="none" stroke="currentColor" stroke-width="1.2"/></marker></defs>';
  msgs.forEach((m, i) => {
    const a = pos[m[0]], b = pos[m[1]];
    if (!a || !b) return;
    const on = i <= EXS.swarmIdx, isLast = lastM && i === Math.min(EXS.swarmIdx, msgs.length - 1);
    const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2 - 10;
    s += '<path d="M ' + a[0] + " " + a[1] + " Q " + mx + " " + my + " " + b[0] + " " + b[1] +
      '" fill="none" stroke="currentColor" stroke-width="' + (isLast ? 2.2 : on ? 1.6 : 1) +
      '" opacity="' + (on ? 1 : 0.25) + '" marker-end="url(#exDh)"><title>m' + (i + 1) + ": " +
      escHtml(m[0]) + " → " + escHtml(m[1]) + " · " + m[3] + " tok</title></path>";
  });
  Object.keys(pos).forEach((k) => {
    if (k === "box") return;
    const p = pos[k];
    const involved = lastM && (lastM[0] === k || lastM[1] === k);
    s += '<g><circle cx="' + p[0] + '" cy="' + p[1] + '" r="17" fill="var(--bg3)" stroke="' +
      (involved ? "var(--accent)" : "var(--border)") + '" stroke-width="' + (involved ? 2.5 : 1.2) + '"/>';
    s += '<text x="' + p[0] + '" y="' + (p[1] + 32) + '" text-anchor="middle">' + escHtml(k) + "</text></g>";
  });
  s += "</svg>";
  return s;
}
/* Clickable pipeline schematic with live mini-vectors at each stage. */
function exPipeSVG(t) {
  const last = t ? t.n - 1 : -1;
  const vecs = t ? [
    null,
    exAdd(t.emb[last].e, t.emb[last].p),
    t.blocks[0].postMlp[last],
    t.blocks[1].postMlp[last],
    t.hFinal
  ] : [null, null, null, null, null];
  const nodes = [["exD1", "tokens"], ["exD2", "embed"], ["exD3b0", "block 1"], ["exD3b1", "block 2"], ["exD4", "predict"]];
  const W = 660, Hh = 118, nw = 108, gap = (W - nodes.length * nw) / (nodes.length + 1);
  let s = '<svg class="ex-svg" viewBox="0 0 ' + W + " " + Hh + '" role="img" aria-label="model pipeline schematic">';
  nodes.forEach((nd, ix) => {
    const x = gap + ix * (nw + gap);
    if (ix) {
      s += '<line x1="' + (x - gap) + '" y1="44" x2="' + x + '" y2="44" stroke="currentColor" opacity="0.6" marker-end="url(#exPh)"/>';
    }
    s += '<g data-exnav="' + nd[0] + '" style="cursor:pointer"><rect x="' + x + '" y="12" width="' + nw +
      '" height="64" rx="8" fill="var(--bg3)" stroke="var(--border)"/>';
    s += '<text x="' + (x + nw / 2) + '" y="28" text-anchor="middle">' + nd[1] + "</text>";
    const v = vecs[ix];
    if (v) {
      v.forEach((d, k) => {
        s += '<rect x="' + (x + 12 + k * 22) + '" y="38" width="18" height="20" rx="3" fill="' + exDivColor(d) + '">' +
          "<title>" + d.toFixed(3) + "</title></rect>";
      });
    } else if (ix) {
      for (let k = 0; k < 4; k++) {
        s += '<rect x="' + (x + 12 + k * 22) + '" y="38" width="18" height="20" rx="3" fill="var(--bg)" stroke="var(--border)"/>';
      }
    } else {
      s += '<text x="' + (x + nw / 2) + '" y="54" text-anchor="middle">words →</text>';
    }
    s += "</g>";
  });
  s += '<defs><marker id="exPh" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7" fill="none" stroke="currentColor" stroke-width="1.2"/></marker></defs>';
  s += "</svg>";
  return s;
}
function exDrawPipe() {
  const p = el("exPipe");
  if (!p) return;
  p.innerHTML = exPipeSVG(EXS.trace);
  p.querySelectorAll("[data-exnav]").forEach((b) => b.addEventListener("click", () => {
    const d = el(b.getAttribute("data-exnav"));
    if (d) {
      d.open = true;
      if (d.scrollIntoView) { try { d.scrollIntoView({ block: "nearest" }); } catch (e) {} }
    }
  }));
}
/* Latest-token strip, shared by playground + stage 4. */
function exGenHTML() {
  return EXS.gen.map((id, i) =>
    '<span class="' + (i === EXS.gen.length - 1 && EXS.gen.length ? "nw2" : "") + '">' +
    escHtml(EX_VOCAB[id]) + "</span>").join(" ");
}
function exTopoTotals() {
  return Object.keys(EX_SWARM.msgs).map((k) => ({
    k: k, n: EX_SWARM.msgs[k].length,
    tok: EX_SWARM.msgs[k].reduce((a, m) => a + m[3], 0)
  }));
}
function exRenderSwarm(host) {
  const T = EX_SWARM;
  let h = "";
  h += '<p class="ex-note"><b>Same task, three wirings.</b> ' + escHtml(T.task) +
    " Step the messages and watch where information — and failure — can go. " +
    "Message scripts are fixed: the <i>topology</i> is what is being taught, not a model.</p>";
  h += '<div class="ex-subnav">' + T.topos.map((x) =>
    '<button class="btn sm" data-extopo="' + x[0] + '" aria-pressed="' +
    (EXS.swarmTopo === x[0] ? "true" : "false") + '">' + escHtml(x[1]) + "</button>").join("") + "</div>";
  h += '<p class="ex-note">' + escHtml(T.topos.filter((x) => x[0] === EXS.swarmTopo)[0][2]) + "</p>";
  h += '<div class="ex-ctl"><button class="btn primary" id="exSStep">Step ▸</button>' +
    '<button class="btn" id="exSPlay">Play</button>' +
    '<button class="btn" id="exSReset">Reset</button></div>';
  h += '<div class="ex-lanes" id="exSLanes" style="grid-template-columns:repeat(' +
    T.agents[EXS.swarmTopo].length + ',1fr)"></div>';
  h += '<div class="panel"><h3>Message flow</h3><div id="exSDag"></div></div>';
  h += '<div class="panel"><h3>Totals</h3><div id="exSTot" class="mono" style="font-size:12px"></div><div id="exSVote"></div><div id="exSCmp"></div></div>';
  h += exLinkRow("These wirings are catalogued as:", [["patterns", "supervisor-workers", "supervisor-workers"], ["patterns", "handoff-swarm", "handoff-swarm"], ["patterns", "debate-council", "debate-council"], ["patterns", "consensus-voting", "consensus-voting"], ["patterns", "orchestrator-workers", "orchestrator-workers"]]);
  host.innerHTML = h;
  host.querySelectorAll("[data-extopo]").forEach((b) => b.addEventListener("click", () => {
    EXS.swarmTopo = b.getAttribute("data-extopo");
    exSwarmReset();
    exRenderSwarm(host);
  }));
  el("exSStep").addEventListener("click", exSwarmStep);
  el("exSPlay").addEventListener("click", exSwarmPlay);
  el("exSReset").addEventListener("click", () => { exSwarmReset(); exSwarmDraw(); });
  exBindLinks(host);
  exSwarmDraw();
}

function exSwarmReset() {
  if (EXS.swarmTimer) { clearTimeout(EXS.swarmTimer); EXS.swarmTimer = null; }
  EXS.swarmIdx = -1;
}
function exSwarmStep() {
  const msgs = EX_SWARM.msgs[EXS.swarmTopo];
  if (EXS.swarmIdx >= msgs.length - 1) return;
  EXS.swarmIdx += 1;
  exSwarmDraw();
}
function exSwarmPlay() {
  if (EXS.swarmTimer) return;
  const msgs = EX_SWARM.msgs[EXS.swarmTopo];
  if (EXS.swarmIdx >= msgs.length - 1) return;
  exSwarmStep();
  if (EXS.swarmIdx < msgs.length - 1) {
    EXS.swarmTimer = setTimeout(() => { EXS.swarmTimer = null; exSwarmPlay(); }, 600);
  }
}
function exSwarmDraw() {
  const lanes = el("exSLanes");
  if (!lanes) return;
  const T = EX_SWARM, msgs = T.msgs[EXS.swarmTopo], names = T.agents[EXS.swarmTopo];
  const per = {};
  names.forEach((a) => { per[a] = 0; });
  lanes.innerHTML = names.map((a) => {
    const mine = msgs.map((m, i) => ({ m: m, i: i })).filter((x) => x.m[1] === a && x.i <= EXS.swarmIdx);
    mine.forEach((x) => { per[a] += x.m[3]; });
    const heard = msgs.map((m, i) => ({ m: m, i: i })).filter((x) => x.m[0] === a && x.i <= EXS.swarmIdx);
    heard.forEach((x) => { per[a] += 0; });
    return '<div class="ex-lane"><h4>' + escHtml(a) +
      '<span class="cost">' + per[a] + ' tok</span></h4>' +
      (mine.length ? mine.map((x) => '<div class="ex-msg"><div class="from">from ' +
        escHtml(x.m[0]) + " · m" + (x.i + 1) + "</div><div>" + escHtml(x.m[2]) + "</div></div>").join("") : '<div class="ex-msg pending">waiting…</div>') +
      "</div>";
  }).join("");
  const shown = msgs.slice(0, EXS.swarmIdx + 1);
  const tot = shown.reduce((a, m) => a + m[3], 0);
  el("exSTot").textContent = shown.length + " / " + msgs.length + " messages · " + tot + " tokens total";
  const dg = el("exSDag");
  if (dg) dg.innerHTML = exDagSVG();
  const cmp = el("exSCmp");
  if (cmp) {
    const rows = exTopoTotals();
    const mx = Math.max.apply(null, rows.map((r) => r.tok));
    cmp.innerHTML = '<p class="ex-note">Same task, different coordination tax (full-script totals):</p>' +
      rows.map((r) => '<div class="bar-row"><span class="lbl">' + escHtml(r.k) +
        (r.k === EXS.swarmTopo ? " ◀" : "") + "</span>" +
        '<span class="bar-track"><span class="bar-fill" style="width:' + (100 * r.tok / mx).toFixed(0) +
        '%"></span></span><span class="n">' + r.tok + " tok</span></div>").join("");
  }
  const vv = el("exSVote");
  if (EXS.swarmTopo === "deb" && EXS.swarmIdx >= msgs.length - 1) {
    vv.innerHTML = '<div class="bar-row"><span class="lbl">waitlist (B)</span>' +
      '<span class="bar-track"><span class="bar-fill" style="width:62%"></span></span>' +
      '<span class="n">0.62</span></div>' +
      '<div class="bar-row"><span class="lbl">webinar (A)</span>' +
      '<span class="bar-track"><span class="bar-fill" style="width:38%"></span></span>' +
      '<span class="n">0.38</span></div>' +
      '<p class="ex-note">Judge scores are the scenario’s script, not a live vote — ' +
      "they show <i>how</i> a council resolves disagreement (independent proposals, " +
      "one decider, audible reasons).</p>";
  } else {
    vv.innerHTML = "";
  }
}

/* ============ guided tour + deep inspector (transformer-explainer style) ============ */

function exNeighbors(id, k) {
  const scored = EX_VOCAB.map((w, j) => [exCos(EX_E[id], EX_E[j]), j])
    .sort((a, b) => b[0] - a[0]).slice(1, k + 1);
  return scored.map((x) => escHtml(EX_VOCAB[x[1]]) + " " + x[0].toFixed(2)).join(" · ");
}
/* Leader (argmax of the lens) at every stage output. */
function exLeaders(t) {
  const last = t.n - 1;
  const outs = [exAdd(t.emb[last].e, t.emb[last].p)];
  t.blocks.forEach((blk) => { outs.push(blk.hAfterAttn[last]); outs.push(blk.postMlp[last]); });
  return outs.map((h) => {
    const top = exTop(exLens(exLn(h)), 1)[0];
    return EX_VOCAB[top[1]] + " " + top[0].toFixed(2);
  });
}
const EX_TOURN = 6;
function exTourBody(i, t) {
  const ids = t.ids, last = t.n - 1;
  const lastW = EX_VOCAB[ids[last]];
  if (i === 0) return "Your prompt became <b>" + t.n + " ids</b>: " +
    ids.map((id) => escHtml(EX_VOCAB[id]) + "→#" + id).join(", ") +
    ". One row per word from here on — every table below has exactly these rows.";
  if (i === 1) return "Each id looks up 4 numbers (" + EX_DIMS.join(" · ") +
    ") plus a position vector. Before any mixing, <b>" + escHtml(lastW) +
    "</b> lives nearest to: " + exNeighbors(ids[last], 3) + ". Head 0 will read dims 0–1, head 1 dims 2–3.";
  if (i === 2) {
    const w0 = t.blocks[0].attn[0].w[last], w1 = t.blocks[0].attn[1].w[last];
    const top = (w) => w.map((v, j) => [v, j]).sort((a, b) => b[0] - a[0]).slice(0, 2)
      .map((x) => escHtml(EX_VOCAB[ids[x[1]]]) + " " + (100 * x[0]).toFixed(0) + "%").join(", ");
    return "Head 0 (who-did) leans on: " + top(w0) + ". Head 1 (where/what) leans on: " +
      top(w1) + ". Same query, different subspaces — that split is the whole point of heads.";
  }
  if (i === 3) {
    const b = t.blocks[1], g0 = b.gatePre[last][0], g1 = b.gatePre[last][1];
    return "Block 2's rules, evaluated live: u0 (noun+glue→object) pre-activation <b>" +
      g0.toFixed(2) + "</b> → writes object " + (EX_W2[0][2] * Math.max(0, g0)).toFixed(2) +
      "; u1 (verb+glue→verb) pre-activation <b>" + g1.toFixed(2) + "</b>. " +
      "GELU kills the negative one — that kill <i>is</i> the decision.";
  }
  if (i === 4) {
    const L = exLeaders(t);
    return "Lens leaderboard across depth: embed → <b>" + L[0] + "</b> → block-1 attn → <b>" +
      L[1] + "</b> → block-1 mlp → <b>" + L[2] + "</b> → block-2 attn → <b>" + L[3] +
      "</b> → block-2 mlp → <b>" + L[4] + "</b>. Refinement, not a single jump.";
  }
  const p = (tmp) => {
    const kp1 = EXS.mode === "k" ? [EXS.topk, 1] : [0, EXS.topp];
    const f = exFilterProbs(t.logits, tmp, kp1[0], kp1[1]);
    const o = exTop(t.logits.map((l, i) => f.kept.indexOf(i) >= 0 ? l / tmp : -1e9), 1)[0];
    return (100 * f.probs[o[1]]).toFixed(1) + "%";
  };
  return "Same logits, three climates: at temp 0.2 the leader takes <b>" + p(0.2) +
    "</b>, at your " + EXS.temp + " it takes <b>" + p(EXS.temp) +
    "</b>, at 1.5 only <b>" + p(1.5) + "</b>. Temperature never changes the ranking — only the courage to deviate from it.";
}
function exTourTitles(i) {
  return ["1 · Tokens", "2 · Embeddings", "3 · Attention", "4 · MLP rules", "5 · Depth", "6 · Sampling"][i];
}
function exTourTargets(i) {
  return ["exD1", "exD2", "exD3b0", "exD3b1", "exD35", "exD4"][i];
}
function exTourDraw() {
  const box = el("exTour");
  if (!box || !EXS.trace || EXS.tour < 0) { if (box) box.innerHTML = ""; return; }
  const i = EXS.tour;
  box.innerHTML = '<div class="ex-tour"><div class="ex-note">GUIDED TOUR · ' + (i + 1) + " / " + EX_TOURN + "</div>" +
    "<h4>" + exTourTitles(i) + "</h4><p>" + exTourBody(i, EXS.trace) + "</p>" +
    '<div class="ex-ctl">' +
    (i > 0 ? '<button class="btn sm" id="exTBack">◀ Back</button>' : "") +
    (i < EX_TOURN - 1 ? '<button class="btn sm primary" id="exTNext">Next ▸</button>' : "") +
    '<button class="btn sm" id="exTExit">Exit tour</button></div></div>';
  const nx = el("exTNext"), bk = el("exTBack"), xx = el("exTExit");
  if (nx) nx.addEventListener("click", () => { if (EXS.tour < EX_TOURN - 1) { EXS.tour++; exTourDraw(); } });
  if (bk) bk.addEventListener("click", () => { if (EXS.tour > 0) { EXS.tour--; exTourDraw(); } });
  if (xx) xx.addEventListener("click", () => { EXS.tour = -1; exTourDraw(); });
  const d = el(exTourTargets(i));
  if (d) {
    d.open = true;
    if (d.classList) { d.classList.add("ex-flash"); setTimeout(() => d.classList.remove("ex-flash"), 1400); }
    if (d.scrollIntoView) { try { d.scrollIntoView({ block: "nearest" }); } catch (e) {} }
  }
}
/* Score pipeline for one query position: raw dots → scaled → +recency → softmax. */
function exScorePipe(t, b, hd, i) {
  const H = t.blocks[b].xIn.map(exLn);
  const sl = (r) => [r[hd * 2], r[hd * 2 + 1]];
  const q = exMatvec(EX_WQ[hd], sl(H[i]));
  const rows = [];
  for (let j = 0; j <= i; j++) {
    const k = exMatvec(EX_WK[hd], sl(H[j]));
    const raw = q[0] * k[0] + q[1] * k[1];
    const sc = raw / Math.sqrt(2);
    const rec = EX_REC[hd] * (t.n === 1 ? 0 : j / (t.n - 1));
    rows.push([raw, sc, rec, sc + rec]);
  }
  const mx = Math.max.apply(null, rows.map((r) => r[3]));
  const ex = rows.map((r) => Math.exp(r[3] - mx));
  const sm = ex.reduce((a, c) => a + c, 0);
  const w = ex.map((e) => e / sm);
  const kl = [];
  for (let j = 0; j <= i; j++) kl.push(escHtml(EX_VOCAB[t.ids[j]]));
  let h = "<p class='ex-note'><b>Score pipeline</b>, block " + (b + 1) + " head " + hd +
    ", query <b>" + escHtml(EX_VOCAB[t.ids[i]]) + "</b> — q·K, ÷√2, +recency, softmax. " +
    "This is transformer-explainer's Figure 3 with your numbers:</p>";
  [["q·k", rows.map((r) => r[0])], ["÷√2", rows.map((r) => r[1])],
    ["+rec", rows.map((r) => r[2])], ["score", rows.map((r) => r[3])]].forEach((st) => {
    h += '<div class="ex-eq"><span class="ex-note">' + st[0] + "</span>" +
      exHeatSVG([st[1]], null, kl, { label: "score stage " + st[0], cell: 34 }) + "</div>";
  });
  h += '<div class="ex-eq"><span class="ex-note">weights</span>' +
    exHeatSVG([w], null, kl, { seq: true, pct: true, cell: 34, label: "attention weights" }) + "</div>";
  return h;
}
/* Residual stream for one position: what each sub-layer added. */
function exResidStrip(t, b, i) {
  const blk = t.blocks[b];
  const xin = blk.xIn[i];
  const att = blk.hAfterAttn[i].map((v, d) => v - xin[d]);
  const mid = blk.hAfterAttn[i];
  const wr = blk.write[i];
  const out = blk.postMlp[i];
  const vecs = [["x in", xin], ["+ attn", att], ["= mid", mid], ["+ mlp", wr], ["= out", out]];
  let h = "<p class='ex-note'><b>Residual stream</b>, block " + (b + 1) + " position <b>" +
    escHtml(EX_VOCAB[t.ids[i]]) + "</b> — the stream is only ever <i>added to</i> " +
    "(norms on the right show each write's size):</p>";
  h += exHeatSVG(vecs.map((v) => v[1].concat([exNorm(v[1])])),
    vecs.map((v) => v[0]), EX_DIMS.concat(["‖·‖"]),
    { label: "residual stream at selected position", dec: 2 });
  return h;
}
/* MLP as a flow diagram: 4 in → 8 hidden → 4 out, live values. */
function exMlpSVG(t, b, i) {
  const blk = t.blocks[b], H = exLn(blk.hAfterAttn[i]);
  const W = 320, Hh = 200, x0 = 34, x1 = 160, x2 = 286;
  const yin = (d) => 24 + d * 44, yh = (u) => 12 + u * 23.5, yo = (d) => 24 + d * 44;
  let s = '<svg class="ex-svg" viewBox="0 0 ' + W + " " + Hh + '" role="img" aria-label="MLP flow diagram">';
  for (let u = 0; u < 8; u++) {
    const g = blk.gate[i][u];
    const live = u < 2 && g > 0;
    for (let d = 0; d < 4; d++) {
      const w = EX_W1[d][u];
      if (!w) continue;
      s += '<line x1="' + x0 + '" y1="' + yin(d) + '" x2="' + x1 + '" y2="' + yh(u).toFixed(1) +
        '" stroke="currentColor" opacity="' + (live ? 0.85 : 0.12) + '" stroke-width="' + (live ? 1.8 : 1) + '"/>';
    }
    if (live) for (let d = 0; d < 4; d++) {
      const w = EX_W2[u][d];
      if (!w) continue;
      s += '<line x1="' + x1 + '" y1="' + yh(u).toFixed(1) + '" x2="' + x2 + '" y2="' + yo(d) +
        '" stroke="currentColor" opacity="0.85" stroke-width="1.8"/>';
    }
  }
  for (let d = 0; d < 4; d++) {
    s += '<circle cx="' + x0 + '" cy="' + yin(d) + '" r="9" fill="var(--bg3)" stroke="var(--border)"/>';
    s += '<text x="' + x0 + '" y="' + (yin(d) + 3) + '" text-anchor="middle">' + H[d].toFixed(1) + "</text>";
    s += '<circle cx="' + x2 + '" cy="' + yo(d) + '" r="9" fill="var(--bg3)" stroke="var(--border)"/>';
    s += '<text x="' + x2 + '" y="' + (yo(d) + 3) + '" text-anchor="middle">' + blk.write[i][d].toFixed(1) + "</text>";
  }
  for (let u = 0; u < 8; u++) {
    const g = blk.gate[i][u];
    const live = u < 2 && g > 0;
    s += '<circle cx="' + x1 + '" cy="' + yh(u).toFixed(1) + '" r="8" fill="' +
      (live ? "rgba(56,130,246,0.4)" : "var(--bg3)") + '" stroke="' + (live ? "var(--accent)" : "var(--border)") + '"/>';
    s += '<text x="' + (x1 + 12) + '" y="' + (yh(u) + 3).toFixed(1) + '">u' + u + " " + g.toFixed(1) + "</text>";
  }
  s += '<text x="' + x0 + '" y="194" text-anchor="middle">in 4</text>';
  s += '<text x="' + x1 + '" y="194" text-anchor="middle">hidden 8</text>';
  s += '<text x="' + x2 + '" y="194" text-anchor="middle">write 4</text>';
  s += "</svg>";
  s += '<div class="ex-note">Only u0/u1 carry weight (the rest are zeroed so the two rules stay ' +
    "legible); lit units fired, dim ones were GELU-killed. Edge = live weight × input.</div>";
  return s;
}
function exInspector(t) {
  const i = Math.max(0, Math.min(EXS.sel, t.n - 1));
  EXS.sel = i;
  let h = "<details class='dsec' id='exDI' open><summary><b>🔬 Inspector</b> — one token, everything</summary>";
  h += '<div class="ex-ctl"><span class="ex-note">Block</span>' +
    [0, 1].map((b) => '<button class="btn sm" data-exblk="' + b + '" aria-pressed="' + (EXS.blk === b) + '">B' + (b + 1) + "</button>").join("") +
    '<span class="ex-note">Head</span>' +
    [0, 1].map((x) => '<button class="btn sm" data-exhd="' + x + '" aria-pressed="' + (EXS.hd === x) + '">H' + x + "</button>").join("") +
    '<span class="ex-note">Token</span>' +
    t.ids.map((id, j) => '<button class="btn sm" data-exsel2="' + j + '" aria-pressed="' + (i === j) + '">' +
      escHtml(EX_VOCAB[id]) + "</button>").join("") + "</div>";
  h += exScorePipe(t, EXS.blk, EXS.hd, i);
  h += exResidStrip(t, EXS.blk, i);
  h += exMlpSVG(t, EXS.blk, i);
  h += "</details>";
  return h;
}

/* ================= shell ====================== */

function exShow(view) {
  EXS.view = view;
  if (EXS.agentTimer) { clearTimeout(EXS.agentTimer); EXS.agentTimer = null; }
  if (EXS.swarmTimer) { clearTimeout(EXS.swarmTimer); EXS.swarmTimer = null; }
  const host = el("explainMain");
  const nav = host.querySelectorAll("[data-exview]");
  nav.forEach((b) => b.setAttribute("aria-pressed", b.getAttribute("data-exview") === view ? "true" : "false"));
  const body = el("exBody");
  if (view === "llm") exRenderLLM(body);
  else if (view === "agent") { exAgentReset(); exRenderAgent(body); }
  else { exSwarmReset(); exRenderSwarm(body); }
}

function initExplain() {
  if (EXS.booted) return;
  EXS.booted = true;
  try {
    const host = el("explainMain");
    host.innerHTML = '<div class="ex-subnav" role="group" aria-label="Explainer views">' +
      '<button class="btn" data-exview="llm" aria-pressed="true">🧠 LLM — the tiny transformer</button>' +
      '<button class="btn" data-exview="agent" aria-pressed="false">🤖 Agent — the ReAct loop</button>' +
      '<button class="btn" data-exview="swarm" aria-pressed="false">🐝 Multi-agent — three topologies</button></div>' +
      '<div id="exBody"></div>';
    host.querySelectorAll("[data-exview]").forEach((b) => b.addEventListener("click", () => {
      exShow(b.getAttribute("data-exview"));
    }));
    exRenderLLM(el("exBody"));
  } catch (e) {
    if (typeof console !== "undefined") console.warn("explain init failed", e);
  }
}

tabLoaders.explain = function () { initExplain(); };