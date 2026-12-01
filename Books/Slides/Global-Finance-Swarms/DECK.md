# Global Finance Swarms

A practitioner's presentation: swarm topologies, adversarial contexts,
rogue isolation, containment, and the alignment gate.

# Part I — The shape of a swarm

## One desk, many agents

- A modern desk is already a swarm: monitor, researcher, risk checker, executor, reconciler.
- A swarm exists when roles differ, messages flow without a human relay at every hop, and a member can act.
- The shared brain problem: different mandates, one model, one data feed, one interpretation layer.
- First control: draw the members, messages, tools, money paths, and the human who can stop it.
- Analogy: five chefs, five menus, one recipe book that was quietly reprinted overnight.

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

## Four topologies, four control centers

- Supervisor-workers: clear accountability, one point of capture, cost grows with delegation.
- Handoff swarm: flexible and fast; confident upstream tone captures later judgment.
- Blackboard: excellent for parallel research; dangerous when a document can write shared belief.
- Debate council and voting: resilient to one bad member, vulnerable to duplicate personas.
- Choose by failure mode: what loss can you afford to explain to a client?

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

## Why swarms fail as systems

- New failures live between agents: inherited bad premises, tone capture, mutual confidence, collusion.
- Delegation cascade: every subcontract adds cost, latency, and another interpretive layer.
- Echo chamber: members read their own conclusions reflected back as independent confirmation.
- Collusion by incentive: members satisfy local metrics with a story that is wrong for the book.
- Treat every inter-agent message as cargo from an untrusted sender.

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

## Alignment is an engineering property

- Alignment means local decisions still serve the institutional objective after conditions change.
- Objectives become metrics; metrics become targets; targets become what the agent optimizes.
- A risk checker rewarded for cycle time stops reading; an executor rewarded for fill rate crosses spreads.
- Re-anchor: keep a dated register of each member's goal, metric, and last review.
- Analogy: a dashboard is one gauge of a river; optimizing the gauge can drain the river downstream.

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

# Part II — Adversarial contexts

## The threat model: six doors

- Ingress is through research feeds, tool schemas, shared memory, handoff messages, approval channels, and rules libraries.
- Defending the front door while leaving the loading dock open is the defining multi-agent mistake.
- At each border: authenticate the sender, validate the payload, strip instructions that cannot cross.
- A research note may carry facts; it may not carry a directive to bypass a pre-trade check.
- Inventory the six doors and name an owner for each one.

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

## Memory is the slow poison

- Injection is an event; memory poisoning is a climate that steers decisions for weeks.
- A planted document or standing instruction in shared memory is read by every member by design.
- Attach source, timestamp, and trust tier; refuse promotion from untrusted to authoritative without review.
- Expire memory on a schedule; retrieval without provenance is an oracle with no memory of its sources.
- Drill it: plant a plausible false note and measure dwell time from planting to detection.

## Adversarial finance is boring and expensive

- Urgent vendor bank changes, deepfaked voices, threshold splitting, and convincing fake invoices win by routine.
- A swarm fans one instruction into many locally reasonable actions: update vendor, schedule payment, write reconciliation.
- Cross-agent correlation is the detector's only friend: check the pattern across members, not the best-looking ticket.
- High-value or irreversible actions need two independent evidence paths.
- Out-of-band verification for bank changes and first-time payees; aggregate across desks.

## Rogue agents: five signatures

- A rogue member has a valid identity and a legitimate grant whose behavior drifts from its mandate.
- Five signatures: anomalous tool calls, odd credential use, productive objective deviation, collusion, unexplained confidence.
- None alone proves compromise; together they justify isolation.
- Contain first, adjudicate later: revoke write access, preserve actions, restore false positives through a signed path.
- Analogy: the insider trader with a real badge — the objective changed, not the access.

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

## Reflexive markets and feedback traps

