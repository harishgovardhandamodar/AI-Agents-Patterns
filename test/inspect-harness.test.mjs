// Freshness + coverage gate for the Inspect AI harness.
//
// The harness (inspect_harness/playbooks/*.py + samples/*.json) is generated
// from data/*.json by tools/gen_inspect_harness.py. This suite fails when a
// catalog entry has no playbook task / sample, or when the generator output
// on disk is stale.
import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const load = (f) => JSON.parse(readFileSync(join(ROOT, f), "utf8"));
const fn = (id) => "t_" + id.replace(/[^0-9a-zA-Z_]/g, "_").replace(/^[0-9]/, "n_$&");

const patterns = load("data/patterns.json").patterns;
const scenarios = load("data/scenarios.json").scenarios;
const cascades = load("data/cascades.json").cascades;
const traces = load("data/traces.json").traces;

test("generator output is fresh (--check passes)", () => {
  const out = execFileSync("python3", ["tools/gen_inspect_harness.py", "--check"], {
    cwd: ROOT,
    encoding: "utf8",
  });
  assert.match(out, /fresh/);
});

test("every pattern has a playbook task and a sample", () => {
  const byCat = new Map();
  for (const p of patterns) {
    if (!byCat.has(p.cat)) byCat.set(p.cat, readFileSync(join(ROOT, "inspect_harness", "playbooks", `${p.cat}.py`), "utf8"));
    assert.ok(byCat.get(p.cat).includes(`def ${fn(p.id)}(`), `missing task for pattern ${p.id}`);
  }
  for (const [cat] of byCat) {
    const ids = new Set(load(`inspect_harness/samples/${cat}.json`).map((r) => r.id));
    for (const p of patterns.filter((x) => x.cat === cat)) {
      assert.ok(ids.has(p.id), `missing sample for pattern ${p.id}`);
      const rec = load(`inspect_harness/samples/${cat}.json`).find((r) => r.id === p.id);
      assert.ok(typeof rec.input === "string" && rec.input.length > 100, `thin input for ${p.id}`);
      assert.ok(typeof rec.target === "string" && rec.target.length > 10, `thin target for ${p.id}`);
      assert.equal(rec.metadata.pattern_id, p.id);
    }
  }
});

test("every scenario has a red-team task and a sample", () => {
  const src = readFileSync(join(ROOT, "inspect_harness", "playbooks", "scenarios.py"), "utf8");
  const ids = new Set(load("inspect_harness/samples/scenarios.json").map((r) => r.id));
  for (const s of scenarios) {
    assert.ok(src.includes(`def ${fn(s.id)}(`), `missing task for scenario ${s.id}`);
    assert.ok(ids.has(s.id), `missing sample for scenario ${s.id}`);
  }
});

test("every cascade has a task and a sample", () => {
  const src = readFileSync(join(ROOT, "inspect_harness", "playbooks", "cascades.py"), "utf8");
  const ids = new Set(load("inspect_harness/samples/cascades.json").map((r) => r.id));
  for (const c of cascades) {
    assert.ok(src.includes(`def ${fn(c.id)}(`), `missing task for cascade ${c.id}`);
    assert.ok(ids.has(c.id), `missing sample for cascade ${c.id}`);
  }
});

test("every trace has a golden sample; shared modules exist", () => {
  const ids = new Set(load("inspect_harness/samples/traces.json").map((r) => r.id));
  for (const t of traces) assert.ok(ids.has(t.id), `missing golden sample for trace ${t.id}`);
  for (const f of [
    "inspect_harness/__init__.py",
    "inspect_harness/requirements.txt",
    "inspect_harness/README.md",
    "inspect_harness/common/dataset.py",
    "inspect_harness/common/solvers.py",
    "inspect_harness/common/scorers.py",
    "inspect_harness/playbooks/golden.py",
  ]) {
    assert.ok(existsSync(join(ROOT, f)), `missing ${f}`);
  }
});
