#!/usr/bin/env python3
"""Build *Agentic Finance — Emerging Risks and the Autonomy Gate*.

Deterministic, stdlib only. Reads data/*.json (patterns, scenarios,
cascades), design/20-agfin.md (12 static Mermaid figures, placed verbatim),
and tools/agfin_book_prose.py (original prose + chapter map), and emits:

    book/AGENTIC-FINANCE.md
    book/agentic-finance.html

PDF via: node tools/render_pdf.mjs book/agentic-finance.html \
         book/Agentic-Finance.pdf "Agentic Finance"

Fail-loud rules: every pattern/scenario id in CHAPTERS must resolve in the
catalog; every prose/council key must exist; all placed figures present; the
two charts are computed from live counts (never hand-typed). Nothing is
copied from any published article.
"""
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_book import CSS, HTML_SHELL, Doc, esc, inline_html, load_catalog
from agfin_book_prose import PROSE, CHAPTERS, COUNCIL

ROOT = Path(__file__).resolve().parent.parent
_OUT = os.environ.get("BOOK_OUT_DIR")
BOOK_DIR = Path(_OUT).resolve() if _OUT else ROOT / "book"
MD_OUT = BOOK_DIR / "AGENTIC-FINANCE.md"
HTML_OUT = BOOK_DIR / "agentic-finance.html"

BOOK_TITLE = "Agentic Finance"
SUBTITLE = "Emerging Risks and the Autonomy Gate — A Practitioner's Companion"
AUTHOR = "Harish Govardhan Damodar"
EDITION = "First edition — November 2026"

DESIGN = ROOT / "design" / "20-agfin.md"
FIG_PLACE = {
    "ch1": [0],
    "ch3": [1],
    "ch4": [2],
    "ch5": [3],
    "ch6": [4],
    "ch7": [5],
    "ch10": [6],
    "ch11": [7],
    "ch12": [8],
    "ch13": [9],
    "ch15": [10],
    "ch2": [11],
}
FIG_CAPS = [
    "The 3am rebalance: monitor, recommend, execute — one shared model underneath.",
    "One shared model, many mandates: correlation before any ticket prints.",
    "One stale input can hit trading, risk, and compliance together.",
    "A backtest on one vintage overstates the system actually deployed.",
    "Five parties shape the action; the gap is whoever nobody named.",
    "Automate the reps and the next reviewers cannot challenge the system.",
    "Classify by observed behavior: advisory, approved, inside limits, broad.",
    "Every handoff is a border: validate, privilege least, stop safely.",
    "Pinned vintage versus production, every morning, in hours not quarters.",
    "Suitability before action, retention behind everything, explanation by stakes.",
    "Eight answers before deployment or any widening; a no holds the level.",
    "Risk is the interaction of three properties — each literature covers one.",
]


def load_figs():
    text = DESIGN.read_text()
    blocks = re.findall(r"```mermaid\n(.*?)```", text, re.S)
    if len(blocks) != 12:
        sys.exit(f"build_agfin: expected exactly 12 figures in {DESIGN}, got {len(blocks)}")
    return blocks


def pie(title, pairs):
    lines = [f"pie title {title}"]
    lines += [f'    "{k}" : {v}' for k, v in pairs]
    return "\n".join(lines)


