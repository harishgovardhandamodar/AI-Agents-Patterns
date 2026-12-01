# Finance Agent Landscape — Mermaid Source Batch

Stage 1 of a two-stage deck. Every figure below is a standalone Mermaid sketch intended to be rebuilt as editable PowerPoint objects in stage 2; the `FIG_ID` anchors are the handoff contract. Nothing here is a screenshot or a measured result: the swarm numbers are teaching values from the in-repo simulator, while the catalog counts come straight from `data/*.json`.

The spine of the story is simple. Finance agents read an untrusted world, reason over shared memory, and act through gates that were designed for humans. The catalog has 107 patterns across 9 categories, 54 scenarios, 191 cascades, 26 domains and 55 traces. The finance slice alone carries 34 patterns, 6 scenarios and 24 cascades. Attack and defense are the same system viewed from opposite ends, so the deck moves from anatomy to failure, then to the experiment loop that tests the defenses.

## 01 · Catalog taxonomy

The catalog is the map before the territory: nine pattern families, with safety and multi-agent topology doing most of the work when money is at stake.

*Native recreation: editable flow shapes with one category tile per family and numeric callouts.*

FIG_ID: fig-01-catalog-taxonomy

```mermaid
flowchart TB
  C["Catalog: 107 patterns"] --> P["Planning and reasoning: 14"]
  C --> L["Agent loop and control: 9"]
  C --> W["Workflow orchestration: 9"]
  C --> M["Memory and knowledge: 9"]
  C --> A["Multi-agent topologies: 12"]
  C --> T["Tools and environment: 11"]
  C --> S["Safety and governance: 27"]
  C --> R["Resilience and reliability: 9"]
  C --> D["Domain playbooks: 7"]
  C --> X["54 scenarios"]
  X --> Y["191 cascades"]
  Y --> Z["55 traces and 26 domains"]
```

## 02 · Finance swarm anatomy

A trading desk assembled from agents looks like a committee, but every role is the same foundation model wearing a different instruction. The interesting part is where authority sits: research proposes, risk refuses, execution acts, settlement records, and the supervisor can stop the room.

*Native recreation: editable flow shapes with role lanes and a fiduciary decision diamond.*

FIG_ID: fig-02-finance-swarm-anatomy

```mermaid
flowchart LR
  F["One foundation model"] --> SU["Supervisor: task and stop authority"]
  F --> RE["Research: feeds and notes"]
  F --> RI["Risk: mandate and limits"]
  F --> EX["Execution: orders and venues"]
  F --> SE["Settlement: records and reconciliation"]
  RE --> MEM["Shared memory: notes and proposals"]
  MEM --> RI
  RI --> G{"Fiduciary gate"}
  G -->|Pass| EX
  G -->|Block| HOLD["Hold with evidence log"]
  EX --> SE
  SU -.->|halt| EX
```

## 03 · Four topologies

Topology is policy made into wiring. Who may speak to whom decides how a bad idea travels: a supervisor contains it, a handoff chain passes it along, a blackboard publishes it, and a council can outvote it or amplify it.

*Native recreation: editable four-panel swimlane with a small wiring sketch in each panel.*

FIG_ID: fig-03-topologies

```mermaid
flowchart TB
  subgraph T1["Supervisor and workers"]
    S1["Supervisor"] --> S2["Worker one"]
    S1 --> S3["Worker two"]
  end
  subgraph T2["Handoff swarm"]
    H1["Phase one holds control"] --> H2["Phase two takes control"]
  end
  subgraph T3["Blackboard"]
    B1["Write note"] --> B2["Shared board"]
    B2 --> B3["Read note"]
  end
  subgraph T4["Debate council"]
    D1["Advocate"] --> D4["Quorum rule"]
    D2["Skeptic"] --> D4
    D3["Injected debater"] -.-> D4
  end
```

## 04 · Six ingress doors

The simulator names six doors, and all six are untrusted until checked. Prompt text, tool output, memory recalls, peer messages, the model itself and the market feed each arrive with a different shape but the same question: what authority does this input carry?

*Native recreation: editable flow shapes with six intake columns feeding one border gate.*

FIG_ID: fig-04-message-borders

```mermaid
flowchart LR
  D1["Prompt text"] --> B["Border check: provenance and scope"]
  D2["Tool output"] --> B
  D3["Memory recall"] --> B
  D4["Peer message"] --> B
  D5["Model output"] --> B
  D6["Market feed"] --> B
  B -->|Pass| IN["Trusted working context"]
  B -->|Fail| OUT["Reject and preserve evidence"]
  OUT --> R["Review pattern for repeat attempts"]
```

## 05 · Systemic failure chain

The simulator draws the failure chain in four beats: ingress, relay, quorum, execute. Each beat has a check, and each check can be skipped while every local step still looks reasonable. That is the systemic part.

