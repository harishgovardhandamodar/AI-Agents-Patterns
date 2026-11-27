# Agentic Finance — Design Figures

Source of truth for `tools/build_agfin_book.py`. Twelve static Mermaid figures
placed verbatim (two computed charts are generated at build time from catalog
counts and placed alongside them).

## Rebalance workflow

```mermaid
sequenceDiagram
  autonumber
  participant M as Monitor
  participant R as Recommender
  participant E as Executor
  participant L as Ledger
  M->>R: exposures vs target
  R->>E: trade list inside limits
  E->>L: fills + receipts
  L-->>M: positions updated
```

## Herding

```mermaid
flowchart TB
  S["One shared model<br/>many firms"] --> I["Same reading<br/>of the same news"]
  I --> O["Correlated orders<br/>before any ticket prints"]
  O --> ST["Stress reveals it<br/>history never showed it"]
```

## Dependency chain

```mermaid
flowchart TB
  MO["Foundation model"] --> DA["Market data"]
  DA --> TO["Analytical tools"]
  TO --> VE["Execution venue"]
  VE --> TR["Trading"]
  VE --> RI["Risk"]
  VE --> CO["Compliance"]
  MO -.->|one stale input| TR
```

## Validation drift

```mermaid
flowchart LR
  PV["Pinned vintage<br/>tested + approved"] --> C["Compare overlap<br/>same day · same book"]
  NV["New vintage<br/>provider shipped"] --> C
  C --> D{"Overlap acceptable?"}
  D -->|Yes| A["Adopt + log"]
  D -->|No| H["Hold + escalate"]
```

## Accountability diffusion

```mermaid
flowchart TB
  A["Action with losses"] --> Q{"Who decided?"}
  Q --> I["Institution"]
  Q --> P["Provider"]
  Q --> C["Cloud + data"]
  Q --> D["Designer"]
  I & P & C & D --> G["Gap unless named<br/>before launch"]
```

## Deskilling ladder

```mermaid
flowchart TB
  J["Junior work automated<br/>valuation · triage · drafting"] --> R["Reviewer never did the work"]
  R --> O["Oversight without substance<br/>rubber stamp at speed"]
  O --> F["Failure discovered<br/>by the loss, not the review"]
```

## Autonomy levels

```mermaid
flowchart LR
  L1["L1 · Advisory<br/>recommends only"] --> L2["L2 · Approved execution<br/>human signs first"]
  L2 --> L3["L3 · Inside limits<br/>acts, humans watch"]
  L3 --> L4["L4 · Broad discretion<br/>validate + monitor + kill-switch"]
```

## Trust boundaries

```mermaid
flowchart TB
  IN["Anything the agent reads<br/>data · tool output · handoff"] --> V["Validated interface<br/>provenance + format"]
  V --> P["Least privilege<br/>narrowest grant"]
  P --> S["Stop safely<br/>preserve evidence · alert human"]
```

## Canary test

```mermaid
sequenceDiagram
  autonumber
  participant P as Production
  participant K as Pinned vintage
  participant C as Comparator
  participant H as Human
  P->>C: trade list A
  K->>C: trade list B
  C->>C: overlap + exposure drift
  C->>H: breach or clear
```

## Fiduciary gate

```mermaid
flowchart TB
  T["Proposed action"] --> S["Suitability + mandate<br/>checked BEFORE execution"]
  S -->|Pass| X["Execute + full audit trail"]
  S -->|Block| R["Log + review pattern<br/>recurring block = misconfig"]
```

## Eight-question gate

```mermaid
flowchart TB
  Q["Deploy or widen autonomy?"] --> A["8 questions<br/>inventory · measured autonomy<br/>external limits · drills<br/>shutdown · providers<br/>scenarios · fiduciary"]
  A -->|All yes| G["Proceed, dated"]
  A -->|Any no| H["Hold at current level"]
  A -->|Boundary fail| R["Reduce autonomy"]
```

## Three properties

```mermaid
flowchart TB
  E["Autonomous execution<br/>acts without asking"]
  M["Multistep propagation<br/>output becomes input"]
  C["Common architecture<br/>same model everywhere"]
  E & M & C --> G["The gap<br/>each literature covers one<br/>their interaction is missed"]
```
