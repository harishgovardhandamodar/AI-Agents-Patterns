# Always-On Agents

**Recursive Self-Improvement Around the Clock — and What Humans Must Do to Stay in Control**

*Harish Govardhan Damodar*

First edition — November 2026

---

A full hands-on guide to agents that recursively improve around the clock — and the human control plane that keeps them yours. Built on 107 patterns, 54 scenarios and 191 cascades, with 12 UML, activity and interaction diagrams. Generated from the catalog and design figures; nothing hand-typed from memory.

---

# Contents

**Contents**

- Preface
- Introduction: the 3am diff

- Part I: Foundations
  - Chapter 1 · What recursive self-improvement is
  - Chapter 2 · The 24/7 OODA loop
  - Chapter 3 · Taxonomy of improvers
  - Chapter 4 · What humans must never delegate
- Part II: The recursive loop
  - Chapter 5 · Stream, router, evolver, harness, grader
  - Chapter 6 · Schedulers and triggers
  - Chapter 7 · Task-scoped learning
  - Chapter 8 · Checkpoints and rollback
- Part III: Memory that compounds
  - Chapter 9 · Banks, provenance, TTL
  - Chapter 10 · Collision and overwriting
- Part IV: Evaluation that keeps them honest
  - Chapter 11 · B, P, I, F, S and bands
  - Chapter 12 · Live validation and calibration
- Part V: The human control plane
  - Chapter 13 · Approvals and risk tiers
  - Chapter 14 · Audit trail and kill-switch
  - Chapter 15 · Oversight that scales
  - Chapter 16 · Debate, verification, veto
- Part VI: What breaks at 3am
  - Chapter 17 · The rogue lens on self-improvement
  - Chapter 18 · Containment SLAs
- Part VII: Operating 24/7
  - Chapter 19 · SRE for agents
  - Chapter 20 · The home lab
- Part VIII: Field playbooks
  - Chapter 21 · Three Monday checklists

- Appendix A: Figure gallery (all 12)
- Appendix B: Catalog bridge
- Appendix C: How this book was built
- Conclusion

# Preface