def main():
    cat = load_catalog()
    by_pat = {p["id"]: p for p in cat["patterns"]}
    by_scn = {s["id"]: s for s in cat["scenarios"]}
    figs = load_figs()

    # ---- validation ---------------------------------------------------- #
    for key, part, title, pats, scns in CHAPTERS:
        if key not in PROSE:
            sys.exit(f"build_agfin: no prose for `{key}`")
        for pid in pats:
            if pid not in by_pat:
                sys.exit(f"build_agfin: pattern `{pid}` ({key}) not in catalog")
        for sid in scns:
            if sid not in by_scn:
                sys.exit(f"build_agfin: scenario `{sid}` ({key}) not in catalog")
        if part not in (None, "BACK") and key not in COUNCIL:
            sys.exit(f"build_agfin: no council for `{key}`")
    for key, idxs in FIG_PLACE.items():
        for i in idxs:
            if i >= len(figs):
                sys.exit(f"build_agfin: figure {i} missing for `{key}`")

    fin_scns = [s for s in cat["scenarios"] if s.get("domain", "") in
                ("finance", "fintech", "trading")]
    fin_sev = Counter(s.get("severity", "?") for s in fin_scns)
    sev_pairs = [(k.title(), fin_sev[k]) for k in ("critical", "high", "medium", "low") if fin_sev[k]]
    fin_pats = [p for p in cat["patterns"]
                if "fin" in p["id"] or "trading" in p["id"] or "budget" in p["id"]
                or "dual" in p["id"] or "money" in p.get("summary", "").lower()]
    cited_ids = {p for _, _, _, pats, _ in CHAPTERS for p in pats}
    fin_ids = {p["id"] for p in fin_pats}
    cited_fin = cited_ids & fin_ids
    sev_src = pie("Finance-domain scenarios by severity (computed)", sev_pairs)
    fin_src = pie("Finance-touching patterns: cited vs rest (computed)", [
        ("Cited in this book", len(cited_fin)),
        ("In catalog, not cited", len(fin_ids - cited_fin)),
    ])

    entries = []
    doc, body = Doc(), Doc()

    def h(level, text, cls=""):
        return body.heading(level, text, cls)

    def paras(key):
        for item in PROSE[key]:
            if isinstance(item, tuple) and item and item[0] == "table":
                _, headers, rows, cap = item
                body.table(list(headers), [list(r) for r in rows], caption=cap)
            elif isinstance(item, str) and item.startswith("### "):
                body.m(item)
                body.m()
                body.h(f"<h3>{esc(item[4:])}</h3>")
            else:
                body.p(item)

    def bridge(pats, scns):
        if not (pats or scns):
            return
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

    def council(key):
        items = COUNCIL[key]
        body.m("**Council reading.**")
        body.m()
        for role, text in items:
            body.m(f"- **{role}:** {text}")
        body.m()
        body.h("<p><b>Council reading.</b></p><ul>" + "".join(
            f"<li><b>{esc(r)}:</b> {inline_html(t)}</li>" for r, t in items) + "</ul>")

    # ---- front matter -------------------------------------------------- #
    doc.title_page(BOOK_TITLE, SUBTITLE, AUTHOR, EDITION)
    doc.p(
        f"A practitioner's companion in original words: the five-risk diagnostic, three-regime map, "
        f"four-pillar framework, case study, and eight-question gate — rewritten for the operators of "
        f"money-moving agents and grounded in {len(cat['patterns'])} patterns, {len(cat['scenarios'])} "
        f"scenarios ({len(fin_scns)} finance-domain), and {len(cat['cascades'])} cascades. Generated from "
        f"the catalog and design figures; nothing hand-typed from memory, nothing copied from any "
        f"published article."
    )
    doc.pagebreak()

    n_ch = [0]
    last_part = [None]

    def CH(title):
        n_ch[0] += 1
        aid = h(2, f"Chapter {n_ch[0]}: {title}", cls="chapter")
        entries.append(("chapter", f"Chapter {n_ch[0]} · {title}", aid))

    for key, part, title, pats, scns in CHAPTERS:
        if part is None:
            entries.append(("front", title, h(1, title)))
            paras(key)
            if key in FIG_PLACE:
                for idx in FIG_PLACE[key]:
                    body.mermaid(figs[idx], FIG_CAPS[idx])
            bridge(pats, scns)
            if key in COUNCIL:
                council(key)
            continue
        if part == "BACK":
            body.chapter_break()
            entries.append(("back", title, h(1, title)))
            paras(key)
            continue
        if part != last_part[0]:
            body.chapter_break()
            entries.append(("part", part, h(1, part)))
            last_part[0] = part
        CH(title)
        paras(key)
        if key in FIG_PLACE:
            for idx in FIG_PLACE[key]:
                body.mermaid(figs[idx], FIG_CAPS[idx])
        bridge(pats, scns)
        council(key)

    # ---- back matter ---------------------------------------------------- #
    body.chapter_break()
    entries.append(("back", "Appendix A: Artifacts and charts", h(1, "Appendix A: Artifacts and charts")))
    body.p(
        f"Computed at build time from the repository's collected artifacts: {len(fin_scns)} finance-domain "
        f"scenarios anchor this book's examples; {len(fin_pats)} catalog patterns touch finance, trading, "
        f"budgets, dual control, or money movement. Both charts below are generated from live counts."
    )
    body.mermaid(sev_src, "Finance-domain scenarios by severity — computed, not typed.")
    body.mermaid(fin_src, "Finance-touching patterns cited in this book — computed, not typed.")
    rows = []
    for key, part, title, pats, scns in CHAPTERS:
        if part in (None, "BACK"):
            continue
        rows.append([title, ", ".join(f"`{p}`" for p in pats) or "—",
                     ", ".join(f"`{s}`" for s in scns) or "—"])
    body.table(["Chapter", "Patterns", "Scenarios"], rows,
               caption="Every chapter's catalog bridge — all ids validated at build time.")
    entries.append(("back", "Appendix B: How this book was built", h(1, "Appendix B: How this book was built")))
    body.p(
        "Generated by tools/build_agfin_book.py from data/*.json, design/20-agfin.md figures, and "
        "tools/agfin_book_prose.py — original prose in the author's voice, catalog records quoted by id, "
        "counts and charts computed at build time. The build fails if any mapped id leaves the catalog, "
        "any prose or council key is missing, or any placed figure goes missing. Case-study figures are "
        "illustrative by declaration. HTML via the shared shell; PDF via the two-pass typesetter with "
        "vendored Mermaid. A humanized edition (section-by-section expansion by qwen3.8:27b on Axiom) "
        "ships separately under Books/Humanized/ with its own provenance record."
    )
    body.heading(1, "Conclusion")
    entries.append(("back", "Conclusion", "conclusion"))
    body.p(
        "Autonomy advances through explicit decisions supported by evidence, never through accumulated "
        "defaults. Inventory, measure, limit, drill, document — then decide again next quarter."
    )
    body.heading(1, "Index")
    entries.append(("back", "Index", "index"))
    body.m("**Patterns.**")
    body.m()
    idx_pat = {}
    idx_scn = {}
    for key, part, title, pats, scns in CHAPTERS:
        if part in (None, "BACK"):
            continue
        for pid in pats:
            idx_pat.setdefault(pid, []).append(title)
        for sid in scns:
            idx_scn.setdefault(sid, []).append(title)
    for pid in sorted(idx_pat):
        line = f"- `{pid}` — {by_pat[pid]['name']}: " + "; ".join(idx_pat[pid])
        body.m(line)
        body.h(f"<p>{inline_html(line)}</p>")
    body.m()
    body.m("**Scenarios.**")
    body.m()
    for sid in sorted(idx_scn):
        line = f"- `{sid}` — {by_scn[sid]['title']}"
        body.m(line)
        body.h(f"<p>{inline_html(line)}</p>")
    body.m()

    # ---- assembly ------------------------------------------------------ #
    seen = {}
    for k, l, t in entries:
        seen[t] = seen.get(t, 0) + 1
    dupes = [t for t, n in seen.items() if n != 1]
    if dupes:
        sys.exit(f"build_agfin: dup targets {dupes}")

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
