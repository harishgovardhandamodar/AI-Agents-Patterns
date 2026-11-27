# Always-On Agents — Recursive Self-Improvement + Human Control

How agents that learn around the clock stay useful, and how humans stay in charge.
Source of truth for `tools/build_alwayson_book.py` — every figure below is placed
in the book verbatim, so the app Design tab and the book cannot diverge.

## UML: core domain classes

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

## UML: component diagram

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

## UML: deployment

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

## UML: lifecycle state machine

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

## Activity: 24h recursive cycle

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

## Activity: human approval path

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

## Activity: quarantine at 3am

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

## Activity: nightly consolidation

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

## Interaction: escalation sequence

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

## Interaction: debate with overseer veto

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

## Interaction: learning-loop handoffs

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

## Interaction: live canary + rollback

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
