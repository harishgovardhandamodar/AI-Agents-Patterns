#!/usr/bin/env python3
"""Build *Staying Ahead with AI Agents* from the catalog.

Deterministic, stdlib only. Reads data/*.json (patterns, scenarios,
cascades, research landscapes), design/19-osa.md (12 static Mermaid figures,
placed verbatim), and tools/osa_book_prose.py (original prose + chapter map),
and emits:

    book/STAYING-AHEAD-WITH-AI-AGENTS.md
    book/staying-ahead-with-ai-agents.html

PDF via: node tools/render_pdf.mjs book/staying-ahead-with-ai-agents.html \
         book/Staying-Ahead-with-AI-Agents.pdf "Staying Ahead with AI Agents"

Fail-loud rules: every pattern/scenario id in CHAPTERS must resolve in the
catalog; every prose/council key must exist; all placed figures present; the
two charts are computed from live counts (never hand-typed). Nothing is
copied from any published book.
"""
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_book import CSS, HTML_SHELL, Doc, esc, inline_html, load_catalog
from osa_book_prose import PROSE, CHAPTERS, COUNCIL

ROOT = Path(__file__).resolve().parent.parent
_OUT = os.environ.get("BOOK_OUT_DIR")
BOOK_DIR = Path(_OUT).resolve() if _OUT else ROOT / "book"
MD_OUT = BOOK_DIR / "STAYING-AHEAD-WITH-AI-AGENTS.md"
HTML_OUT = BOOK_DIR / "staying-ahead-with-ai-agents.html"

BOOK_TITLE = "Staying Ahead with AI Agents"
SUBTITLE = "Learning, Unlearning, and Relearning the Human Advantage"
AUTHOR = "Harish Govardhan Damodar"
EDITION = "First edition — November 2026"

DESIGN = ROOT / "design" / "19-osa.md"
# chapter key -> static figure indices (design doc order)
FIG_PLACE = {
    "intro": [1, 2, 11],
    "ch1": [0],
    "ch2": [3],
    "ch4": [4],
    "ch5": [5, 6],
    "ch6": [7],
    "ch7": [8],
    "ch24": [9, 10],
}
FIG_CAPS = [
    "Every job decomposes into three buckets — migrate to the middle, then upward.",
    "Compounding deceives intuition: the second half of the board is the ambush.",
    "Compete on System 2; the machine owns System 1.",
    "Growth lives in quadrant two — scheduled, not urgent.",
    "Careers end in the blind quadrant; make uncertainty visible.",
    "Delegate, inspect, correct, improve — the centaur loop.",
    "Execution machine-strong, evaluation hybrid, accountability human and named.",
    "Primitives combine into a thinking stack that survives toolchains.",
    "Reinforcing loops run away; balancing loops hold. Watch both orders.",
    "Learn scoped, unlearn on schedule, relearn in public.",
    "Ninety days: inventory, depth, public proof.",
    "Audit the five-second tasks — that audit is your redundancy forecast.",
]