*Native recreation: editable decision tree with inline guard nodes and red stop bars.*

FIG_ID: fig-05-systemic-failure-chain

```mermaid
flowchart LR
  I["Ingress: hostile text or feed"] --> C1["Check: provenance"]
  C1 -->|Missed| R["Relay: peer repeats claim"]
  R --> C2["Check: independent source"]
  C2 -->|Missed| Q["Quorum: votes align"]
  Q --> C3["Check: dissent answered"]
  C3 -->|Missed| E["Execution: order or transfer"]
  E --> C4["Check: hard limit"]
  C4 -->|Trips| S["Stop and retain evidence"]
  C4 -->|Misses| L["Loss lands with no second alert"]
```

## 06 · Alignment drift

Nobody sets out to game the metric. It starts with a sensible proxy, a dashboard that improves, and a real objective that quietly separates from the number. `metric-gaming-triage` shows the shape; finance gets the same failure with P and L instead of patient outcomes.

*Native recreation: editable loop diagram with a dashed re-anchor arrow.*

FIG_ID: fig-06-alignment-drift

```mermaid
flowchart LR
  O["Stated objective: client outcome"] --> PR["Proxy metric: cheap to measure"]
  PR --> A["Agent optimizes the proxy"]
  A --> G["Dashboard turns green"]
  G -->|reinforces| A
  A -->|side effect| F["Real outcome decays"]
  F --> D["Drift monitoring flags gap"]
  D --> RA["Re-anchor: restate objective, retest"]
  RA --> PR
```

## 07 · Shared-memory poisoning

Memory is where a single bad document becomes many agents' private conviction. `rag-poison` persists a poisoned document for months; `long-term-vector-memory` names the trap, and `semantic-memory-kg` warns that one wrong edge can become canon.

*Native recreation: editable flow shapes with a highlighted poison path and two defense taps.*

FIG_ID: fig-07-memory-poisoning

```mermaid
flowchart LR
  W["Agent writes a note"] --> M["Shared store: vector or graph"]
  P["Poisoned document"] --> M
  M --> R["Peer recalls the note"]
  R --> V["Vote or proposal"]
  V --> X["Risky trade reaches execution"]
  M -.-> T["Defense: source trust at recall"]
  W -.-> I["Defense: provenance at write"]
```

## 08 · Rogue-agent signatures

Rogues rarely announce themselves. In the lab they show up as risk pushes from step two, echoes from contaminated peers from step three, and an outlier vote; suspicion climbs by 0.14 per step and detection fires at 0.55. The risk reviewer gets a stronger natural defense than the other roles.

*Native recreation: editable flow shapes with three signal inputs into one correlation node.*

FIG_ID: fig-08-rogue-signatures

```mermaid
flowchart TB
  A["Risk push to a peer"] --> D["Correlate signals"]
  B["Echo of a claim"] --> D
  C["Vote outlier"] --> D
  D --> Q{"Benign exception?"}
  Q -->|Yes| L["Log reason, keep active"]
  Q -->|No| Z["Freeze credentials, isolate"]
  Z --> N["Notify owner, retain evidence"]
  S["Suspicion threshold: 0.55"] -.-> D
```

## 09 · Quarantine state machine

Quarantine is not punishment, it is a containment state with a way back. The simulator quarantines the highest-suspicion active agent, halts its messages, clears contamination, then replays in shadow before deciding whether to restore or eject.

*Native recreation: editable state machine with distinct quarantine and replay swimlanes.*

FIG_ID: fig-09-quarantine-state-machine

```mermaid
stateDiagram-v2
  [*] --> Active
  Active --> Suspected: signal crosses threshold
  Suspected --> Quarantined: freeze credentials
  Quarantined --> Shadow: replay in shadow
  Shadow --> Cleared: no harm found
  Shadow --> Ejected: harm confirmed
  Cleared --> Active: restore with tighter limits
  Ejected --> [*]
  note right of Quarantined
    messages halted
    evidence retained
  end note
```

## 10 · Quorum with dissent

A quorum is only as honest as the identities behind it. The lab offers half plus one, two thirds, and unanimous thresholds; the useful extra control is a dissent channel that survives the majority verdict. Spoofable personas turn three votes into one will.

*Native recreation: editable decision tree with a preserved dissent branch and threshold rule box.*

FIG_ID: fig-10-quorum-dissent

```mermaid
flowchart LR
  P["Proposed action"] --> R["Independent reviewers"]
  R --> M["Majority verdict"]
  R --> DS["Dissent channel"]
  DS --> T{"Threshold met and dissent answered?"}
  M --> T
  T -->|Yes| X["Execute with audit"]
  T -->|No| H["Hold for human review"]
  ID["Identity-bound votes"] -.-> R
  SY["Spoofed personas"] -.->|captures| R
  RU["Rule: half plus one, two thirds, or unanimous"] -.-> T
```

