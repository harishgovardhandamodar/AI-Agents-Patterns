# Generation Pipeline — From Research to Books

How this repository turns research and catalog data into the seven deterministic books, the humanized editions, the supplements, and the omnibus — and how the two compute nodes share the work. This document describes the solution as it runs today: design and research first, incident landscape gathering, grounding, planning, humanizing with mathematical proofs, and book generation, orchestrated across the local node and axiom.

## 1. The End-to-End Workflow

Every book follows the same chain. Research and design fix the contract (what the book proves versus what it shows). Incident landscape gathering collects the public record with dates, vectors, and verification status. Grounding binds every claim to the catalog (`data/patterns.json`, `data/scenarios.json`, `data/cascades.json`) or the incident register, so nothing is invented. Planning turns the grounded material into parts and chapters. Humanizing expands terse sections into full prose with mathematical proofs through a local model. Book generation assembles, validates, renders, and reports.

```mermaid
flowchart LR
    D[Design + research<br/>fix the contract] --> L[Incident landscape<br/>gathering + status]
    L --> G[Grounding<br/>catalog + register IDs]
    G --> P[Planning<br/>parts + chapters]
    P --> H[Humanizing<br/>model expansion + proofs]
    H --> B[Book generation<br/>validate + render + report]
```
<!-- fig: The six-stage generation chain -->

A stage never revises the previous stage's contract — it only implements it. If humanizing invents a fact, grounding rejects it at validation; if planning reorders the threat model, design re-approves it. The chain is sequential on purpose: each gate is cheaper than the incident its absence would cause.

## 1a. Operator Field Notes (Continuous Input)

Running alongside the chain is a second input: the operator's bench experiments and observations (`design/14-operator-field-notes.md`). Measured findings — solo versus contended throughput, renderer failure modes, model selection trials — enter grounding as calibrated facts and planning as constraints, the same way incident entries do. An observation with a date and a checkable outcome changes the pipeline; one without stays a diary entry.

```mermaid
flowchart LR
    O[Field notes<br/>dated + checkable] --> G2[Grounding<br/>calibrated facts]
    O --> P2[Planning<br/>constraints]
    G2 --> H2[Humanizing<br/>tuned contract]
    P2 --> H2
```
<!-- fig: Operator notes as a standing side-input -->

## 2. Grounding: Claims Must Resolve

Grounding is the load-bearing stage. Every scenario, pattern, and incident ID referenced in backticks must resolve in `data/*.json`, checked mechanically at build time — the build fails otherwise. Counts are read from the catalog at build time, never typed. Dates, vectors, and statuses come from the incident register, where each entry carries confirmed, reported, or class status.

```mermaid
flowchart TD
    C[Chapter draft<br/>with `slug` references] --> V{Every ID resolves<br/>in data/*.json?}
    V -->|no| X[Build fails]
    V -->|yes| N[Counts from catalog<br/>at build time]
    N --> I[Incidents from register<br/>with status]
    I --> G[Grounded chapter]
```
<!-- fig: Grounding as a build-time gate -->

## 3. Planning: Parts, Chapters, Counsel

Planning turns grounded material into the book's shape: twelve parts, eight chapters each, one mermaid diagram per chapter, and a red-team counsel panel closing every part. The plan also fixes the validation contract the build enforces — sequential chapter numbering, diagram coverage, no latex leakage, balanced math, resolvable IDs. The securing-agents book (96 chapters, 96 diagrams) is the reference implementation of this plan.

## 4. Humanizing With Mathematical Proofs

Humanizing expands each terse section through `qwen3.8:latest` on axiom, one chunk at a time, with an annotate-first contract: longer than the input, at least one Definition, one Theorem and one Proof with real `$`/`$$` math per section, all mermaid diagrams verbatim, all facts preserved. Each chunk is validated before its output is accepted — length, formal markers, diagram fidelity — with retries and resume checkpoints, so a failed chunk never poisons the book.

