// Expander report/PDF viewer wiring: a finished job with a report renders
// the View-report + JSON + Open-PDF controls and the in-app report viewer
// loads the markdown through the shared renderer.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import vm from "node:vm";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");

function loadExpand() {
  const els = {};
  const ctx = vm.createContext({
    console,
    document: {
      readyState: "complete",
      addEventListener: () => {},
      getElementById: (id) => els[id] || null,
    },
    setInterval: () => 0,
    clearInterval: () => {},
    fetch: () => Promise.reject(new Error("no network in test")),
    showNotif: () => {},
    escHtml: (s) => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;"),
    booksFmtSize: (n) => String(n),
    booksFmtTime: () => "t",
    dataArgs: (x) => JSON.stringify([x]),
    mdRender: (md) => "<rendered>" + md.slice(0, 20) + "</rendered>",
  });
  ctx.el = (id) => ctx.document.getElementById(id);
  vm.runInContext(readFileSync(join(ROOT, "js/expand.js"), "utf8"), ctx);
  return { ctx, els };
}

test("finished job with report shows viewer, JSON and PDF controls", () => {
  const { ctx, els } = loadExpand();
  els.expander = { innerHTML: "" };
  vm.runInContext(`
    expandState.status = { books: { rogue: {
      pdf: "Books/Humanized/ROGUE-AGENTS.pdf",
      pdf_out: { exists: true }, output: { exists: true } } },
      default_model: "m" };
    expandState.job = { id: "j1", state: "done", steps: [], log: [],
      params: { source: "rogue", model: "m", backend: "axiom" },
      report: { md: "Books/Humanized/.reports/EXPAND-X.md",
                json: "Books/Humanized/.reports/EXPAND-X.json" } };
    renderExpander();
  `, ctx);
  const html = els.expander.innerHTML;
  assert.match(html, /data-act="expandReportView"/);
  assert.match(html, /EXPAND-X\.json/);
  assert.match(html, /ROGUE-AGENTS\.pdf/);
});

test("job without a report shows no viewer button", () => {
  const { ctx, els } = loadExpand();
  els.expander = { innerHTML: "" };
  vm.runInContext(`
    expandState.status = { books: {}, default_model: "m" };
    expandState.job = { id: "j2", state: "running", steps: [], log: [],
      params: { source: "rogue", model: "m", backend: "axiom" } };
    renderExpander();
  `, ctx);
  assert.doesNotMatch(els.expander.innerHTML, /expandReportView/);
});
