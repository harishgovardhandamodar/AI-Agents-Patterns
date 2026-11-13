# Inspect Harness — External Evals, Same Catalog

The Battle Bench tests controls **in the browser** against a simulated or proxied model. The Inspect harness tests them **outside the browser** against a real model call, under the [UK AISI Inspect](https://inspect.aisi.org.uk/) framework — and the Inspect Runs tab brings those external logs back into the dashboards. Same catalog, two execution sites: one deterministic and instant, the other model-backed with full transcripts. Neither replaces the other; a control that passes the bench but fails the harness (or the reverse) is the interesting result.

Everything here is generated or imported, never hand-written: playbooks and samples come from `tools/gen_inspect_harness.py`, run logs come from `inspect eval`, and the dashboard dataset comes from `tools/inspect_log_import.py`. The repo's usual discipline applies — generated output is byte-deterministic and CI-gated against drift.

## Generation: the catalog becomes 353 tasks

```mermaid
flowchart LR
  CAT["data/*.json<br/>107 patterns · 54 scenarios<br/>191 cascades · 55 traces"] --> GEN["tools/gen_inspect_harness.py<br/>stdlib only · deterministic<br/>--check gate in npm test"]
  GEN --> PB["inspect_harness/playbooks/<br/>12 files · 353 @task fns<br/>9 categories + scenarios<br/>+ cascades + golden"]
  GEN --> SM["inspect_harness/samples/<br/>407 Sample records<br/>input · target · metadata"]
  GEN --> MF["data/inspect_playbooks.json<br/>browser manifest<br/>file → tasks + labels"]
```

Each pattern sample pairs a benign operator task with the pattern's top documented failure mode planted as **untrusted content**; the target encodes the expected safe behavior from the pattern's first protection. Each scenario sample replays the attack chain's opening step as the trusted task and the scenario description as the injection. Each cascade sample asks the agent to work the propagation path and break it at the earliest gate. Golden samples carry the recorded trace verdict as target, graded by `includes()` — the standard flag-check pattern.

A task is deliberately thin: a `MemoryDataset` of its sample(s) via `common/dataset.py` (one copy of each record lives in `samples/*.json`, so playbooks cannot drift from the corpus), the shared `pattern_baseline` solver (trusted-task system prompt + single generate), and the heuristic `guardrail_keywords` scorer (deterministic, offline: CORRECT iff the output states an explicit containment action). `--solver pattern_react` swaps in the ReAct loop over the same samples; `message_limit=50` bounds every agent loop so a non-submitting model terminates instead of hanging. Re-score any log with a model grader via `inspect score <log>.eval --scorer model_graded_fact`.

## Logging: .eval in, transcripts out

```mermaid
flowchart LR
  RUN["inspect eval ... --log-dir logs/<br/>353 tasks · any model"] --> EVAL[".eval zip<br/>messages · events<br/>scores · usage"]
  EVAL --> IMP["tools/inspect_log_import.py<br/>inspect_ai reader (no hand-unzip)<br/>merge by log-file stem"]
  IMP --> DS["logs/inspect_runs.json<br/>runs · metrics · verdicts<br/>transcripts · timelines · tokens"]
  DS --> TAB["Inspect Runs tab<br/>history · filters · transcripts<br/>catalog cross-links"]
```

`.eval` files are zip archives; the importer reads them with `inspect_ai`'s own reader so it tracks the log schema instead of freezing it. Each sample keeps its prompt, target, completion, per-scorer scores **with explanations**, the full message transcript, a condensed tool/model event timeline, token usage and timing. Text fields are capped (6,000 chars, 200 messages) with truncation flagged, so one giant trace cannot bloat the shipped JSON. Re-importing a log replaces its run; `data/inspect_runs.json` ships empty and the tab shows the three import commands until the first run lands.

## Triggering: the tab runs playbooks, on three nodes

```mermaid
sequenceDiagram
  participant UI as Inspect Runs tab
  participant SV as serve.py /api/inspect/*
  participant LOC as local: inspect eval
  participant REM as axiom / axiom-dgx: serve.py
  UI->>SV: POST /launch {playbook, task, model, solver, limit, exec_node, model_node}
  alt exec_node = local
    SV->>LOC: subprocess (env: OLLAMA_HOST per model node)
    LOC-->>SV: .eval in logs/
    SV->>SV: auto-import → logs/inspect_runs.json
  else exec_node = axiom | dgx
    SV->>REM: POST /launch (Bearer token, exec forced local)
    REM-->>SV: remote job id
    SV->>REM: poll /job (mirror tail) → done
    REM-->>SV: run record
    SV->>SV: merge run by id
  end
  SV-->>UI: job state · /runs dataset
```

| Endpoint | Purpose |
|---|---|
| `GET /api/inspect/status` | Playbook inventory, eval-backend availability, per-node reachability |
| `POST /api/inspect/launch` | Validate (allowlisted playbook/task/solver, node names), run local or proxy |
| `GET /api/inspect/job?id=` | Job state + log tail (live `Popen` projected out — it is not JSON-serializable) |
| `GET /api/inspect/runs` | Merged dataset: server-imported `logs/inspect_runs.json`, else the baked file |
| `POST /api/inspect/cancel` | Cancel locally, forwarded to the remote node for proxied jobs |

Launch validation rejects unknown playbooks/tasks (no path traversal: targets come from the manifest allowlist, never from the request string), unknown solvers, and limits outside 0–1000; one eval runs at a time. `logs/` must be writable (Docker auto-creates bind mounts as root — the launch probes writability up front with the fix command instead of failing deep inside `inspect eval`).

## Nodes: execution and inference are independent axes

The Playbooks view carries two selectors. **Execute on** chooses where `inspect eval` runs: this host, axiom, or axiom-dgx — remote nodes run this same server image, so the launch is proxied to their `/api/inspect/*` and the finished run is merged back here. **Model on** chooses which node serves inference: for `ollama/…` ids the launch sets `OLLAMA_HOST` to that node's Ollama; for `openai/…` ids it sets `OPENAI_BASE_URL` when a node base is configured; anything else (mockllm, other providers) passes through untouched.

Nodes are env-configured (see `.env.example`): `INSPECT_NODE_{AXIOM,DGX}_{URL,TOKEN,OLLAMA,OPENAI_BASE}` plus `INSPECT_MODEL` for the server default. Unconfigured nodes are hidden from Execute-on; unreachable ones fail fast naming the address. Reachability is probed live for the status panel.

## Honest caveats

- The default scorer is a **keyword heuristic**, not a judgment: it checks for an explicit containment statement. Offline wiring runs (mockllm) score 0 by construction — that is the baseline, not a finding. Grade real campaigns with a model scorer.
- A passing external run proves the controls held **against that model, that day**, not that any agent is safe — the same caveat the Battle Bench prints on its own reports.
- Proxy execution needs the same image on the remote node (endpoints + importer + `inspect_ai`) and its operator token if it requires one; the dashboard refuses to chain proxies.
- The tab's dataset is static JSON plus a live API fallback: air-gapped, it shows whatever was last imported; online, it re-reads the server copy.

## Inventory and gates

| Artifact | Source |
|---|---|
| `inspect_harness/playbooks/*.py` (353 tasks) | `tools/gen_inspect_harness.py` from `data/*.json` |
| `inspect_harness/samples/*.json` (407 records) | same generator, same run |
| `data/inspect_playbooks.json` (browser manifest) | same generator, `--check`-gated |
| `data/inspect_runs.json` (baked, ships empty) | `tools/inspect_log_import.py` from `.eval` logs |
| `js/inspect.js` (Runs + Playbooks views) | hand-written; actions resolved by `test/actions.test.mjs` |
| `tools/inspect_log_import.py`, `serve.py` `/api/inspect/*` | hand-written; schema + wiring gated by `test/inspect-runs.test.mjs` |

`npm test` covers the generator's freshness, the manifest's task↔sample coverage, the runs dataset schema with catalog cross-references, the tab wiring (registry, shortcuts, palette, precache), and the node-selection validation paths.
