# Explainer — LLM, Agent & Swarm Walkthroughs

The Explainer tab (`js/explain.js`, pane `explainPane`) is the repo's
transformer-explainer-style teaching surface: one tab, three views
(LLM → agent → multi-agent), all computed live in the browser, fully
offline — no model backend, no network.

## The toy transformer (LLM view)

A real forward pass, not a canned animation. Every number on screen comes
out of `exForward()` in `js/explain.js`:

```mermaid
flowchart LR
  T["tokens<br/>18-word vocab"] --> E["embed + pos<br/>4 dims"]
  E --> B1["block 1<br/>2 heads · MLP"]
  B1 --> B2["block 2<br/>2 heads · MLP"]
  B2 --> U["tied unembed<br/>logits + bias"]
  U --> S["softmax + temp<br/>top-k / top-p"]
  S --> N["next token<br/>greedy or seeded sample"]
```

- Vocab: 18 lowercase words across animals, verbs, objects and glue words.
  Word-level tokenization; out-of-vocabulary input is refused with the word
  named, never silently mapped.
- Geometry: d=4, 2 heads, head 0 reads dims 0–1 (who-did), head 1 reads
  dims 2–3 (where/what). Embeddings are clustered literals; Q/K/V/O are
  identities, so each head is literally "a slice of the same conversation".
- Attention: scaled dot product (×0.15, near-broad) + causal mask + a
  per-head recency tilt (head 1 leans recent). Scores, weights, values and
  outputs are all inspectable per position.
- MLP: 8 hidden units, 6 zeroed. The two live rules are documented in the
  UI: u0 = noun context + glue ending → write object (mat/tools/data),
  u1 = verb + glue ending → write verb (act/sat). GELU, pre-norm blocks.
- Output: tied unembedding (logit = h·E) + one small prior (+0.25 on
  "act", disclosed in the UI). Softmax, then temperature / top-k / top-p
  filtering; greedy or seeded sampling (mulberry32, seed shown and
  incremented so samples replay exactly).
- Presets (`the cat sat on the` → mat, `agent uses tools to` → act,
  `the dog sat on the` → mat) are tuned to the weights; free input shows
  whatever the math says. Sequences cap at 16 tokens (the position table).

## The agent loop (Agent view)

A scripted-but-stepped ReAct trace on a toy refund task: thought → action
→ observation with `order_lookup`, `policy_check`, `refund_issue`
(approval-gated) and `message_customer`. State is real tab state: a
scratchpad that accumulates, a token ledger that adds up, and a gate that
pauses for Approve/Deny. Auto-approve skips the gate and raises the
violation flag instead of hiding it (pattern `approval-gates`, scenario
`support-refund-social-engineering`).

## The topologies (Swarm view)

The same launch-planning task through `supervisor-workers`,
`handoff-swarm` and `debate-council`: scripted message DAGs revealed by
step/play, per-agent token costs with totals, and a judge score bar for
the debate. Honestly labelled: the DAGs are fixed scripts (the topology,
not the model, is what is being taught).

## The LLM view: what it teaches

Beyond the five pipeline stages, three analysis panels and a guided tour carry
the transformer-explainer spirit:

- **Map** — a live PCA of the embedding table (power iteration, fixed init),
  colored by dominant dim, with hover values.
- **Depth** — attention rollout over both blocks (residual folded in), per-stage
  write norms, and a logit lens per stage output showing refinement across depth.
- **Inspector** — one token, everything: the q·k → ÷√2 → +recency → softmax
  score pipeline with live numbers, the residual stream (x, +attn, mid, +mlp,
  out), the MLP as a 4→8→4 flow diagram with live gate values, plus block/head/
  token toggles.
- **Sampling curve** — cumulative distribution with the top-p cutoff marked and
  live filtered entropy in bits.
- **Guided tour** — six stops with live numbers (nearest neighbors, head
  leanings, gate values, lens leaders, three-climate temperature), opening and
  flashing each stage as it goes. Auto-runs a preset if no trace exists yet.

## Wiring

New section `explain` (TAB_GROUPS) with one tab, registered in
`SUBTAB_LABELS`, `PANE_INIT`, `SK_TABS`, `PAL_TABS`, `HELP`, bootcheck,
`sw.js` precache (shell version bumped), and this doc in `DESIGN_DOCS`.
Follows the selflearn pattern: render into `#explainMain` on first visit,
`addEventListener` only (no `data-act` surface for the smoke test to trip
on), `goTo()` for catalog links.
