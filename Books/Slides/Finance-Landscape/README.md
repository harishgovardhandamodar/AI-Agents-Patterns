# AI Agents in Finance & Global Finance — landscape presentation pack

Two-stage, reproducible deck built from this repository's catalog and experiment evidence.

## Stage 1 — Mermaid batch (source of truth)

- Source: `design/22-finance-landscape.md`
- Human-readable render: `LANDSCAPE.html`
- Print companion: `LANDSCAPE.pdf`
- Speaker notes: `MERMAID_NOTES.json`

Run `npm run book:landscape` — 25 rendered slides, 20/20 Mermaid diagrams.
Every diagram is authored in Mermaid first and rendered offline; the `FIG_ID:`
markers make each figure mappable to stage 2.

## Stage 2 — native PowerPoint rebuild

- Deck: `Finance-Landscape.pptx`
- Speaker notes: `NOTES.json`
- Provenance: `Finance-Landscape.provenance.json`

Run `npm run book:landscape-pptx` — 60 slides, 20 native shape diagrams,
12 native charts, 60 speaker notes. This rebuild never embeds a screenshot:
flow diagrams become editable PowerPoint shapes and quantitative figures become
native `add_chart()` objects. Slides include live MAP / part navigation buttons
and a back-to-map control on every slide.

All numbers are either catalog counts computed from `data/*.json` or outputs of
this repository's own experiments. Nothing is presented as market data.