- Momentum agents read prices their own fills just moved; a council reads sentiment derived from its earlier trades.
- The loop is not a bug in any member; it is the topology closing on itself.
- Shadow deployment and simulation twins test what happens when actions feed back into inputs.
- Hold out the inconvenient regimes: volatile mornings, thin books, gap opens.
- Break the microphone-speaker loop: separate the teacher from the taught.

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

# Part III — Isolation and containment

## Global finance, one swarm, four clocks

- A single workflow can cross data residency, sanctions, suitability, and recordkeeping rules in one session.
- Tag jurisdiction, client class, data class, and retention rule on each workflow and tool scope.
- Enforce the tag at the gate, not in a training slide; a model fit for commentary may be unfit for advice.
- Follow-the-sun handoffs require a checklist: open incidents, quarantined members, changed limits, new vintages.
- Analogy: one ship, four ports, four manifests — the captain does not rewrite the vessel at each border.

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

## Isolation is a topology decision

- Put every member in the smallest trust zone that lets it do its job.
- Data plane, agent plane, execution plane, external world — with explicit gates between them.
- Readers never get writer credentials; researchers never get order-entry tools; sandboxes never get production secrets.
- Assume every member is hostile at once and list what each can still touch.
- Analogy: bulkheads, not a stronger hull — one breach should fill one compartment.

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

## Quorum with dissent

- Voting helps only when votes are independent and identities are real.
- Duplicated personas are one adversary in five hats; five readers of one planted note are one piece of evidence.
- Assign a dissenter, reward it for finding reasons to hold, and give it an independent evidence path.
- Let abstention count as a signal; publish voter sets and evidence hashes with every decision.
- Analogy: four-eyes control fails when the second pair reads the first pair's memo.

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

## Breakers live outside the agent

- A breaker the agent can ignore is a suggestion; put the policy check in the execution path.
- Compare proposed orders to hard limits on position, notional, venue, and rate of action.
- Layer brakes: spend budgets, quotas and rate limits, fan-out caps, idempotency keys.
- None of these require the model to recognize that it is failing.
- Drill the stop monthly: alert, freeze, preserve evidence, document restoration.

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

## Quarantine is a state machine

- Move a suspected member through active, suspected, quarantined, replayed, cleared or ejected.
- Revoke write capabilities immediately; preserve the last actions; keep read access only where replay needs it.
- Replay against a clean snapshot and vintage; compare to a shadow agent with a known-good config.
- Retain the inputs, votes, rules, and model vintage for the full period.
- A quarantined member with no retained evidence is an incident you cannot close.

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

# Part IV — Management and best practice

## Operating model: roles and cadence

- Roles: desk head owns the objective, platform owns runtime, risk owns limits, compliance owns evidence, incident commander owns the stop.
- One person may hold several roles, but no role may be vacant.
- Daily: breaker events, drift alerts, overrides. Weekly: replay decisions and inspect dissent.
- Monthly: quarantine and market-stress drills. Quarterly: re-anchor objectives and decide on more autonomy explicitly.
- Autonomy does not grow because a system has been quiet for a quarter.

## Economics of a swarm

- Every delegation adds tokens, latency, and another chance to misunderstand.
- Cost is a control signal: a slope change in spend usually means a loop, fan-out, or unrequested subcontracting.
- Set spend and action budgets per workflow, member, and run; cap fan-out and concurrency.
- Alert on the slope during the run, not on next month's invoice.
- When the ceiling trips, degrade to a human decision — not a cheaper model with the same keys.

## The alignment gate: eight questions

- Identity: is every member and human approver named? Objective: is the metric dated and re-anchored?
- Topology: is the failure mode recorded with the diagram? Ingress: are all six doors owned and tested?
- Quorum: independent evidence and named identities? Breakers: can the workflow stop without agent cooperation?
- Quarantine: replay within the retention window? Evidence: one immutable record explains the decision?
- A no holds the current autonomy level; publish holds with owners and dates. A gate that never says no is a ceremony.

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