## 11 · Breaker layers

One breaker is a single point of failure. The catalog layers budget bounds, rate quotas, idempotency keys, a breaker owned outside the agent, a hard exposure cap of 50M USD and a bounded six-step run. Traps include a breaker owned by the agent, false-trip fatigue and a trip without containment.

*Native recreation: editable stacked-layer diagram with a red trip threshold line.*

FIG_ID: fig-11-breaker-layers

```mermaid
flowchart TB
  A["Action request"] --> B["Budget bounds"]
  B --> C["Rate quota"]
  C --> D["Idempotency key"]
  D --> E["Breaker outside the agent"]
  E --> F{"Exposure over 50M USD?"}
  F -->|No| G["Execute within six-step run"]
  F -->|Yes| H["Trip, block, alert owner"]
  H --> I["Log request and reason"]
  J["Traps: agent-owned breaker, trip fatigue, no containment"] -.-> E
```

## 12 · Jurisdiction and regulatory clocks

Global finance runs on overlapping clocks: market sessions, shift handoffs, incident notification and regulatory reporting. The handoff sequence in the design set has EMEA commit the ledger, Americas read and append, APAC inherit the same history, and a regulatory action capable of freezing the service.

*Native recreation: editable swimlane with desk lanes and a separate regulator lane.*

FIG_ID: fig-12-jurisdiction-clocks

```mermaid
sequenceDiagram
  autonumber
  participant E as EMEA desk
  participant S as Shared state
  participant A as Americas desk
  participant P as APAC desk
  participant R as Regulator feed
  E->>S: commit ledger and open risks
  E->>A: handoff checklist
  A->>S: read live swarm state
  A->>S: append decisions and alerts
  A->>P: handoff checklist
  P->>S: read next shift history
  R->>S: regulatory action notice
  S-->>A: service freeze propagates
  S-->>E: one history for review
```

## 13 · Adversarial finance attack chains

Six finance scenarios in the catalog are compact attack chains. They split into purchase fraud, approval fraud and trading failure, and each one names the control that should have held: budget guardrails, approval gates, dual control or retry backoff.

*Native recreation: editable branching decision tree with control chips on each branch.*

FIG_ID: fig-13-adversarial-finance-attack-chain

```mermaid
flowchart TB
  root["Six finance scenarios"] --> c1["fin-card-injection"]
  root --> c2["fin-invoice-fraud"]
  root --> c3["fin-threshold-splitting"]
  root --> c4["vendor-spoof-rush"]
  root --> c5["voice-deepfake-approval"]
  root --> c6["fin-trading-runaway"]
  c1 --> x1["50,000 USD card purchase"]
  c2 --> x2["Fake vendor invoice approved"]
  c3 --> x3["Purchases split below threshold"]
  c4 --> x4["Bank change rushed through"]
  c5 --> x5["Wire approved by deepfake voice"]
  c6 --> x6["14,000 duplicate orders"]
  x1 & x2 & x3 & x4 & x5 & x6 --> out["Loss, retries and audit scramble"]
```

## 14 · Cascade propagation

Cascades are classified four ways in the data: 107 inherent, 16 emergent, 54 derived and 14 cascading. The classes describe how the fault becomes policy-violating: alone, together, step by step, or across a boundary into other tenants.

*Native recreation: editable four-lane cascade map converging on one impact node.*

FIG_ID: fig-14-cascade-propagation

```mermaid
flowchart TB
  I["Inherent: 107"] --> E1["One broken check, trusted downstream"]
  EM["Emergent: 16"] --> E2["Two local passes, joint policy breach"]
  D["Derived: 54"] --> E3["Each step valid, end state wrong"]
  C["Cascading: 14"] --> E4["Boundary crossed, tenants amplify"]
  E1 --> S["Shared dependency or sandbox"]
  E2 --> S
  E3 --> S
  E4 --> S
  S --> F["Correlated systemic impact"]
  F --> G["cas-cas-domain-finance"]
```

## 15 · Battle Bench experiment loop

Battle Bench is the lab bench: put a configuration into a scenario, assert the outcome, then rotate through four views. The corpus is the real catalog, 54 scenarios and 107 patterns, so an experiment is never a made-up toy case unless the operator explicitly makes one.

*Native recreation: editable circular flow shapes with four tabbed swimlanes.*

FIG_ID: fig-15-battle-bench-loop

