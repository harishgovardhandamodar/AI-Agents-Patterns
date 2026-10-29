// expand_report.py smoke test: builds a tiny fixture book, runs the report
// generator (no network: empty --power-base), and asserts the verdict math.
import test from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, writeFileSync, readFileSync, readdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { dirname } from "node:path";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");

function runReport(files) {
  const dir = mkdtempSync(join(tmpdir(), "expand-report-"));
  for (const [name, content] of Object.entries(files)) {
    writeFileSync(join(dir, name), content);
  }
  execFileSync("python3", [
    join(ROOT, "tools", "expand_report.py"),
    "--src", join(dir, "src.md"),
    "--dst", join(dir, "dst.md"),
    "--ckpt", join(dir, "ckpt.json"),
    "--metrics", join(dir, "m.jsonl"),
    "--model", "test-model",
    "--backend", "test",
    "--t-start", "1793260000",
    "--t-end", "1793260060",
    "--outdir", join(dir, "out"),
    "--power-base", "",
  ], { timeout: 60000 });
  const out = readdirSync(join(dir, "out")).filter((f) => f.endsWith(".md"));
  assert.equal(out.length, 1);
  return {
    md: readFileSync(join(dir, "out", out[0]), "utf8"),
    json: JSON.parse(readFileSync(join(dir, "out", out[0].replace(/\.md$/, ".json")), "utf8")),
  };
}

const SRC = "# T\n\n**Definition 1 (X).** Let $x$ be $y$.\n\n```mermaid\nflowchart LR\n A-->B\n```\n";
const DST = "# T\n\n**Definition 1 (X).** Let $x$ be $y$ with more words here to pass length checks everywhere.\n\n**Theorem 1 (Y).** If $x$ then $z$ always holds in every case whatsoever here.\n\n*Proof.* Since $x$, therefore $z$ follows by definition. Done and done and done.\n\n```mermaid\nflowchart LR\n A-->B\n```\n";
const CKPT = JSON.stringify({ 0: "x" });
const METRICS = JSON.stringify({ chunk: 1, of: 1, heading: "# T", in_chars: 10, out_chars: 200, accepted: true, attempts: [{ n: 1, wall_s: 5.0, prompt_tokens: 100, gen_tokens: 500, load_ms: 10.0, prompt_ms: 200.0, gen_ms: 4500.0, out_chars: 200 }], wall_s: 5.0, t_end: 1793260000.0 }) + "\n";

test("clean book gets a PASS verdict with matching counts", () => {
  const { md, json } = runReport({ "src.md": SRC, "dst.md": DST, "ckpt.json": CKPT, "m.jsonl": METRICS });
  assert.match(md, /^# Expansion report/m);
  assert.match(md, /\*\*\d+\.\d+x\*\*/);
  assert.match(md, /^PASS:/m);
  assert.equal(json.quality.latex_leaks, 0);
  assert.equal(json.quality.unpaired_math, 0);
  assert.equal(json.quality.mermaid_delta, 0);
  assert.equal(json.tokens.total_tokens, 600);
  assert.equal(json.power.available, false);
});

test("dropped diagram flips the verdict to NEEDS REVIEW", () => {
  const noDiagram = DST.replace(/```mermaid[\s\S]*?```\n?/, "");
  const { md, json } = runReport({ "src.md": SRC, "dst.md": noDiagram, "ckpt.json": CKPT, "m.jsonl": METRICS });
  assert.match(md, /^NEEDS REVIEW/m);
  assert.equal(json.quality.mermaid_delta, -1);
});