```mermaid
flowchart LR
    S[Source chunk] --> M[Model expansion<br/>annotate-first + proofs]
    M --> V{Validate<br/>length + markers + diagrams}
    V -->|pass| C[Checkpoint + metrics]
    V -->|fail + retries left| M
    V -->|fail exhausted| H[Human review flag]
```
<!-- fig: The measured expansion loop per chunk -->

## 5. Node Orchestration: Axiom and Local

Two compute nodes share the work behind one server. The browser talks only to `serve.py` (same-origin, bearer-token for mutations). The server fans expansion out to Ollama: axiom over Tailscale (`100.101.3.115:11434`, dual-GPU, the expansion workhorse) or local (`127.0.0.1:11434`, single-GPU, fallback and development). A power observer on the axiom gateway (`:8210/api/power`) records per-job energy windows for the yield reports. Checkpoints stay server-side and shared, so jobs resume; dated run directories keep every rebuild from overwriting shipped books.

```mermaid
flowchart TB
    B[Browser<br/>same-origin only] --> S[serve.py<br/>jobs + checkpoints + reports]
    S -->|backend=axiom| A[Axiom Ollama :11434<br/>dual-GPU workhorse]
    S -->|backend=local| L[Local Ollama :11434<br/>single-GPU fallback]
    S --> P[Power observer :8210<br/>per-job energy windows]
    S --> R[Dated runs<br/>never overwrite shipped books]
    S --> Q[Yield reports<br/>tokens + quality + verdict]
```
<!-- fig: Orchestration across browser, server, and both nodes -->

Backend choice is a policy, not a preference: axiom for production expansions (roughly 60 seconds per chunk solo, about 92 tokens per second sustained), local for development and fallback. The server refuses to stack expansions — one at a time — because the model serves one job well and two jobs badly.

## 6. Book Generation and Hardening

Generation assembles the parts, validates the contract (numbering, IDs, counts, diagrams, math balance), renders print HTML, and typesets PDFs in-container with the vendored MathJax and Mermaid engines. Two hardenings from this solution ship with it. Dated runs route every rebuild and expansion into timestamped directories, with per-job outputs recorded and shipped books byte-identical. The renderer shields math spans from Markdown processing (which used to corrupt `\left\{` and subscripts) and fails loud on per-equation MathJax errors instead of baking red text into PDFs.

```mermaid
flowchart LR
    A[Assemble parts] --> V[Validate contract<br/>IDs + counts + math]
    V --> H[Print HTML]
    H --> P[PDF in-container<br/>MathJax + Mermaid]
    P --> R[Runs + reports<br/>dated, never overwrite]
```
<!-- fig: Generation with validation and dated outputs -->

## 7. Quality Gates

Three gates guard every artifact, in CI and in the container: `tools/qa_books.py` (IDs resolve, counts match stats, 26-domain list intact, chapter refs in range, no duplicated prose, balanced math, no latex leakage, provenance claims sidecared, PDFs outlined and titled), `npm test` (56 tests including golden-QA and the service-worker precache lockstep), and the renderer fail-loud checks (no MathJax errors, no blank pages, outline present). A book that fails any gate does not ship — the gate is the last counsel voice.

| Gate | What it proves |
|---|---|
| `qa_books.py` | Every claim resolves; every count matches; math is balanced |
| `npm test` | Schema, references, precache, and golden outputs hold |
| Renderer checks | No equation errors, no blank pages, titled with outline |

## 8. What Changed in This Solution

The securing-agents program added: the seventh deterministic book (`Securing Agentic Systems`, 96 chapters) with its incident register; its humanized expansion (64 chunks, 7.65x yield); the companion survey paper and the security-and-privacy policy; the single-volume omnibus (`Books/Collected/COMPLETE-WORKS.pdf`, 1,576 pages); the Books-tab Collections panel; dated non-overwriting runs for every pipeline; and the math-shield renderer fix. This document records the resulting pipeline so the next book starts from architecture, not archaeology.
