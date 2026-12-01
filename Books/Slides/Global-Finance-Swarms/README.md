# Global Finance Swarms — presentation pack

Interactive companion to `book/GLOBAL-FINANCE-SWARMS.md` and
`Books/Humanized/GLOBAL-FINANCE-SWARMS.md`.

| File | What it is |
|---|---|
| `DECK.md` | Authored slide source: 17 content slides in 4 parts, bullets and 13 canonical Mermaid figures |
| `DECK.html` | Widescreen 16:9 interactive deck — keyboard arrows/space, clickable progress, print handout mode (`N` toggles notes) |
| `DECK.pdf` | Print companion, one slide per page |
| `Global-Finance-Swarms.pptx` | PowerPoint: 26 slides, diagram screenshots, speaker notes on every slide |
| `NOTES.json` | Speaker notes keyed by section id |
| `SECTIONS.json` | Section dump used by the PPTX pipeline |
| `shots/` | Per-slide diagram screenshots embedded in the PPTX |

Rebuild from source:

```bash
npm run book:gfs-deck
python3 tools/build_slides.py --dump-sections Books/Slides/Global-Finance-Swarms/DECK.md Books/Slides/Global-Finance-Swarms/SECTIONS.json
python3 tools/build_slides.py Books/Slides/Global-Finance-Swarms/DECK.md Books/Slides/Global-Finance-Swarms/NOTES.json Books/Slides/Global-Finance-Swarms/DECK.html --course "Global Finance Swarms" --pdf
python3 tools/build_pptx.py Books/Slides/Global-Finance-Swarms/SECTIONS.json Books/Slides/Global-Finance-Swarms/NOTES.json Books/Slides/Global-Finance-Swarms/DECK.html Books/Slides/Global-Finance-Swarms/Global-Finance-Swarms.pptx --course "Global Finance Swarms" --shots Books/Slides/Global-Finance-Swarms/shots
```

All prose is original to this repository; figures come verbatim from `design/21-gfs.md`.
