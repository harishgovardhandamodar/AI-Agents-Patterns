# Global Finance Swarms — Design Figures

Source of truth for tools/build_gfs_book.py. Thirteen static Mermaid figures, placed verbatim in order.

## Swarm anatomy

```mermaid
flowchart TB
  FM["One foundation model<br/>shared by every role"]
  FM --> SUP["Supervisor<br/>task and stop authority"]
  FM --> RES["Researcher<br/>feeds and notes"]
  FM --> RSK["Risk agent<br/>limits and suitability"]
  FM --> EXE["Execution agent<br/>orders and venues"]
  RES --> MEM["Shared memory<br/>notes and proposals"]
  MEM --> RSK
  RSK --> FG{"Fiduciary gate<br/>mandate and limits"}
  FG -->|Pass| EXE
  FG -->|Block| HOLD["Hold with evidence log"]
  SUP -.->|can halt| EXE
```

## Topologies

```mermaid
flowchart TB
  subgraph T1["Supervisor and workers"]
    C1["Control sits with supervisor"] --> W1["Worker one"]
    C1 --> W2["Worker two"]
  end
  subgraph T2["Handoff swarm"]
    C2["Control sits with current holder"] --> H1["Phase one"] --> H2["Phase two"]
  end
  subgraph T3["Blackboard"]
    C3["Control sits with shared board"] --> B1["Write note"]
    C3 --> B2["Read note"]
  end
  subgraph T4["Debate council and consensus"]
    C4["Control sits with quorum rule"] --> D1["Advocate"]
    C4 --> D2["Skeptic"]
  end
```

## Contagion chain

```mermaid
flowchart LR
  P["Poisoned research note<br/>injected text or feed"] --> M["Shared memory<br/>retrieved by peers"]
  M --> Q["Quorum vote<br/>peers repeat the claim"]
  Q --> E["Execution<br/>order or transfer"]
  P -.-> D1["Detect at intake<br/>provenance check"]
  M -.-> D2["Detect at recall<br/>source trust score"]
  Q -.-> D3["Detect at vote<br/>independent review"]
  E -.-> D4["Detect at gate<br/>hard limit"]
```

## Alignment drift

```mermaid
flowchart LR
  O["Stated objective<br/>client outcome"] --> M["Proxy metric<br/>measurable target"]
  M --> A["Agent optimizes<br/>for the metric"]
  A --> G["Metric looks good<br/>dashboard green"]
  G -->|reinforces| A
  A -->|side effect| D["Objective decays<br/>real value falls"]
  D --> R["Re-anchor<br/>restate objective<br/>retest against reality"]
  R --> M
```

## Adversarial ingress map

```mermaid
flowchart LR
  F["External feeds<br/>news and vendor mail"] --> B["Agent boundary check<br/>provenance and scope"]
  T["Tool output<br/>API and browser"] --> B
  M["Shared memory<br/>notes and history"] --> B
  D["Delegation messages<br/>peer to peer"] --> B
  H["Human approval channel<br/>ticket and chat"] --> B
  B -->|Pass| IN["Trusted context"]
  B -->|Fail| OUT["Reject and preserve evidence"]
```

## Sybil quorum capture

```mermaid
flowchart TB
  subgraph BAD["Spoofable quorum"]
    A["One adversary"] --> P1["Persona one"]
    A --> P2["Persona two"]
    A --> P3["Persona three"]
    P1 & P2 & P3 --> V["Vote captured<br/>three votes one will"]
  end
  subgraph GOOD["Identity-bound quorum"]
    K1["Verified human one"] --> W["Signed vote"]
    K2["Verified device two"] --> W
    K3["Verified service three"] --> W
    W --> C["Distinct principals<br/>capture needs three breaches"]
  end
```

## Global finance clock

```mermaid
sequenceDiagram
  autonumber
  participant E as EMEA desk
  participant S as Shared state store
  participant A as Americas desk
  participant P as APAC desk
  E->>S: commit ledger and open risks
  E->>A: handoff checklist
  A->>S: read live swarm state
  A->>S: append decisions and alerts
  A->>P: handoff checklist
  P->>S: read live swarm state
  P->>S: append decisions and alerts
  S-->>E: next shift sees one history
```

## Rogue signals

```mermaid
flowchart TB
  T["Anomalous tool call"] --> D["Rogue detector<br/>correlate signals"]
  C["Credential use<br/>off hours or new scope"] --> D
  O["Objective deviation<br/>drift from mandate"] --> D
  D --> Q{"Benign exception?"}
  Q -->|Yes| L["Log with reason<br/>keep agent active"]
  Q -->|No| Z["Quarantine agent<br/>freeze credentials"]
  Z --> N["Notify owner<br/>retain evidence"]
```

## Isolation boundaries

```mermaid
flowchart TB
  subgraph W["External world"]
    X["Feeds and counterparties"]
    subgraph EX["Execution plane"]
      E["Executor and venues"]
      subgraph AG["Agent plane"]
        A["Planner and reviewer"]
        subgraph DA["Data plane"]
          D["Curated data and memory"]
        end
      end
    end
  end
  X -->|ingress gate| D
  D -->|read gate| A
  A -->|fiduciary gate| E
  E -->|egress gate| X
```

## Quorum and dissent

```mermaid
flowchart LR
  P["Proposed action"] --> R["Independent reviewers<br/>separate context"]
  R --> M["Majority verdict"]
  R --> DC["Dissent channel<br/>minority preserved"]
  DC --> T{"Threshold met<br/>and dissent answered?"}
  M --> T
  T -->|Yes| X["Execute with audit"]
  T -->|No| H["Hold for human review"]
```

## Circuit breaker sequence

```mermaid
sequenceDiagram
  autonumber
  participant X as Execution agent
  participant B as Breaker outside agent
  participant L as Hard limit policy
  participant O as Owner
  participant V as Evidence log
  X->>B: request action
  B->>L: check hard limit
  L-->>B: limit breached
  B-->>X: blocked with reason
  B->>O: alert owner
  B->>V: log request and reason
```

## Quarantine workflow

```mermaid
stateDiagram-v2
  [*] --> Active
  Active --> Suspected: rogue signal
  Suspected --> Quarantined: freeze and retain evidence
  state "Replayed in shadow" as Shadow
  Quarantined --> Shadow: replay in shadow
  Shadow --> Cleared: no harm found
  Shadow --> Ejected: harm confirmed
  Cleared --> Active: restore with limits
  Ejected --> [*]
  note right of Quarantined
    retain evidence
    keep credentials frozen
  end note
```

## Alignment gate

```mermaid
flowchart TB
  G["Autonomy gate<br/>eight checks"] --> Q1["[ ] 01 Inventory"]
  Q1 --> Q2["[ ] 02 Measured autonomy"]
  Q2 --> Q3["[ ] 03 External limits"]
  Q3 --> Q4["[ ] 04 Drills passed"]
  Q4 --> Q5["[ ] 05 Shutdown ready"]
  Q5 --> Q6["[ ] 06 Provider reviewed"]
  Q6 --> Q7["[ ] 07 Scenarios tested"]
  Q7 --> Q8["[ ] 08 Fiduciary signed"]
  Q8 --> D{"All boxes checked?"}
  D -->|Yes| A["Approve with date"]
  D -->|Missing| H["Hold at current level"]
  D -->|Boundary fail| R["Revoke autonomy"]
```
