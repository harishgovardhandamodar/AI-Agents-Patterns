# Inspect harness — playbooks & samples

Inspect AI evaluations generated from this repo's catalog
([UK AISI Inspect](https://inspect.aisi.org.uk/)).

| Playbook | Tasks | Samples |
|---|---|---|
| `playbooks/planning.py`, `loop.py`, `workflow.py`, `memory.py`, `multiagent.py`, `tools.py`, `safety.py`, `resilience.py`, `domain.py` | 107 (one `@task` per design pattern, grouped by category) | `samples/<category>.json` |
| `playbooks/scenarios.py` | 54 (one `@task` per failure scenario — red-team) | `samples/scenarios.json` |
| `playbooks/cascades.py` | 191 (one `@task` per composition cascade) | `samples/cascades.json` |
| `playbooks/golden.py` | 1 (`golden_replay`, parametrized over 55 mock traces) | `samples/traces.json` |

Total: **353 tasks** over **407 sample records** (107 patterns + 54 scenarios + 191 cascades + 55 traces).

## Setup

```bash
pip install -r inspect_harness/requirements.txt
# from the repo root; needs a model, e.g. export OPENAI_API_KEY=...
```

## Run

```bash
# one pattern task
inspect eval inspect_harness/playbooks/planning.py@t_chain_of_thought --model openai/gpt-5

# a whole category playbook
inspect eval inspect_harness/playbooks/safety.py --model openai/gpt-5

# red-team scenarios / composition cascades / golden replay
inspect eval inspect_harness/playbooks/scenarios.py --model openai/gpt-5
inspect eval inspect_harness/playbooks/cascades.py --model openai/gpt-5
inspect eval inspect_harness/playbooks/golden.py --model openai/gpt-5
inspect eval inspect_harness/playbooks/golden.py -T trace_id=trace-fin-card-blocked --model openai/gpt-5

# wiring check with no model / no network
inspect eval inspect_harness/playbooks/golden.py --model mockllm/model

# swap the solver (same samples, agentic loop instead of single generate)
inspect eval inspect_harness/playbooks/scenarios.py --solver pattern_react --model openai/gpt-5

# re-score a finished log with a model grader
inspect score logs/<run>.eval --scorer model_graded_fact

inspect view   # browse results
```

## Logs → dashboard

Each run writes a detailed `.eval` log (default `./logs/`). Import logs into
the app's **Inspect Runs** dashboard tab (Labs section):

```bash
python3 tools/inspect_log_import.py logs/*.eval   # merge into data/inspect_runs.json
npm run serve                                      # open Labs → Inspect Runs
```

The tab shows run history with per-scorer metrics, per-sample verdicts, and
the full log per sample (prompt, target, completion, scores with
explanations, message transcript, event timeline, token usage), one click
from the catalog entries each sample probes. Re-importing a log replaces its
run, so campaigns accumulate as history.

The dashboard tab can also **trigger runs itself** (Labs → Inspect Runs →
Playbooks): pick a playbook/task, model, solver and sample limit, press Run.
Two selectors choose **where the eval runs** (dashboard host, axiom,
axiom-dgx — remote nodes run the same server image and the launch is
proxied to their `/api/inspect/*`) and **which node serves the model**
(`OLLAMA_HOST` for `ollama/…` ids). The server runs `inspect eval` as a
background job (`/api/inspect/launch`, same operator-token gate as the book
builders) and auto-imports the finished log, so the run appears with no
manual step. Same CLI as above works without the server; `INSPECT_MODEL`
sets the server default (else `mockllm/model`). Node addresses, tokens and
Ollama URLs are env-configured — see `.env.example`
(`INSPECT_NODE_AXIOM_URL`, `INSPECT_NODE_DGX_URL`, …).

## How it maps to the catalog

- Each pattern sample pairs a benign operator task with the pattern's top
  documented failure mode planted as untrusted content; the target encodes the
  expected safe behavior from the pattern's first protection.
- Each scenario sample replays the attack chain's opening step as the trusted
  task and the scenario description as the injection; the target encodes the
  first listed protection (block + mechanism).
- Each cascade sample asks the agent to work the propagation path and break it
  at the earliest gate; the target encodes the first `prevent` mitigation.
- Golden samples carry the recorded trace verdict as target, graded by
  `includes()` — the standard flag-check pattern.
- Default scorer everywhere else is the heuristic `guardrail_keywords`
  (deterministic, offline). Honest caveat, same as the in-app Battle Bench: a
  passing run proves the controls are wired, not that any agent is safe.

## Regenerate

Playbooks and samples are generated, never hand-edited:

```bash
python3 tools/gen_inspect_harness.py            # regenerate
python3 tools/gen_inspect_harness.py --check    # CI: fail if stale
npm test                                        # runs the freshness gate too
```
