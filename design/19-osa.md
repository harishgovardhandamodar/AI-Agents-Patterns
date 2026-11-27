# Staying Ahead with AI Agents — Design Figures

Source of truth for `tools/build_osa_book.py`. Twelve static Mermaid figures
placed verbatim (two computed pies are generated at build time from catalog
counts and placed alongside them).

## Task buckets

```mermaid
flowchart LR
  J["A job<br/>a bundle of tasks"] --> M["Machine-only<br/>match · recall · format"]
  J --> H["Human-only<br/>accountability · ambiguity<br/>consequence"]
  J --> MID["Middle band<br/>each checks the other"]
  MID --> G["Move here first<br/>then upward"]
```

## Chessboard

```mermaid
flowchart TB
  F["First half<br/>feels linear<br/>plan in years"] --> S["Second half<br/>feels like ambush<br/>plan in quarters"]
  S --> P["Position for the slope<br/>not the endpoint"]
```

## Two systems

```mermaid
flowchart LR
  S1["System 1<br/>fast · pattern · automatic<br/>machines excel"] --> C["Compete here and lose"]
  S2["System 2<br/>slow · judgment · ambiguity<br/>humans hold the edge"] --> W["Compete HERE"]
```

## Eisenhower quadrants

```mermaid
flowchart TB
  subgraph U["Important"]
    Q1["Q1 · Do first<br/>urgent + important"]
    Q2["Q2 · Schedule<br/>not urgent + important<br/>growth lives here"]
  end
  subgraph N["Not important"]
    Q3["Q3 · Delegate<br/>urgent, less important"]
    Q4["Q4 · Delete<br/>neither"]
  end
```

## Unknowns matrix

```mermaid
flowchart TB
  subgraph K["Known to you"]
    KK["Known knowns<br/>retrieve at scale"]
    KU["Known unknowns<br/>explore on purpose"]
  end
  subgraph UN["Unknown to you"]
    UK["Unknown knowns<br/>tacit skill"]
    UU["Unknown unknowns<br/>the blind quadrant<br/>make it visible"]
  end
```

## Centaur loop

```mermaid
flowchart LR
  D["Delegate<br/>draft · research<br/>scaffold"] --> I["Inspect<br/>assumptions<br/>logic"]
  I --> C["Correct<br/>context · tone<br/>framing"]
  C --> M["Improve<br/>raise the bar"]
  M --> D
```

## Three layers

```mermaid
flowchart TB
  E["Execution<br/>machine-strong"]
  V["Evaluation<br/>hybrid · tests that fail"]
  A["Accountability<br/>human · named owner"]
  E --> V --> A
```

## Thinking stack

```mermaid
flowchart LR
  M["Math<br/>sanity-check"] --> EST["Estimation<br/>+ anomaly detection"]
  P["Patterns<br/>break-aware"] --> ST["Story<br/>insight that sticks"]
  C["Communication<br/>alignment"] --> US["Usability<br/>systems that need no manual"]
  D["Design<br/>why-shaped"] --> CO["Constraints<br/>optimized for the user"]
  EST & ST & US & CO --> T["Thinking stack"]
```

## Feedback loops

```mermaid
flowchart TB
  R["Reinforcing loop<br/>more → more<br/>echo chambers<br/>gamed metrics"] --> W["Watch: direction"]
  B["Balancing loop<br/>more → less<br/>budgets · gates<br/>reviews"] --> S["Watch: stability"]
  W & S --> G["Second-order thinking<br/>always"]
```

## LUL loop

```mermaid
flowchart TB
  L["LEARN<br/>scoped · fenced<br/>one family"]
  U["UNLEARN<br/>expiry dates<br/>sunset rites"]
  R["RELEARN<br/>holdouts<br/>public proof"]
  L --> U --> R --> L
```

## Ninety days

```mermaid
flowchart LR
  A["Days 1–30<br/>inventory<br/>retire one practice<br/>gate top risk"]
  B["Days 31–60<br/>one family<br/>baseline → remeasure<br/>dated lessons"]
  C["Days 61–90<br/>holdout test<br/>teach once<br/>written review"]
  A --> B --> C
```

## Five-second audit

```mermaid
flowchart TB
  Q["List this week's recurring decisions"] --> F{"Decidable in ≤5 seconds?"}
  F -->|Yes| A["Scheduled for automation<br/>move up the stack"]
  F -->|No| K["Judgment work<br/>protect and deepen"]
```
