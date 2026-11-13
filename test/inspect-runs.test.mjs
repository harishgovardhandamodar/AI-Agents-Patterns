// Inspect Runs dashboard gate: the imported-log dataset schema, its links
// back into the catalog, and the tab wiring that presents it.
//
// Zero catalog/network dependencies: data/inspect_runs.json ships as an
// empty manifest (runs: []) until the operator imports real .eval logs with
// tools/inspect_log_import.py, so every assertion here must pass both empty
// and populated.
import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const read = (f) => readFileSync(join(ROOT, f), "utf8");
const load = (f) => JSON.parse(read(f));

const runsDoc = load("data/inspect_runs.json");
const patterns = load("data/patterns.json").patterns;
const scenarios = load("data/scenarios.json").scenarios;
const traces = load("data/traces.json").traces;
const cascades = load("data/cascades.json").cascades;
const catalogIds = new Set([
  ...patterns.map((p) => p.id),
  ...scenarios.map((s) => s.id),
  ...traces.map((t) => t.id),
  ...cascades.map((c) => c.id),
]);

test("inspect_runs.json is a versioned run list", () => {
  assert.equal(runsDoc.version, 1);
  assert.ok(Array.isArray(runsDoc.runs), "runs must be an array");
});

test("every imported run and sample keeps the dashboard fields", () => {
  const RUN_FIELDS = ["id", "task", "model", "created", "status", "metrics", "samples", "total_samples"];
  const SAMPLE_FIELDS = ["id", "verdict", "scores", "input", "target", "output",
    "messages", "events", "usage", "metadata"];
  for (const r of runsDoc.runs) {
    for (const f of RUN_FIELDS) assert.ok(r[f] !== undefined, `run ${r.id} missing ${f}`);
    assert.ok(typeof r.metrics === "object" && r.metrics !== null, `run ${r.id}: metrics must be an object`);
    for (const [sc, ms] of Object.entries(r.metrics)) {
      for (const [k, v] of Object.entries(ms)) {
        assert.ok(typeof v === "number", `run ${r.id} scorer ${sc} metric ${k} must be numeric`);
      }
    }
    assert.equal(r.total_samples, r.samples.length, `run ${r.id}: total_samples disagrees`);
    for (const s of r.samples) {
      for (const f of SAMPLE_FIELDS) assert.ok(s[f] !== undefined, `sample ${s.id} missing ${f}`);
      assert.ok(typeof s.verdict === "string" && s.verdict.length, `sample ${s.id}: verdict must be a string`);
      assert.ok(Array.isArray(s.messages) && Array.isArray(s.events), `sample ${s.id}: transcript must be arrays`);
      for (const m of s.messages) {
        assert.ok(typeof m.role === "string" && typeof m.text === "string", `sample ${s.id}: bad message`);
      }
      assert.ok(typeof s.metadata === "object" && s.metadata !== null, `sample ${s.id}: metadata must be an object`);
    }
  }
});

test("sample ids resolve to catalog entries", () => {
  for (const r of runsDoc.runs) {
    for (const s of r.samples) {
      assert.ok(catalogIds.has(s.id), `sample ${s.id} matches no pattern/scenario/cascade/trace`);
    }
  }
});

test("inspect tab is wired into the shell", () => {
  const html = read("index.html");
  assert.ok(html.includes('id="inspectPane"'), "index.html needs the inspect pane");
  assert.ok(html.includes('<script src="js/inspect.js">'), "index.html must load js/inspect.js");
  const app = read("js/app.js");
  assert.ok(app.includes('"inspect"'), "TAB_GROUPS must list the inspect tab");
  assert.ok(app.includes("inspect:"), "SUBTAB_LABELS needs an inspect label");
  assert.ok(app.includes("initInspect"), "loadAll must register initInspect");
  assert.ok(app.includes("data/inspect_runs.json"), "boot must fetch the runs dataset");
  assert.ok(read("js/shortcuts.js").includes('"inspect"'), "SK_TABS must include inspect");
  assert.ok(read("js/palette.js").includes('"inspect"'), "PAL_TABS must include inspect");
  assert.ok(read("js/inspect.js").includes("tabLoaders.inspect"), "js/inspect.js must register its loader");
  const sw = read("sw.js");
  assert.ok(sw.includes('"js/inspect.js"'), "sw.js must precache js/inspect.js");
  assert.ok(sw.includes('"data/inspect_runs.json"'), "sw.js must precache data/inspect_runs.json");
});

test("importer CLI works without the inspect_ai dependency", () => {
  const out = execFileSync("python3", ["tools/inspect_log_import.py", "--help"], {
    cwd: ROOT,
    encoding: "utf8",
  });
  assert.match(out, /eval log/);
});
