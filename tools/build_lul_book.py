#!/usr/bin/env python3
"""Build *Learning, Unlearning, Relearning with AI Agents* from the catalog.

Deterministic, stdlib only. Reads data/*.json (patterns, scenarios,
cascades, research landscapes), design/18-lul.md (3 Mermaid figures, placed
verbatim), and tools/lul_book_prose.py (original prose + chapter map), and
emits:

    book/LEARNING-UNLEARNING-RELEARNING.md
    book/learning-unlearning-relearning.html

PDF via: node tools/render_pdf.mjs book/learning-unlearning-relearning.html \
         book/Learning-Unlearning-Relearning.pdf "Learning, Unlearning, Relearning with AI Agents"

Fail-loud rules: every pattern/scenario id in CHAPTERS must resolve in the
catalog; every prose key in CHAPTERS and every council key must exist; all
placed figures must be present. Nothing is invented about the catalog.
"""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_book import CSS, HTML_SHELL, Doc, esc, inline_html, load_catalog
from lul_book_prose import PROSE, CHAPTERS, COUNCIL

ROOT = Path(__file__).resolve().parent.parent
_OUT = os.environ.get("BOOK_OUT_DIR")
BOOK_DIR = Path(_OUT).resolve() if _OUT else ROOT / "book"
MD_OUT = BOOK_DIR / "LEARNING-UNLEARNING-RELEARNING.md"
HTML_OUT = BOOK_DIR / "learning-unlearning-relearning.html"

BOOK_TITLE = "Learning, Unlearning, Relearning with AI Agents"
SUBTITLE = "A Skill-Security Playbook for Humans (and the Agents They Run)"
AUTHOR = "Harish Govardhan Damodar"
EDITION = "First edition — November 2026"

DESIGN = ROOT / "design" / "18-lul.md"
# figure index -> (chapter key, caption)
FIG_PLACE = [
    ("intro", 1, "The three buckets every job decomposes into — and where to migrate."),
    ("ch9", 0, "The learn–unlearn–relearn loop: scoped lessons, scheduled expiry, proven relearning."),
    ("ch24", 2, "The 90-day program: inventory and unlearn, learn scoped, relearn in public."),
]


def load_figs():
    text = DESIGN.read_text()
    blocks = re.findall(r"```mermaid\n(.*?)```", text, re.S)
    if len(blocks) < 3:
        sys.exit(f"build_lul: expected >=3 figures in {DESIGN}, got {len(blocks)}")
    return blocks