def load_figs():
    text = DESIGN.read_text()
    blocks = re.findall(r"```mermaid\n(.*?)```", text, re.S)
    if len(blocks) != 12:
        sys.exit(f"build_osa: expected exactly 12 figures in {DESIGN}, got {len(blocks)}")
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
            sys.exit(f"build_osa: no prose for `{key}`")
        for pid in pats:
            if pid not in by_pat:
                sys.exit(f"build_osa: pattern `{pid}` ({key}) not in catalog")
        for sid in scns:
            if sid not in by_scn:
                sys.exit(f"build_osa: scenario `{sid}` ({key}) not in catalog")
        if part not in (None, "BACK") and key not in COUNCIL:
            sys.exit(f"build_osa: no council for `{key}`")
    for key, idxs in FIG_PLACE.items():
        for i in idxs:
            if i >= len(figs):
                sys.exit(f"build_osa: figure {i} missing for `{key}`")

    sl_land = json.loads((ROOT / "data" / "sl_landscape.json").read_text())
    rl_land = json.loads((ROOT / "data" / "rl_landscape.json").read_text())
    n_sl = len(sl_land.get("works", []))
    n_rl = len(rl_land.get("works", []))

    sev = Counter(s.get("severity", "?") for s in cat["scenarios"])
    sev_pairs = [(k.title(), sev[k]) for k in ("critical", "high", "medium", "low") if sev[k]]
    catch = Counter(p.get("cat", "?") for p in cat["patterns"])
    cat_names = {}
    try:
        raw = json.loads((ROOT / "data" / "patterns.json").read_text())
        for c in raw.get("categories", []):
            cat_names[c["id"]] = c.get("name", c["id"])
    except Exception:
        pass
    top_cats = catch.most_common(6)
    cat_pairs = [(cat_names.get(k, k), v) for k, v in top_cats]
    rest = sum(v for _, v in catch.most_common()[6:])
    if rest:
        cat_pairs.append(("Other", rest))
    sev_src = pie("Scenarios by severity", sev_pairs)
    cat_src = pie("Patterns by category (top 6 + other)", cat_pairs)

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
        f"A full recreation, in original words, of the learning/unlearning/relearning arc: "
        f"every section rewritten for the operators of AI agents and grounded in this repository's "
        f"own artifacts — {len(cat['patterns'])} patterns, {len(cat['scenarios'])} scenarios, "
        f"{len(cat['cascades'])} cascades, {n_sl} self-learning and {n_rl} reinforcement-learning "
        f"works. Generated from the catalog and design figures; nothing hand-typed from memory, "
        f"nothing copied from any published book."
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
        f"Everything this book claims about the field is computed at build time from the repository's "
        f"collected artifacts: {len(cat['patterns'])} patterns across "
        f"{len(set(p.get('cat', '') for p in cat['patterns']))} categories, {len(cat['scenarios'])} scenarios "
        f"across {len(set(s.get('domain', '') for s in cat['scenarios']))} domains, "
        f"{len(cat['cascades'])} cascades, {n_sl} verified self-learning works and {n_rl} "
        f"reinforcement-learning works, and the Explainer tab's live toy transformer."
    )
    body.mermaid(sev_src, "Scenario severity as it stands in the catalog today — computed, not typed.")
    body.mermaid(cat_src, "Pattern categories as they stand in the catalog today — computed, not typed.")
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
        "Generated by tools/build_osa_book.py from data/*.json, design/19-osa.md figures, and "
        "tools/osa_book_prose.py — original prose written for this book in the author's voice, catalog "
        "records quoted by id, counts and charts computed at build time. The build fails if any mapped id "
        "leaves the catalog, any prose or council key is missing, or any placed figure goes missing. "
        "HTML via the shared shell; PDF via the two-pass typesetter with vendored Mermaid. A humanized "
        "edition (section-by-section expansion by qwen3.8:27b on Axiom) ships separately under "
        "Books/Humanized/ with its own provenance record."
    )
    body.heading(1, "Conclusion")
    entries.append(("back", "Conclusion", "conclusion"))
    body.p(
        "Learn deliberately, unlearn on schedule, relearn in public. The earthquake does not negotiate, "
        "but it rewards the intentional. One step at a time — and pass the plan along."
    )
    # computed index: patterns/scenarios -> chapters that bridge them
    idx_pat = {}
    idx_scn = {}
    for key, part, title, pats, scns in CHAPTERS:
        if part in (None, "BACK"):
            continue
        for pid in pats:
            idx_pat.setdefault(pid, []).append(title)
        for sid in scns:
            idx_scn.setdefault(sid, []).append(title)
    body.heading(1, "Index")
    entries.append(("back", "Index", "index"))
    body.m("**Patterns.**")
    body.m()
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
        sys.exit(f"build_osa: dup targets {dupes}")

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
