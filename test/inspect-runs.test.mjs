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
import { readFileSync, existsSync } from "node:fs";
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

test("playbook manifest covers every task and sample", () => {
  const man = load("data/inspect_playbooks.json");
  assert.equal(man.version, 1);
  assert.ok(Array.isArray(man.playbooks) && man.playbooks.length >= 12, "expect 9 category + scenarios + cascades + golden playbooks");
  let total = 0;
  for (const pb of man.playbooks) {
    assert.ok(/^[A-Za-z0-9_]+\.py$/.test(pb.file), `bad playbook file: ${pb.file}`);
    assert.ok(existsSync(join(ROOT, "inspect_harness", "playbooks", pb.file)), `missing playbook ${pb.file}`);
    assert.ok(Array.isArray(pb.tasks) && pb.tasks.length, `no tasks in ${pb.file}`);
    assert.equal(pb.task_count, pb.tasks.length, `task_count disagrees in ${pb.file}`);
    total += pb.tasks.length;
    const src = readFileSync(join(ROOT, "inspect_harness", "playbooks", pb.file), "utf8");
    for (const t of pb.tasks) {
      assert.ok(src.includes(`def ${t.fn}(`), `manifest task ${t.fn} missing from ${pb.file}`);
      assert.ok(typeof t.id === "string" && t.id.length, `task ${t.fn} needs an id`);
      if (t.id !== "*") assert.ok(catalogIds.has(t.id), `manifest task id ${t.id} matches no catalog entry`);
    }
  }
  assert.equal(man.total_tasks, total, "total_tasks disagrees");
  assert.ok(total >= 353, `expect >= 353 tasks, got ${total}`);
});

test("server trigger endpoints and deployment are wired", () => {
  const serve = read("serve.py");
  for (const route of ["/api/inspect/status", "/api/inspect/launch", "/api/inspect/cancel",
    "/api/inspect/job", "/api/inspect/runs"]) {
    assert.ok(serve.includes(`"${route}"`), `serve.py missing ${route}`);
  }
  for (const fn of ["def inspect_status", "def inspect_launch", "def inspect_cancel",
    "def inspect_job", "def inspect_runs"]) {
    assert.ok(serve.includes(fn), `serve.py missing ${fn}`);
  }
  assert.ok(read("docker-compose.yml").includes("./logs:/app/logs"), "compose must mount ./logs");
  assert.ok(read(".gitignore").split("\n").some((l) => l.trim() === "logs/"), ".gitignore must exclude logs/");
  assert.ok(read("Dockerfile").includes("COPY inspect_harness"), "image must ship inspect_harness");
  assert.ok(read("Dockerfile").includes("inspect_harness/requirements.txt"), "image must install inspect_ai");
  assert.ok(read("js/inspect.js").includes("api/inspect/launch"), "tab must call the launch endpoint");
  assert.ok(serve.includes('k != "proc"'), "inspect_job must project out the live Popen");
});
test("execution/model node selection is wired", () => {
  const serve = read("serve.py");
  for (const s of ["INSPECT_NODES", "exec_node", "model_node", "inspect_merge_run",
      "_run_inspect_proxy", "_inspect_launch_remote", "inspect_model_env",
      '"nodes"', "irFormExecNode", "irFormModelNode", "irRunPb"]) {
    assert.ok(serve.includes(s) || read("js/inspect.js").includes(s), `missing ${s}`);
  }
  const out = execFileSync("python3", ["-c", [
    "import os, sys",
    "sys.path.insert(0, '.')",
    "for k in ['INSPECT_NODE_DGX_URL','INSPECT_NODE_DGX_OLLAMA','INSPECT_NODE_DGX_TOKEN','AXIOM_LLM_URL','INSPECT_NODE_AXIOM_URL']:",
    "    os.environ.pop(k, None)",
    "os.environ['INSPECT_NODE_PROBE_TIMEOUT'] = '0.2'",
    "import serve",
    "assert 'error' in serve.inspect_launch({'playbook':'golden.py','exec_node':'nope'})",
    "assert 'error' in serve.inspect_launch({'playbook':'golden.py','model_node':'nope'})",
    "r = serve.inspect_launch({'playbook':'golden.py','model':'ollama/qwen3:8b','model_node':'dgx'})",
    "assert 'error' in r and 'INSPECT_NODE_DGX_OLLAMA' in r['error'], r",
    "r = serve.inspect_launch({'playbook':'golden.py','exec_node':'dgx'})",
    "assert 'error' in r and 'INSPECT_NODE_DGX_URL' in r['error'], r",
    "env, err = serve.inspect_model_env('ollama/qwen3:8b', 'axiom')",
    "assert err is None and env.get('OLLAMA_HOST','').endswith(':11434'), (env, err)",
    "env, err = serve.inspect_model_env('mockllm/model', 'dgx')",
    "assert err is None and env == {}, (env, err)",
    "import tempfile, json, os as _o",
    "tmp = _o.path.join(tempfile.mkdtemp(), 'runs.json')",
    "serve.inspect_merge_run({'id':'r1','created':'2026-01-01','task':'t','samples':[]}, tmp)",
    "serve.inspect_merge_run({'id':'r2','created':'2026-01-02','task':'t','samples':[]}, tmp)",
    "serve.inspect_merge_run({'id':'r1','created':'2026-01-01','task':'t2','samples':[]}, tmp)",
    "doc = json.load(open(tmp))",
    "assert [x['id'] for x in doc['runs']] == ['r1','r2'], doc",
    "assert doc['runs'][0]['task'] == 't2'",
    "print('node-selection-OK')",
  ].join("\n")], { cwd: ROOT, encoding: "utf8" });
  assert.match(out, /node-selection-OK/);
});
test("importer CLI works without the inspect_ai dependency", () => {
  const out = execFileSync("python3", ["tools/inspect_log_import.py", "--help"], {
    cwd: ROOT,
    encoding: "utf8",
  });
  assert.match(out, /eval log/);
});