def main():
    cat = load_catalog()
    by_pat = {p["id"]: p for p in cat["patterns"]}
    by_scn = {s["id"]: s for s in cat["scenarios"]}
    figs = load_figs()

    # ---- validation ---------------------------------------------------- #
    pkeys = set(PROSE)
    for key, part, title, pats, scns in CHAPTERS:
        if key not in pkeys:
            sys.exit(f"build_lul: no prose for chapter `{key}`")
        for pid in pats:
            if pid not in by_pat:
                sys.exit(f"build_lul: pattern `{pid}` (ch {key}) not in catalog")
        for sid in scns:
            if sid not in by_scn:
                sys.exit(f"build_lul: scenario `{sid}` (ch {key}) not in catalog")
    for key, _, _, _, _ in CHAPTERS:
        if key != "preface" and key not in COUNCIL:
            sys.exit(f"build_lul: no council for `{key}`")
    for key, idx, _ in FIG_PLACE:
        if idx >= len(figs):
            sys.exit(f"build_lul: figure {idx} missing for `{key}`")

    sl_land = json.loads((ROOT / "data" / "sl_landscape.json").read_text())
    rl_land = json.loads((ROOT / "data" / "rl_landscape.json").read_text())
    n_sl = len(sl_land.get("works", []))
    n_rl = len(rl_land.get("works", []))

    entries = []
    doc, body = Doc(), Doc()

    def h(level, text, cls=""):
        return body.heading(level, text, cls)

    # ---- front matter -------------------------------------------------- #
    doc.title_page(BOOK_TITLE, SUBTITLE, AUTHOR, EDITION)
    doc.p(
        f"An adaptation in structure and spirit of the learning/unlearning/relearning tradition, "
        f"written originally for the operators of AI agents. Built on {len(cat['patterns'])} patterns, "
        f"{len(cat['scenarios'])} scenarios and {len(cat['cascades'])} cascades, plus a research "
        f"landscape of {n_sl} self-learning and {n_rl} reinforcement-learning works. Generated from "
        f"the catalog and design figures; nothing hand-typed from memory, nothing copied from any published book."
    )
    doc.pagebreak()

    entries.append(("front", "Preface", h(1, "Preface")))
    for para in PROSE["preface"]:
        body.p(para)

    # ---- chapters ------------------------------------------------------ #
    n_ch = [0]
    last_part = [None]

    def CH(title):
        n_ch[0] += 1
        aid = h(2, f"Chapter {n_ch[0]}: {title}", cls="chapter")
        entries.append(("chapter", f"Chapter {n_ch[0]} · {title}", aid))
        return aid

    fig_by_key = {}
    for key, idx, cap in FIG_PLACE:
        fig_by_key[key] = (figs[idx], cap)

    for key, part, title, pats, scns in CHAPTERS:
        if key == "preface":
            continue
        if part != last_part[0]:
            body.chapter_break()
            entries.append(("part", part, h(1, part)))
            last_part[0] = part
        if part is None:
            entries.append(("front", title, h(1, title)))
        else:
            CH(title)
        for para in PROSE[key]:
            body.p(para)
        if key in fig_by_key:
            src, cap = fig_by_key[key]
            body.mermaid(src, cap)
        if pats or scns:
            body.m("**Catalog bridge.**")
            body.m()
            for pid in pats:
                p = by_pat[pid]
                line = f"- Pattern `{pid}` — **{p['name']}**: {p.get('summary', '')}"
                body.m(line)
                body.h(f"<p>{inline_html(line)}</p>")
            for sid in scns:
                s = by_scn[sid]
                line = f"- Scenario `{sid}` — **{s['title']}** ({s.get('domain', '')}, {s.get('severity', '')})"
                body.m(line)
                body.h(f"<p>{inline_html(line)}</p>")
            body.m()
        if key in COUNCIL:
            body.m("**Council reading.**")
            body.m()
            for role, text in COUNCIL[key]:
                body.m(f"- **{role}:** {text}")
            body.m()
            body.h("<p><b>Council reading.</b></p><ul>" + "".join(
                f"<li><b>{esc(r)}:</b> {inline_html(t)}</li>" for r, t in COUNCIL[key]) + "</ul>")

    # ---- back matter ---------------------------------------------------- #
    body.chapter_break()
    entries.append(("back", "Appendix A: Artifacts used", h(1, "Appendix A: Artifacts used")))
    body.p(
        f"This book stands on the repository's collected artifacts, all computed at build time: "
        f"{len(cat['patterns'])} catalog patterns across "
        f"{len({p.get('cat', '') for p in cat['patterns']})} categories, {len(cat['scenarios'])} failure "
        f"scenarios across {len({s.get('domain', '') for s in cat['scenarios']})} domains, "
        f"{len(cat['cascades'])} composition cascades, {n_sl} verified self-learning works and {n_rl} "
        f"reinforcement-learning works in the research graphs, and the Explainer tab's live toy "
        f"transformer — whose tuned presets turn 'the cat sat on the' into 'mat' and "
        f"'agent uses tools to' into 'act', the running demonstration that scoped learning with "
        f"verification beats scale without it."
    )
    rows = []
    for key, part, title, pats, scns in CHAPTERS:
        if part is None:
            continue
        rows.append([title, ", ".join(f"`{p}`" for p in pats) or "—",
                     ", ".join(f"`{s}`" for s in scns) or "—"])
    body.table(["Chapter", "Patterns", "Scenarios"], rows,
               caption="Every chapter's catalog bridge — all ids validated at build time.")
    entries.append(("back", "Appendix B: How this book was built", h(1, "Appendix B: How this book was built")))
    body.p(
        "Generated by tools/build_lul_book.py from data/*.json, design/18-lul.md figures, and "
        "tools/lul_book_prose.py — original prose written for this book, catalog records quoted "
        "by id, counts computed at build time. The build fails if any mapped id leaves the catalog, "
        "any prose or council key is missing, or any placed figure goes missing. HTML via the shared "
        "shell; PDF via the two-pass typesetter with vendored Mermaid. A humanized edition "
        "(section-by-section expansion by qwen3.8:27b on Axiom) ships separately under Books/Humanized/ "
        "with its own provenance record."
    )
    body.heading(1, "Conclusion")
    entries.append(("back", "Conclusion", "conclusion"))
    body.p(
        "Learn deliberately, unlearn on schedule, relearn in public. Scope every lesson, expire every "
        "habit, verify every gain against a holdout. The earthquake does not negotiate — but it does "
        "reward the intentional. One step at a time, and never the same step twice."
    )

    # ---- assembly ------------------------------------------------------ #
    seen = {}
    for k, l, t in entries:
        seen[t] = seen.get(t, 0) + 1
    dupes = [t for t, n in seen.items() if n != 1]
    if dupes:
        sys.exit(f"build_lul: dup targets {dupes}")

    def toc_line(label, target):
        doc.raw_html(f'<li><a href="#{target}"><span class="t">{esc(label)}</span><span class="dots"></span>'
                     f'<span class="pg" data-pg="{target}">000</span></a></li>')

    doc.heading(1, "Contents")
    doc.raw_html('<nav class="toc">')
    doc.raw_html("<ul>")
    for k, l, t in entries:
        if k == "front":
            toc_line(l, t)
    doc.raw_html("</ul>")
    for i, (k, l, t) in enumerate(entries):
        if k != "part":
            continue
        doc.raw_html(f'<div class="toc-part"><a href="#{t}"><span class="t">{esc(l)}</span>'
                     f'<span class="dots"></span><span class="pg" data-pg="{t}">000</span></a></div>')
        doc.raw_html("<ul>")
        for k2, l2, t2 in entries[i + 1:]:
            if k2 != "chapter":
                break
            toc_line(l2, t2)
        doc.raw_html("</ul>")
    doc.raw_html("<ul>")
    for k, l, t in entries:
        if k == "back":
            toc_line(l, t)
    doc.raw_html("</ul>")
    doc.raw_html("</nav>")
    doc.m("**Contents**")
    doc.m()
    for k, l, t in entries:
        if k == "front":
            doc.m(f"- {l}")
    doc.m()
    for k, l, t in entries:
        if k == "part":
            doc.m(f"- {l}")
        elif k == "chapter":
            doc.m(f"  - {l}")
    doc.m()
    for k, l, t in entries:
        if k == "back":
            doc.m(f"- {l}")
    doc.m()
    doc.md.extend(body.md)
    doc.html.extend(body.html)

    BOOK_DIR.mkdir(exist_ok=True)
    md = doc.render()
    MD_OUT.write_text(md)
    HTML_OUT.write_text(HTML_SHELL.format(title=esc(BOOK_TITLE), css=CSS, body="\n".join(doc.html)))
    print(f"wrote {MD_OUT.relative_to(ROOT)} ({len(md.splitlines())} lines)")
    print(f"wrote {HTML_OUT.relative_to(ROOT)}")
    print(f"book: {len(entries)} headings ({n_ch[0]} chapters), {md.count('```mermaid')} diagrams")


if __name__ == "__main__":
    main()