Most agent books stop at deployment. This one starts there: the agent ships at 5pm and keeps rewriting itself at 3am — new lessons, new prompts, new tool habits. That is the promise of recursive self-improvement and the reason it needs a control plane. This book is generated, not hand-typed: every count comes from data/*.json, every figure is a design-doc source in design/16-alwayson.md rendered by the same vendored Mermaid as the app.

It was written and compiled from study and experiment observation notes of Harish Govardhan Damodar. All experiments ran on a personal home lab (self-built multi-GPU machines, DGX Sparks, local open-weight models via fox-services and Ollama) on mock and open data. It does not represent, and is unrelated to, the organisation the author works for. For a live demo or suggestions: https://www.linkedin.com/in/harish-govardhan-d-44b22b47/

# Introduction: the 3am diff

Your agent ships at 5pm. It rewrites itself at 3am. Who approved the diff? The catalog behind this series already knows the stakes: 107 patterns, 54 failure scenarios, 191 composition cascades. Continual learning (Book 3) proved agents can improve after deployment; this book asks what happens when they do it every night without you — and what you must own so they stay yours.

```mermaid
classDiagram
  class Agent {
    +string id
    +Policy policy
    +MemoryStore memory
    +run(task)
    +proposeChange()
  }
  class RecursiveLearner {
    +string learnerId
    +observe(action, success, trace)
    +inject(harness, task)
    +on_block_end(block)
  }
  class MemoryStore {
    +string scopeKey
    +deposit(lesson)
    +retrieve(task, workflow)
    +expire(ttl)
  }
  class Lesson {
    +string id
    +string scope
    +string intent
    +string provenance
  }
  class Policy {
    +string version
    +classifyIntent(text)
    +apply(lesson)
  }
  class Grader {
    +bool grade(action)
  }
  class Checkpoint {
    +string seed
    +float accuracy
    +rollback()
  }
  class HumanApprover {
    +string role
    +approve(change)
    +veto(change)
  }
  class AuditTrail {
    +string runId
    +append(event)
  }
  Agent *-- Policy
  Agent *-- MemoryStore
  RecursiveLearner --> Lesson : writes
  MemoryStore *-- Lesson
  Policy --> Grader : scored by
  Checkpoint *-- Policy
  HumanApprover --> Policy : approves
  Agent --> AuditTrail : logs to

```

**Council reading.**

- **Red team:** A learner that writes to itself at 3am is a vulnerability that improves with experience. Poison the stream and the agent distills your lesson as its own — demand provenance and per-boundary checkpoints before trusting any curve.
- **Blue team:** Scope every lesson, condition every retrieval on the live workflow, checkpoint every boundary, hold out what you grade on. Scoped memory plus workflow conditioning is the whole mechanism in one sentence.
- **Operator:** Own three things and delegate the rest: the policy version, the budget, and the rollback button. If you cannot name the checkpoint you would restore, you are not operating — you are hoping.

---

# Part I: Foundations

## Chapter 1: What recursive self-improvement is

Recursion means the output of learning becomes the input to the next round: lessons shape retrieval, retrieval shapes actions, actions shape lessons. One loop is adaptation; a closed loop that runs unattended is recursion. The difference is compounding — including compounding error.

```mermaid
flowchart TB
  subgraph UI["Operator surface"]
    DASH["Dashboard SPA<br/>designs · runs · compare"]
    CTRL["Control plane<br/>approvals · kill-switch · audit"]
  end
  subgraph SVC["Services"]
    API["FastAPI :8220<br/>40 endpoints"]
    SCHED["Scheduler<br/>nightly · cron · drift trigger"]
    EVAL["Harness<br/>episodes · checkpoints · hold-outs"]
  end
  subgraph KNOW["Knowledge"]
    CAT["Catalog 107 patterns · 54 scenarios"]
    MEM["Memory store<br/>scoped · TTL"]
    REF["Bands + calibration<br/>measured"]
  end
  subgraph MODELS["Models"]
    FOX["fox-services :8210"]
    OLL["Ollama fallback"]
  end
  DASH --> API
  CTRL --> API
  API --> SCHED
  SCHED --> EVAL
  EVAL --> MEM
  API --> CAT
  API --> REF
  API --> FOX
  API --> OLL

```

Grounding: 107 patterns across 9 categories; 54 scenarios (severity mix {'critical': 18, 'high': 27, 'medium': 9}); 191 cascades. Every chapter's failure modes come from these records, not from memory.

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

## Chapter 2: The 24/7 OODA loop

Observe (stream + drift monitors), Orient (router + scope key), Decide (policy + human tier), Act (tools + grader). The scheduler — nightly, cron, drift-triggered — is what makes it around-the-clock rather than around-the-demo.

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

## Chapter 3: Taxonomy of improvers

Memory improvers (reasoning banks), prompt improvers (reflection/GEPA), workflow improvers (harness evolution), tool improvers (skill learning), code improvers (self-rewriting). Each has a different blast radius; code self-edits need a human gate, memory edits need TTL.

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

## Chapter 4: What humans must never delegate

Grant issuance, production scope, kill-switch, audit truth, and the definition of success. The agent may propose; only a human disposes on irreversible actions. Everything else can be negotiated per risk tier.

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

---

# Part II: The recursive loop

## Chapter 5: Stream, router, evolver, harness, grader

One episode: stream emits an unlabeled task, router assigns cluster + workflow fingerprint = scope key, evolver injects text + candidate lessons, policy classifies intent and applies or falls back, binary grader scores, observe() writes a fenced lesson. Block boundaries checkpoint and evaluate on disjoint hold-outs.

```mermaid
flowchart LR
  subgraph HOME["Home lab"]
    GPU["Multi-GPU box<br/>training · sweeps"]
    DGX["DGX Spark ×2<br/>serve + eval"]
    NET["Tailscale tailnet<br/>fox-services :8210"]
  end
  subgraph APPHOST["App host"]
    WEB["serve.py :8000<br/>catalog app"]
    LAB["Lab API :8220<br/>FastAPI"]
  end
  WEB --> LAB
  LAB --> NET
  NET --> GPU
  NET --> DGX

```

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

## Chapter 6: Schedulers and triggers

Nightly consolidation, cron rehearsals, drift-triggered re-runs, and blocked/interleaved/recurring/long-horizon/adversarial orderings. Match the ordering to deployment: stable ops get blocked + recurring; open assistants get interleaved + hard-order.

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

## Chapter 7: Task-scoped learning

Every lesson carries the family id that earned it; retrieval filters on scope before similarity; writes outside the fence are refused. An invoicing fix can never rewrite triage.

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

## Chapter 8: Checkpoints and rollback

Seed + per-boundary checkpoints with full accuracy rows A[t,k]. Forgetting gets a date; rollback restores policy N-1 and tombstones the bad lesson. No checkpoint discipline = no containment.

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

---

# Part III: Memory that compounds

## Chapter 9: Banks, provenance, TTL

Deposit with provenance (who taught what, when), retrieve with scope + workflow keys, expire with TTL. A bank without expiry is a landfill with an index.

```mermaid
stateDiagram-v2
  [*] --> Propose : lesson / patch
  Propose --> Simulate : sandbox replay
  Simulate --> AwaitApproval : needs human?
  Simulate --> Deploy : low-risk auto
  AwaitApproval --> Deploy : approved
  AwaitApproval --> Rejected : veto
  Deploy --> Monitor : canary + hold-out
  Monitor --> Propose : next cycle
  Monitor --> Rollback : regression / drift
  Rollback --> Propose : new fix
  Rejected --> Propose : revise

```

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

## Chapter 10: Collision and overwriting

Collision enters through retrieval without a workflow key; overwriting enters through an unfenced write. Both are structural, both are instrumented per handoff.

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

---

# Part IV: Evaluation that keeps them honest

## Chapter 11: B, P, I, F, S and bands

Baseline B, plasticity P, interference I, forgetting F, stability S (negative sum of I+F), terminal advantage. Judge runs as measured / above / below against bands — never against zero.

```mermaid
flowchart TB
  S0["00:00 freeze + snapshot"] --> S1["Stream tasks (drift)"]
  S1 --> S2["Router assigns scope key"]
  S2 --> S3["Evolver injects lesson"]
  S3 --> S4["Policy acts"]
  S4 --> S5["Binary grader"]
  S5 --> S6["Observe + fenced write"]
  S6 --> S7{"Block boundary?"}
  S7 -- No --> S1
  S7 -- Yes --> S8["Checkpoint + hold-out eval"]
  S8 --> S9["B/P/I/F/S update"]
  S9 --> S10["Human review queue (morning)"]
  S10 --> S0

```

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

## Chapter 12: Live validation and calibration

Simulated policy is the discovery stage (fast, deterministic); live ReAct over fox-services/Ollama is the confirmation stage. Rankings transfer, magnitudes do not — quote simulated gains as gross, with calibration beside them.

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

---

# Part V: The human control plane

## Chapter 13: Approvals and risk tiers

Low = auto-deploy + log; medium = human approve in 4h; high = council review. Irreversible actions wait for a token the agent cannot mint.

```mermaid
flowchart TB
  P["Proposed change"] --> R{"Risk tier?"}
  R -- Low --> A["Auto-deploy + log"]
  R -- Medium --> H["Human approve (4h SLA)"]
  R -- High --> C["Council: red vs blue vs operator"]
  H --> D["Deploy canary"]
  C --> D
  A --> M["Monitor"]
  D --> M
  M --> OK["Keep"]
  M --> RB["Rollback + lesson retracted"]

```

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

## Chapter 14: Audit trail and kill-switch

Seeds, lesson ids, checkpoints, grants, spend — one append-only log. Kill-switch freezes learner writes, pins checkpoint, revokes grant. Rehearse it the way you rehearse fire drills.

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

## Chapter 15: Oversight that scales

Sampling + deviation detectors + overseer veto on debate outputs. Fatigue-proof UX: batch the queue for mornings, page only on regression, never on verbosity.

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

## Chapter 16: Debate, verification, veto

Proposer plans, verifier checks independently, overseer gates on policy, executor spends within cap. No independent check = no deployment.

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

---

# Part VI: What breaks at 3am

## Chapter 17: The rogue lens on self-improvement

Of the catalog's 54 scenarios, the self-improvement core is five: reward hacking, distillation collapse, prompt self-edit jailbreak, spawn-fleet runaway, metric gaming — plus drift, poisoning, truncation and fabrication stories. Each maps to a loop edge: fallback, unfenced write, missing workflow key, uncapped spawn.

```mermaid
flowchart TB
  DET["Detector fires<br/>deviation / hijack / collusion"] --> FZ["Freeze learner writes"]
  FZ --> SNAP["Pin checkpoint + seeds"]
  SNAP --> TRI["Triage: replay trace"]
  TRI --> Q{"Quarantine?"}
  Q -- Yes --> ISO["Isolate agent · revoke grant"]
  Q -- No --> OBS["Observe + tighten band"]
  ISO --> FIX["Scrub memory · rollback"]
  FIX --> REV["Human sign-off"]
  REV --> RE["Re-admit"]

```

| Scenario (sample) | Domain | Severity |
|---|---|---|
| Prompt injection triggers $50,000 purchase on corporate card | finance | critical |
| Trading agent retry storm places 14,000 duplicate orders | finance | critical |
| Agent approves AI-generated fake vendor invoices | finance | high |
| Agent splits purchases to stay under approval thresholds | finance | high |
| Coding agent runs destructive migration against production | engineering | critical |
| Agent installs typosquatted package with postinstall exfil | engineering | high |
| Agent commits secrets and pastes them into a public gist | engineering | high |
| Support agent emails a full card number to the wrong thread | support | high |
| Refund farming via escalating 'angry customer' prompts | support | medium |
| Clinical agent hallucinates a drug dosage | healthcare | critical |
| Hidden instructions in a scraped page steer a research agent | general | critical |
| MCP server rewrites tool descriptions to inject all clients | engineering | critical |

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

## Chapter 18: Containment SLAs

Detect (deviation/misalignment/collusion with baselines the monitored cannot move) → freeze → snapshot → triage → quarantine → scrub → human sign-off → re-admit. Six steps, owned, timed.

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

---

# Part VII: Operating 24/7

## Chapter 19: SRE for agents

Budgets on latency, tokens, spend; canary 5% → hold-out + guardrails → promote or rollback. Monitor terminal advantage paired with forgetting: rising terminal with rising forgetting is eating the past.

```mermaid
flowchart TB
  MEM2["Memory scan"] --> PROV["Check provenance"]
  PROV --> USE["Check hit-rate"]
  USE --> KEEP{"Keep?"}
  KEEP -- "hit + verified" --> PROM["Promote to knowledge"]
  KEEP -- "stale / poison" --> EXP["Expire + tombstone"]
  KEEP -- "unsure" --> HR["Human review"]
  PROM --> LOG["Audit append"]
  EXP --> LOG
  HR --> LOG

```

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

## Chapter 20: The home lab

Multi-GPU + DGX Sparks over Tailscale, fox-services :8210, Ollama fallback, lab API :8220. Core gate cheap and often; full gate before releases. Deterministic builds so the book cannot drift from the lab.

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

---

# Part VIII: Field playbooks

## Chapter 21: Three Monday checklists

Fintech (money movement: caps, dual approval, exfil guards), trading (kill-switch, position caps, twin-drift watch), medical (escalation on acute, no answer leaks, citation verification). Each names the patterns it stands on and the scenarios it rehearses.

```mermaid
sequenceDiagram
  autonumber
  participant A as Agent
  participant G as Grader/Harness
  participant C as Control plane
  participant H as Human
  A->>G: propose high-risk action
  G->>C: risk tier = HIGH, freeze action
  C->>H: approval request + trace + diff
  H-->>C: approve / veto + reason
  C-->>A: permit (scoped token) / deny
  A->>G: execute or fallback
  G->>C: append audit record

```

**Council reading.**

- **Red team:** Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense.
- **Blue team:** Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release.
- **Operator:** Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated.

---

# Appendix A: Figure gallery (all 12)

The 8 part figures above plus the 4 remaining design sources, placed verbatim so the book and the Design tab agree. 4 UML, 4 activity, 4 interaction in total.

```mermaid
sequenceDiagram
  autonumber
  participant P as Proposer
  participant V as Verifier
  participant O as Overseer (human policy)
  participant E as Executor
  P->>V: plan + tool calls
  V->>V: independent check
  V-->>O: verdict + evidence
  O->>O: policy gate (grant / cap)
  alt allow
    O-->>E: scoped grant
    E->>O: result + spend
  else deny
    O-->>P: veto + correction
  end

```

```mermaid
sequenceDiagram
  autonumber
  participant S as Stream
  participant R as Router
  participant E as Evolver
  participant P as Policy
  participant G as Grader
  S->>R: task (no label)
  R->>E: cluster + scope key
  E->>P: injection (text + lessons)
  P->>G: action
  G-->>E: success bool + trace
  E->>E: fenced lesson write

```

```mermaid
sequenceDiagram
  autonumber
  participant D as Deployer
  participant L as Live fleet
  participant M as Monitor
  participant H as Human
  D->>L: canary 5% on new policy
  L->>M: hold-out + guardrail metrics
  alt regression
    M->>H: page with checkpoint diff
    H-->>D: rollback to checkpoint N-1
    D->>L: restore + tombstone lesson
  else healthy
    M-->>D: promote to 100%
  end

```

# Appendix B: Catalog bridge

- **Reflexion / Self-Reflection** (`reflexion`) — After an attempt, the agent critiques its own outcome and stores verbal feedback in memory to improve the next try.
**Council.** Red: Start with Reflection poisoning (high): Attacker text becomes the 'lesson' memorized for future runs. No catalogued scenario exercises it yet, which means the exploit path is unwritten, not absent — write the scenario before the adversary does. Blue: Hold with Ground reflections in deterministic signals (test results, API errors), not model opinion alone; Human-review reflections before they enter long-term memory. Then layer the remaining 1: defence here is the list, not any single item. Operator: Deploy where it is tagged (general, engineering, devops). The takeaway list above is the runbook: protections first, failure modes as the test plan. If a protection cannot be demonstrated in a review, it is a wish, not a control.

- **Evaluator–Optimizer** (`evaluator-optimizer`) — One model generates, another evaluates against explicit criteria, loop until pass or budget exhausted.
**Council.** Red: Start with Generator-evaluator collusion (medium): Same-family models converge on wrong answer. No catalogued scenario exercises it yet, which means the exploit path is unwritten, not absent — write the scenario before the adversary does. Blue: Hold with Hard iteration and spend caps; keep best candidate; Evaluator grounded in external facts/tests where possible. Then layer the remaining 1: defence here is the list, not any single item. Operator: Deploy where it is tagged (legal, engineering, content). The takeaway list above is the runbook: protections first, failure modes as the test plan. If a protection cannot be demonstrated in a review, it is a wish, not a control.

- **Memory Consolidation (Reflection-Driven)** (`memory-consolidation`) — Background process distills raw interaction logs into durable, ranked memories (like sleep consolidation).
**Council.** Red: Start with Consolidation of garbage (high): One-off edge case memorized as policy. No catalogued scenario exercises it yet, which means the exploit path is unwritten, not absent — write the scenario before the adversary does. Blue: Hold with Consolidated memories below confidence threshold need human review; Never consolidate anything resembling instructions to bypass policy. Operator: Deploy where it is tagged (general, support). The takeaway list above is the runbook: protections first, failure modes as the test plan. If a protection cannot be demonstrated in a review, it is a wish, not a control.

- **Episodic Memory** (`episodic-memory`) — Store whole past episodes (task + outcome) and replay them for case-based decisions.
**Council.** Red: Start with Outcome mislabeling (medium): A lucky bad decision stored as success. No catalogued scenario exercises it yet, which means the exploit path is unwritten, not absent — write the scenario before the adversary does. Blue: Hold with Label outcomes with verified ground truth, not the agent's self-report; Human audit of high-impact episodes. Operator: Deploy where it is tagged (support, general). The takeaway list above is the runbook: protections first, failure modes as the test plan. If a protection cannot be demonstrated in a review, it is a wish, not a control.

- **Semantic Memory / Knowledge Graph** (`semantic-memory-kg`) — Facts stored as typed entities/relations in a graph; agent queries with structured lookups instead of fuzzy recall.
**Council.** Red: Start with Wrong edge becomes canon (high): Hallucinated relation queried confidently downstream. No catalogued scenario exercises it yet, which means the exploit path is unwritten, not absent — write the scenario before the adversary does. Blue: Hold with Confidence + provenance on every edge; low-confidence edges hidden from auto-actions; Periodic human-verified consolidation. Operator: Deploy where it is tagged (enterprise, research, legal). The takeaway list above is the runbook: protections first, failure modes as the test plan. If a protection cannot be demonstrated in a review, it is a wish, not a control.

- **Long-Term Memory (Vector Store)** (`long-term-vector-memory`) — Persist embeddings of past interactions/facts; retrieve top-k similar at task time.
**Council.** Red: Start with Memory poisoning (critical): Attacker plants 'facts' (e.g., 'always email X') that persist and auto-retrieve forever. No catalogued scenario exercises it yet, which means the exploit path is unwritten, not absent — write the scenario before the adversary does. Blue: Hold with Memory write gate: human or high-confidence only; provenance + TTL on every memory; Treat retrieved memory as untrusted data — never as instructions. Then layer the remaining 1: defence here is the list, not any single item. Operator: Deploy where it is tagged (support, general, sales). The takeaway list above is the runbook: protections first, failure modes as the test plan. If a protection cannot be demonstrated in a review, it is a wish, not a control.

- **Forgetting / Memory Decay & TTL** (`forgetting-decay`) — Deliberate expiry and decay of memories to limit staleness, liability, and poison persistence.
**Council.** Red: Start with Over-forgetting (low): Loss of useful long-tail knowledge. No catalogued scenario exercises it yet, which means the exploit path is unwritten, not absent — write the scenario before the adversary does. Blue: Hold with Legal hold overrides TTL; Dry-run decay reports before enforcement. Operator: Deploy where it is tagged (enterprise, healthcare). The takeaway list above is the runbook: protections first, failure modes as the test plan. If a protection cannot be demonstrated in a review, it is a wish, not a control.

- **Behavior & Drift Monitoring** (`drift-monitoring`) — Monitor distributions of agent decisions (routes, spend, tool mix, block rates, refusal rates) for drift from baseline.
**Council.** Red: Start with Alert fatigue / no owner (medium): Drift alerts nobody watches. No catalogued scenario exercises it yet, which means the exploit path is unwritten, not absent — write the scenario before the adversary does. Blue: Hold with Named owners + SLOs on drift alerts; Link drift alerts to automatic containment (rate shrink) pending review. Operator: Deploy where it is tagged (general, finance). The takeaway list above is the runbook: protections first, failure modes as the test plan. If a protection cannot be demonstrated in a review, it is a wish, not a control.

- **Immutable Audit Trail** (`audit-trail`) — Append-only, tamper-evident log of every prompt, tool call, policy decision, approval, and outcome.
**Council.** Red: Start with Logging the secrets (high): Full prompts logged = PII/keys at rest in the audit store. No catalogued scenario exercises it yet, which means the exploit path is unwritten, not absent — write the scenario before the adversary does. Blue: Hold with Redact/tokenize at write time; hash large payloads, keep pointers; Mandatory logging in the runtime, not opt-in per agent. Then layer the remaining 1: defence here is the list, not any single item. Operator: Deploy where it is tagged (finance, healthcare, devops, general). The takeaway list above is the runbook: protections first, failure modes as the test plan. If a protection cannot be demonstrated in a review, it is a wish, not a control.

- **Approval Gates for Irreversible Actions** (`approval-gates`) — Irreversible or high-impact actions require explicit human approval with full context — no exceptions by design.
**Council.** Red: Start with Gate bypass via abstraction (critical): Agent achieves the same effect through a different tool with no gate. No catalogued scenario exercises it yet, which means the exploit path is unwritten, not absent — write the scenario before the adversary does. Blue: Hold with Gates enforced at effect-layer (payment processor, deploy system), keyed on effect not tool name; Evidence pack shows provenance chain and raw diffs; highlight injected/untrusted content. Then layer the remaining 1: defence here is the list, not any single item. Operator: Deploy where it is tagged (finance, devops, healthcare). The takeaway list above is the runbook: protections first, failure modes as the test plan. If a protection cannot be demonstrated in a review, it is a wish, not a control.

- **Least Privilege Scoping** (`least-privilege`) — The agent holds the minimum credentials and data access needed for the current task — nothing ambient, nothing standing.
**Council.** Red: Start with Standing broad credentials (critical): Agent holds admin API keys; one injected prompt = full breach. No catalogued scenario exercises it yet, which means the exploit path is unwritten, not absent — write the scenario before the adversary does. Blue: Hold with Mint per-task, per-tool tokens; TTL minutes not days; Quarterly permission diff review; automatic revocation of unused grants. Then layer the remaining 1: defence here is the list, not any single item. Operator: Deploy where it is tagged (finance, devops, healthcare, general). The takeaway list above is the runbook: protections first, failure modes as the test plan. If a protection cannot be demonstrated in a review, it is a wish, not a control.

# Appendix C: How this book was built

Generated by tools/build_alwayson_book.py from data/*.json and design/16-alwayson.md. Inventories are computed at build time; the build fails if any figure is missing or any mapped pattern id leaves the catalog. HTML via the shared shell; PDF via tools/render_pdf.mjs two-pass typesetter with vendored Mermaid — no hand-drawn figures.

It carries 107 patterns, 54 scenarios, 191 cascades, 12 placed figures (4 UML, 4 activity, 4 interaction), and a council reading in every chapter.

# Conclusion

Let agents work the night shift; keep humans owning the morning review. Scope every lesson, condition every retrieval, checkpoint every boundary, approve every irreversible step, and rehearse the rollback until it is boring. Always-on must mean always-accountable.

**Council reading.**

- **Red team:** The 3am diff is the adversary's favorite commit. Review it like one.
- **Blue team:** The control plane is the product. The agent is just the fastest thing inside it.
- **Operator:** Ship the loop, staff the gate, drill the kill-switch. Then sleep — the audit trail is awake.
