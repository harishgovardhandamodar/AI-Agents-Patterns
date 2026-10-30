# Operator Field Notes — Experiments and Observations

Personal experiments and observations from the operator feed the generation pipeline as a standing input: they calibrate the threat model, correct the harness, and record what the instruments cannot. Entries below are of two kinds. *Session-measured* entries state what this solution's runs actually showed, with the numbers from the reports. *Open* entries are blank templates for the operator's bench observations — fill them, don't invent them. An entry without a date and a checkable outcome is a diary, not an input.

## How an Entry Becomes Pipeline Input

```mermaid
flowchart LR
    E[Experiment / observation<br/>dated + checkable] --> R{Reproduces?}
    R -->|yes| P[Pipeline change<br/>harness, policy, or battery]
    R -->|no, one-off| N[Noted + watched]
    R -->|no, refuted| X[Recorded as refuted]
```
<!-- fig: From bench observation to pipeline change -->

## Entry Template (copy for new observations)

Date, setup (model, backend, versions), what was tried, what was measured, outcome (confirmed, refuted, or watched), and the pipeline change it caused, if any. One entry per finding; link the report, log, or commit that backs it.

## Session-Measured Entries

### Solo beats contended parallel (2026-10-29/30, expansion runs)

Four-way parallel expansion averaged 210–260 seconds per chunk under contention; the same model solo sustained about 60 seconds per chunk at 91–93 tokens per second. Total for 204 small-book chunks: roughly 13 hours contended versus 3.5 hours solo. Pipeline consequence: the server runs one expansion at a time and refuses to stack jobs.

### Markdown mangles TeX (2026-10-30, renderer debugging)

Python-Markdown rewrote math before MathJax saw it: `\{` became `{` (breaking every `\left\{`), `_sub_` subscripts became `<em>` tags, and the edition header's `($/$$)` opened a bogus display-math span that swallowed content. Pipeline consequence: math spans are shielded from Markdown and the renderer fails loud on per-equation errors.

### Currency escape must be narrow (2026-10-30, renderer debugging)

Escaping every `$` before a digit destroyed legitimate digit-opening math (`$0.03$`, `$50 \times 2.5 = 125$`) and shifted MathJax pairing for whole paragraphs. Pipeline consequence: only unambiguous currency (thousands-grouped, `k`-suffix) is escaped — the same definition the QA gate uses.

### Ship the browser the host can run (2026-10-29, container debugging)

The browser downloader fetched x86-64 Chrome on this ARM host and crashed; Playwright's native ARM64 Chromium launches cleanly. Pipeline consequence: the image drives Playwright's Chromium, with container-safe flags and a set `HOME`.

### Never overwrite shipped books (operator requirement, standing)

Rebuilds and expansions write to timestamped run directories; per-job outputs are recorded and shipped files stay byte-identical. Verified by checksum on a live rebuild. Pipeline consequence: dated runs plus the Collections inventory.

### Volume versus fidelity (2026-10-28/29, bake-off)

Model expansion out-writes hand authoring roughly 4–5x on prose and 3x on formal blocks, but drops or invents mermaid diagrams and leaks latex (12–21 markers per book pre-cleaning, machine-fixed). Pipeline consequence: hand-authored canon stays canonical; model output ships as dated, reported, reviewed runs — never silently.

### Model selection notes (operator decisions, standing)

Paraphrase-only expanders and small-model attempts (including degenerate 28-character outputs) were rejected after measured trials; `qwen3.8:latest` on axiom is the expansion default because it sustains the annotate-first contract. Pipeline consequence: model and prompt version are recorded in every checkpoint and report.

## Open Entries (operator to complete)

*Use the template above. Suggested bench topics: jailbreak variants per model version that the battery missed; a tool grant that proved wider than its task; a canary that fired (or should have); a recovery drill time; a vendor behavior change; a prompt edit that moved a security property.*
