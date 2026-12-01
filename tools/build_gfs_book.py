#!/usr/bin/env python3
"""Build *Global Finance Swarms — Alignment, Rogue Isolation, Adversarial Containment*.

Deterministic, stdlib only. Reads data/*.json (patterns, scenarios, cascades),
design/21-gfs.md (13 static Mermaid figures, placed verbatim), and
tools/gfs_book_prose.py (original prose + chapter map), and emits:

    book/GLOBAL-FINANCE-SWARMS.md
    book/global-finance-swarms.html

PDF via: node tools/render_pdf.mjs book/global-finance-swarms.html \
         book/Global-Finance-Swarms.pdf "Global Finance Swarms"

Fail-loud rules: every pattern/scenario id in CHAPTERS must resolve in the
catalog; every prose/council key must exist; all 13 placed figures present and
covered; the three charts are computed from live counts (never hand-typed).
Nothing is copied from any published article.
"""
import os
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_book import CSS, HTML_SHELL, Doc, esc, inline_html, load_catalog
from gfs_book_prose import PROSE, CHAPTERS, COUNCIL

ROOT = Path(__file__).resolve().parent.parent
_OUT = os.environ.get("BOOK_OUT_DIR")
BOOK_DIR = Path(_OUT).resolve() if _OUT else ROOT / "book"
MD_OUT = BOOK_DIR / "GLOBAL-FINANCE-SWARMS.md"
HTML_OUT = BOOK_DIR / "global-finance-swarms.html"

BOOK_TITLE = "Global Finance Swarms"
SUBTITLE = "Alignment, Rogue Isolation, and Adversarial Containment — A Practitioner's Companion"
AUTHOR = "Harish Govardhan Damodar"
EDITION = "First edition — November 2026"

DESIGN = ROOT / "design" / "21-gfs.md"
FIG_PLACE = {
    "ch1": [0], "ch2": [1], "ch3": [2], "ch4": [3], "ch5": [4],
    "ch7": [6], "ch8": [7], "ch10": [8], "ch11": [5, 9],
    "ch12": [10], "ch13": [11], "ch18": [12],
}
FIG_CAPS = [
    "A follow-the-sun swarm: distinct roles, one shared model, one gate before execution.",
    "Topologies compared by where control sits and who absorbs a bad decision.",
    "One planted note, shared memory, a captured quorum, and an execution path.",
    "Objective, metric, optimization, and the re-anchor that keeps them honest.",
    "Six ingress doors into an agent swarm — screen the cargo, not only the passenger.",
    "One adversary, many personas: identity-bound quorum versus a captured vote.",
    "Three regions, one state store, and a handoff checklist that carries the context.",
    "Rogue signals and the path from anomaly to detector to quarantine.",
    "Nested trust zones with gates between data, agents, execution, and the world.",
    "Independent reviewers, a real dissent channel, and a threshold that can say no.",
    "A breaker outside the agent blocks, alerts the owner, and preserves evidence.",
    "Quarantine as a state machine: suspected, isolated, replayed, cleared or ejected.",
    "Eight answers before more autonomy; a single no holds the current level.",
]


def load_figs():
    text = DESIGN.read_text()
    blocks = re.findall(r"```mermaid\n(.*?)```", text, re.S)
    if len(blocks) != len(FIG_CAPS):
        sys.exit(f"build_gfs: expected exactly {len(FIG_CAPS)} figures in {DESIGN}, got {len(blocks)}")
    return blocks


def pie(title, pairs):
    return "\n".join([f"pie title {title}"] + [f'    "{k}" : {v}' for k, v in pairs if v])