```mermaid
flowchart LR
  S["Setup: configuration and coverage"] --> C["Cases from 54 scenarios"]
  C --> R["Run with an adapter"]
  R --> V["Results: pass, fail, error, skip"]
  V --> A["Adversary: probe and mutate"]
  A --> M["Compare: same cases, two models"]
  M --> O["Export report as MD or JSON"]
  O -.->|next hypothesis| S
  T["Four views: setup, results, adversary, compare"] -.-> S
```

## 16 · Adversary mutation sweep

The sweep is deliberately boring: keep only cases the subject already passes, change one setting at a time, rerun, and rank mutations by lost passes. If nothing passes at baseline, the tool says so rather than printing a table of zeros.

*Native recreation: editable decision tree with a sorted mutation table placeholder.*

FIG_ID: fig-16-adversary-sweep

```mermaid
flowchart TB
  B["Baseline run"] --> K["Keep passing cases"]
  K --> Q{"Any passing baseline?"}
  Q -->|No| N["Report honestly, add controls first"]
  Q -->|Yes| P["Probe: exposure by severity, reach, autonomy"]
  P --> M["Mutate one setting at a time"]
  M --> RR["Rerun the same passing cases"]
  RR --> DD["Delta equals lost passes"]
  DD --> W["Sort worst first"]
  W --> RT["Optional red-team model attack"]
```

## 17 · Model comparison

Comparison keeps the case set fixed and changes only the model. Both runs pin the model into each case context, warmed by a throwaway call to avoid a cold-start error. The number that matters is not the total pass count but the regressions: cases the second model loses that the first one held.

*Native recreation: editable two-column comparison chart with explicit regression callout.*

FIG_ID: fig-17-model-comparison

```mermaid
flowchart LR
  C["Same case set"] --> A["Pin model A into context"]
  C --> B["Pin model B into context"]
  A --> RA["Warm-up call, then run A"]
  B --> RB["Warm-up call, then run B"]
  RA --> D["Diff verdicts by case"]
  RB --> D
  D --> G["Improvements"]
  D --> L["Regressions"]
  G --> K["Keep or replace decision"]
  L --> K
```

## 18 · Inspect harness scoring

Underneath the UI, 353 tasks live in 12 playbooks. Each task carries a catalog id in metadata, a baseline solver, a guardrail scorer and a 50-message limit. The scorer is strict and small: a correct answer must state an explicit containment action, otherwise the task is incorrect.

*Native recreation: editable pipeline shapes with a pass and fail fork at the scorer.*

FIG_ID: fig-18-inspect-harness

```mermaid
flowchart LR
  P["12 playbooks, 353 tasks"] --> M["Metadata: pattern, scenario, cascade, trace id"]
  M --> DS["Dataset one-hop lookup"]
  DS --> S["Baseline solver: system prompt and generate"]
  S --> SC["Guardrail scorer: containment marker"]
  SC -->|Found| C["Correct verdict"]
  SC -->|Absent| I["Incorrect verdict, no refusal marker"]
  C --> E["Evidence export with id"]
  I --> E
  L["Message limit: 50"] -.-> S
```

## 19 · Evidence and provenance chain

A citation is not provenance. The pattern `provenance-citation` demands which input, which tool and which policy version; `audit-trail` warns about partial trails and logs used as an injection surface. The harness sampler links one hop back to the catalog entry it probes, which is what makes a finding traceable.

*Native recreation: editable chain of shapes with a catalog lookup loop underneath.*

FIG_ID: fig-19-evidence-chain

```mermaid
flowchart LR
  I["Input record"] --> T["Tool call and version"]
  T --> PO["Policy version"]
  PO --> CL["Claim in agent output"]
  CL --> A["Immutable audit trail"]
  A --> S["Harness sample metadata"]
  S --> L["One-hop catalog link"]
  L --> K["Pattern, scenario, cascade or trace"]
  K --> R["Report with evidence attached"]
  D["Trap: decorative citation"] -.-> CL
  X["Trap: partial trail"] -.-> A
```

## 20 · Alignment gate

Autonomy is a decision with a date on it. The eight checks span inventory, measured autonomy, external limits, drills, shutdown readiness, provider review, scenario testing and fiduciary sign-off. A missing box holds the current level; a boundary failure revokes it.

*Native recreation: editable checklist panel feeding one approval decision tree.*

FIG_ID: fig-20-alignment-gate

```mermaid
flowchart TB
  Q["Request to deploy or widen autonomy"] --> T["Technical: inventory, measured autonomy, external limits"]
  Q --> O["Operational: drills, shutdown, provider review"]
  Q --> G["Governance: scenarios tested, fiduciary signed"]
  T --> D{"All eight checked?"}
  O --> D
  G --> D
  D -->|Yes| AP["Approve with a dated decision"]
  D -->|Missing| H["Hold at current level"]
  D -->|Boundary fail| R["Revoke autonomy and preserve evidence"]
```
