# Learning, Unlearning, Relearning — Design Figures

Source of truth for `tools/build_lul_book.py`. Three Mermaid figures placed
verbatim in the book so the Design tab and the book cannot diverge.

## The LUL loop

```mermaid
flowchart TB
  L["LEARN<br/>scoped lessons<br/>one task family"]
  U["UNLEARN<br/>expiry + sunset<br/>retire one practice"]
  R["RELEARN<br/>holdout test<br/>prove it survived"]
  V["EVALUATE<br/>plasticity · forgetting<br/>stability"]
  L --> U --> R --> V --> L
```

## Task buckets

```mermaid
flowchart LR
  J["Your job<br/>bundle of tasks"] --> M["Machine-only<br/>pattern · recall · format"]
  J --> H["Human-only<br/>accountability · context<br/>moral consequence"]
  J --> MID["Middle band<br/>human + machine<br/>checks each other"]
  MID --> G["Migrate here<br/>then upward"]
```

## The 90-day plan

```mermaid
flowchart TB
  D1["Days 1–30 · Inventory + unlearn<br/>task audit · retire one practice<br/>gate the riskiest workflow"]
  D2["Days 31–60 · Learn scoped<br/>one task family · baseline first<br/>lessons fenced + dated"]
  D3["Days 61–90 · Relearn in public<br/>holdout test · teach once<br/>written review"]
  D1 --> D2 --> D3
```