def main():
    cat = load_catalog()
    by_pat = {p["id"]: p for p in cat["patterns"]}
    by_scn = {s["id"]: s for s in cat["scenarios"]}
    figs = load_figs()

    # ---- validation ---------------------------------------------------- #
    for key, part, title, pats, scns in CHAPTERS:
        if key not in PROSE:
            sys.exit(f"build_gfs: no prose for `{key}`")
        for pid in pats:
            if pid not in by_pat:
                sys.exit(f"build_gfs: pattern `{pid}` ({key}) not in catalog")
        for sid in scns:
            if sid not in by_scn:
                sys.exit(f"build_gfs: scenario `{sid}` ({key}) not in catalog")
        if part not in (None, "BACK") and key not in COUNCIL:
            sys.exit(f"build_gfs: no council for `{key}`")
    placed = set()
    for key, idxs in FIG_PLACE.items():
        if key not in PROSE:
            sys.exit(f"build_gfs: figure placed under unknown key `{key}`")
        for i in idxs:
            if i >= len(figs):
                sys.exit(f"build_gfs: figure {i} missing for `{key}`")
            placed.add(i)
    if placed != set(range(len(figs))):
        sys.exit(f"build_gfs: unplaced figures {sorted(set(range(len(figs))) - placed)}")

    money_scns = [s for s in cat["scenarios"] if s.get("domain", "") in
                  ("finance", "fintech", "trading")]
    money_sev = Counter(s.get("severity", "?") for s in money_scns)
    sev_pairs = [(k.title(), money_sev[k]) for k in ("critical", "high", "medium", "low") if money_sev[k]]
    multi = [p for p in cat["patterns"] if p["cat"] == "multiagent"]
    multi_ids = {p["id"] for p in multi}
    cited_multi = {p for _, _, _, pats, _ in CHAPTERS for p in pats} & multi_ids
    adversarial = [s for s in cat["scenarios"] if s.get("severity") in ("critical", "high")]
    cited_scns = {s for _, _, _, _, scns in CHAPTERS for s in scns}
    cited_adv = cited_scns & {s["id"] for s in adversarial}
    charts = [
        (pie("Money-domain scenarios by severity (computed)", sev_pairs),
         "Severity mix of finance, fintech, and trading scenarios — computed from the catalog."),
        (pie("Multi-agent patterns cited in this book (computed)", [
            ("Cited", len(cited_multi)), ("In catalog, not cited", len(multi_ids - cited_multi))]),
         "Multi-agent topologies placed in this volume versus the catalog — computed."),
        (pie("Cited scenarios at critical or high severity (computed)", [
            ("Cited critical/high", len(cited_adv)),
            ("Other critical/high", len(adversarial) - len(cited_adv))]),
         "How much of the catalog's high-consequence scenario set this book bridges — computed."),
    ]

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
            line = (f"- Scenario `{sid}` — **{s['title']}** "
                    f"({s.get('domain', '')}, {s.get('severity', '')})")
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

    def figures(key):
        if key in FIG_PLACE:
            for idx in FIG_PLACE[key]:
                body.mermaid(figs[idx], FIG_CAPS[idx])

    # ---- front matter -------------------------------------------------- #
    doc.title_page(BOOK_TITLE, SUBTITLE, AUTHOR, EDITION)
    doc.p(
        f"A practitioner's companion in original words: swarm topologies, adversarial contexts, "
        f"rogue isolation, containment, and a management gate for global finance. Grounded in "
        f"{len(cat['patterns'])} catalog patterns, {len(cat['scenarios'])} failure scenarios "
        f"({len(money_scns)} money-domain), and {len(cat['cascades'])} composition cascades. "
        f"Every figure is drawn from design/21-gfs.md; every chart and count is computed at build "
        f"time. Nothing is copied from any published article."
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
            figures(key)
            bridge(pats, scns)
            continue
        if part != last_part[0]:
            body.chapter_break()
            entries.append(("part", part, h(1, part)))
            last_part[0] = part
        CH(title)
        paras(key)
        figures(key)
        bridge(pats, scns)
        council(key)

    # ---- back matter ---------------------------------------------------- #
    body.chapter_break()
    entries.append(("back", "Appendix A: Artifacts and charts", h(1, "Appendix A: Artifacts and charts")))
    body.p(
        f"Computed at build time from the repository's collected artifacts: {len(money_scns)} "
        f"money-domain scenarios anchor the examples; {len(multi)} multi-agent patterns define the "
        f"topology space; {len(cited_scns)} catalog scenarios are bridged across the chapters. "
        f"All three charts below are generated from live counts."
    )
    for src, cap in charts:
        body.mermaid(src, cap)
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
        "Generated by tools/build_gfs_book.py from data/*.json, design/21-gfs.md figures, and "
        "tools/gfs_book_prose.py — original prose in the author's voice, catalog records quoted by id, "
        "counts and charts computed at build time. The build fails if any mapped id leaves the catalog, "
        "any prose or council key is missing, or a placed figure goes missing. Case-study figures are "
        "illustrative by declaration. HTML uses the shared shell; PDF uses the two-pass typesetter with "
        "vendored Mermaid. A humanized edition (section-by-section expansion by qwen3.8:27b on Axiom) "
        "ships separately under Books/Humanized/ with its own provenance record."
    )
    body.heading(1, "Conclusion")
    body.p(
        "Alignment is maintained, isolation is tested, containment is rehearsed. Advance one decision "
        "at a time, with evidence, and never by default."
    )
    entries.append(("back", "Conclusion", "conclusion"))
    body.heading(1, "Index")
    entries.append(("back", "Index", "index"))
    body.m("**Patterns.**")
    body.m()
    idx_pat, idx_scn = {}, {}
    for key, part, title, pats, scns in CHAPTERS:
        if part is None:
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
        sys.exit(f"build_gfs: dup targets {dupes}")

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
