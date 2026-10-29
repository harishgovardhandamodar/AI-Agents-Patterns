#!/usr/bin/env python3
"""Build the book *Securing Agentic Systems* from hand-authored parts.

Deterministic and stdlib-only. Part files live in bookparts/secure/ and are
assembled in sorted order; front matter (title page, catalog weight, contents)
and back matter (sources, incident register, control map, scenario index) are
generated from data/*.json at build time, so counts can never drift. Emits:

    book/SECURING-AGENTS.md   the book in Markdown
    book/securing-agents.html self-contained print HTML (PDF via
                              tools/render_pdf.mjs where Chrome is available)

Nothing is invented: every scenario/pattern/incident ID referenced in
backticks must resolve in data/*.json (validated below — the build fails
otherwise); every count is read from the catalog at build time.
"""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_book import CSS, HTML_SHELL, Doc, esc

ROOT = Path(__file__).resolve().parent.parent
_OUT = os.environ.get("BOOK_OUT_DIR")


def _rel(p):
    """Repo-relative path for logs; absolute when the output
    lives outside the repo (dated outdir)."""
    try:
        return p.relative_to(ROOT)
    except ValueError:
        return p


BOOK_DIR = Path(_OUT).resolve() if _OUT else ROOT / "book"
MD_OUT = BOOK_DIR / "SECURING-AGENTS.md"
HTML_OUT = BOOK_DIR / "securing-agents.html"
PARTS_DIR = ROOT / "bookparts" / "secure"

BOOK_TITLE = "Securing Agentic Systems"
SUBTITLE = "Threats, Incidents, and Controls Across Every Deployment"
AUTHOR = "Harish Govardhan Damodar"
EDITION = "First edition — October 2026"


def load_json(name):
    with open(ROOT / name, encoding="utf-8") as f:
        return json.load(f)


def chapter_files():
    files = sorted(PARTS_DIR.glob("*.md"))
    if not files:
        sys.exit("no part files in bookparts/secure/")
    return files


def parse_parts():
    """Split part files into (kind, payload) blocks for the converter."""
    chapters, part_titles = [], []
    for fp in chapter_files():
        lines = fp.read_text(encoding="utf-8").splitlines()
        cur, buf = None, []
        for ln in lines + ["## Chapter 999999 (sentinel)"]:
            m = re.match(r"## Chapter (\d+) \((.*)\)\s*$", ln)
            if m:
                if cur is not None:
                    chapters.append((cur, buf))
                cur = (int(m.group(1)), m.group(2).strip(), fp.name)
                buf = []
            else:
                buf.append(ln)
        head = [ln for ln in lines if ln.startswith("# Part")]
        part_titles.append((fp.name, head[0][2:].strip() if head else fp.stem))
    # drop the sentinel used to flush the final chapter
    chapters = [c for c in chapters if c[0][0] != 999999]
    return part_titles, chapters


def convert(doc, lines, ctx):
    """Restricted-markdown to Doc calls: headings, paragraphs, lists,
    tables, quotes, rules, mermaid fences (with <!-- fig: --> captions)."""
    i, n = 0, len(lines)
    in_fence = None
    fence_buf = []
    para = []

    def flush_para():
        if para:
            doc.p(" ".join(para))
            para.clear()

    def flush_list(kind, items):
        if items:
            flush_para()
            (doc.ul if kind == "ul" else doc.ol)(items)

    items, list_kind = [], None
    while i < n:
        ln = lines[i]
        if in_fence is not None:
            if ln.strip() == "```":
                src = "\n".join(fence_buf)
                if in_fence == "mermaid":
                    cap = ""
                    if i + 1 < n and (m := re.match(r"<!--\s*fig:\s*(.*?)\s*-->", lines[i + 1])):
                        cap = m.group(1)
                        i += 1
                    doc.mermaid(src, cap or f"Figure ({ctx})")
                else:
                    doc.m("```" + in_fence)
                    doc.m(src)
                    doc.m("```")
                    doc.m()
                    doc.h(f"<pre><code>{esc(src)}</code></pre>")
                in_fence, fence_buf = None, []
            else:
                fence_buf.append(ln)
            i += 1
            continue
        m = re.match(r"```(\w*)\s*$", ln)
        if m:
            flush_para()
            flush_list(list_kind, items)
            items, list_kind = [], None
            in_fence = m.group(1)
            fence_buf = []
            i += 1
            continue
        if not ln.strip():
            flush_para()
            flush_list(list_kind, items)
            items, list_kind = [], None
            i += 1
            continue
        if ln.strip() == "---":
            flush_para()
            flush_list(list_kind, items)
            items, list_kind = [], None
            doc.chapter_break()
            i += 1
            continue
        if ln.startswith("### "):
            flush_para()
            flush_list(list_kind, items)
            items, list_kind = [], None
            doc.heading(3, ln[4:].strip())
            i += 1
            continue
        if ln.startswith("# "):
            flush_para()
            flush_list(list_kind, items)
            items, list_kind = [], None
            doc.heading(1, ln[2:].strip())
            i += 1
            continue
        if ln.startswith("> "):
            flush_para()
            flush_list(list_kind, items)
            items, list_kind = [], None
            q = [ln[2:]]
            while i + 1 < n and lines[i + 1].startswith("> "):
                i += 1
                q.append(lines[i][2:])
            doc.quote(" ".join(q))
            i += 1
            continue
        if ln.startswith("|"):
            flush_para()
            flush_list(list_kind, items)
            items, list_kind = [], None
            rows = []
            while i < n and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?---+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            if rows:
                doc.table(rows[0], rows[1:])
            continue
        m = re.match(r"-\s+(.*)", ln)
        if m:
            flush_para()
            if list_kind not in (None, "ul"):
                flush_list(list_kind, items)
                items = []
            list_kind = "ul"
            items.append(m.group(1))
            i += 1
            continue
        m = re.match(r"\d+\.\s+(.*)", ln)
        if m:
            flush_para()
            if list_kind not in (None, "ol"):
                flush_list(list_kind, items)
                items = []
            list_kind = "ol"
            items.append(m.group(1))
            i += 1
            continue
        if list_kind:
            flush_list(list_kind, items)
            items, list_kind = [], None
        para.append(ln.strip())
        i += 1
    flush_para()
    flush_list(list_kind, items)


def main():
    pats = load_json("data/patterns.json")
    scen = load_json("data/scenarios.json")
    scen_list = scen.get("scenarios", scen if isinstance(scen, list) else [])
    casc = load_json("data/cascades.json")
    casc_list = casc.get("cascades", casc if isinstance(casc, list) else [])
    incs = load_json("data/security_incidents.json")["incidents"]
    stats = load_json("data/stats.json")

    pat_ids = {p["id"] for p in pats["patterns"] if isinstance(p, dict) and p.get("id")}
    scen_ids = {s["id"] for s in scen_list if isinstance(s, dict) and s.get("id")}
    inc_ids = {x["id"] for x in incs}
    allowed = pat_ids | scen_ids | inc_ids

    part_titles, chapters = parse_parts()
    nums = [c[0][0] for c in chapters]
    if nums != list(range(1, len(chapters) + 1)):
        sys.exit(f"chapter numbering not sequential 1..{len(chapters)}: {nums[:12]}...")

    full = "\n".join("\n".join(b) for _, b in chapters)
    for bad in ("```latex", "\\textbf", "\\begin", "\\["):
        if bad in full:
            sys.exit(f"latex leakage marker present: {bad}")
    n_mermaid = full.count("```mermaid")
    if n_mermaid < len(chapters):
        sys.exit(f"only {n_mermaid} mermaid blocks for {len(chapters)} chapters")

    # backtick hyphen-slugs must resolve in the catalog
    allow_extra = set()
    for m in re.finditer(r"<!--\s*qa-allow:(.*?)-->", full):
        allow_extra.update(m.group(1).split())
    for m in re.finditer(r"`([A-Za-z0-9][A-Za-z0-9_./-]{1,80})`", full):
        tok = m.group(1)
        if tok in allow_extra or tok in allowed:
            continue
        if re.fullmatch(r"[SP]-\d+", tok):
            line = full[:m.start()].count("\n") + 1
            sys.exit(f"IDs: line ~{line}: {tok} uses forbidden numbering")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)+", tok):
            continue
        blob = json.dumps([pats, scen, casc])
        if tok in blob:
            continue
        line = full[:m.start()].count("\n") + 1
        sys.exit(f"IDs: line ~{line}: `{tok}` resolves nowhere in data/*.json")

    # "Chapter N" refs must be within range
    for m in re.finditer(r"Chapter (\d+)", full):
        if int(m.group(1)) > len(chapters):
            sys.exit(f"chapter ref out of range: Chapter {m.group(1)}")

    # catalog weight, read at build time
    n_p, n_s, n_c = len(pat_ids), len(scen_ids), len(casc_list)
    assert (n_p, n_s, n_c) == (stats["patterns"], stats["scenarios"], stats["cascades"]), \
        "catalog counts disagree with stats.json"

    # -- emit ------------------------------------------------------------- #
    doc = Doc()
    entries = []
    doc.title_page(BOOK_TITLE, SUBTITLE, AUTHOR, EDITION)
    doc.m("<!-- qa-allow: " + " ".join(sorted(inc_ids)) + " -->")
    doc.m()
    entries.append(("front", "Preface", doc.heading(1, "Preface")))
    doc.p(
        "This book is the security spine of the agentic-systems series. "
        "Every pattern, scenario, deployment shape and swarm in this repository "
        "is read here from the attacker's side, then hardened. Design guidance "
        "lives in Agentic Design Patterns & Guardrails; rogue operations live "
        "in Rogue Agents; this volume covers what can go wrong and what to do "
        "about it, domain by domain."
    )
    doc.p(
        "Case studies are documented public events only; anything unverified is "
        "labeled illustrative, never presented as fact. Counts are read from "
        "data/*.json at build time, and every scenario, pattern and incident ID "
        "in backticks resolves in that catalog."
    )
    doc.p(f"The catalog behind this book holds {n_p} patterns, {n_s} scenarios "
          f"and {n_c} cascades, plus {len(incs)} documented incidents.")
    doc.pagebreak()

    for fname, title in part_titles:
        doc.id_base = ""
        aid = doc.heading(1, title)
        entries.append(("part", title, aid))

    # chapters are emitted in part-file order
    for fname, _ in part_titles:
        for (num, title, fn), buf in [c for c in chapters if c[0][2] == fname]:
            label = f"Chapter {num} ({title})"
            doc.id_base = f"ch-{num}"
            doc.chapter_break()
            aid = doc.heading(2, label)
            entries.append(("chapter", label, aid))
            convert(doc, buf, f"ch-{num}")

    # -- back matter ------------------------------------------------------- #
    doc.id_base = ""
    doc.chapter_break()
    aid = doc.heading(1, "Sources and provenance")
    entries.append(("back", "Sources and provenance", aid))
    doc.p(
        "Catalog: data/patterns.json, data/scenarios.json, data/cascades.json — "
        "every scenario, pattern and cascade ID in backticks resolves in that catalog, "
        "checked at build time. Incidents: data/security_incidents.json — each entry "
        "carries date, vector, sources and a confirmed/reported/class status; "
        "unverified material is labeled illustrative in the prose. "
        "Generated by tools/build_secure_book.py from hand-authored parts in "
        "bookparts/secure/; typeset with tools/render_pdf.mjs and the vendored Mermaid engine."
    )
    doc.chapter_break()
    aid = doc.heading(1, "Appendix A — Incident register")
    entries.append(("back", "Appendix A — Incident register", aid))
    doc.table(["ID", "Date", "Status", "Event", "Vector"],
              [[x["id"], x["date"], x["status"], x["title"], x["vector"]] for x in incs])

    doc.chapter_break()
    aid = doc.heading(1, "Appendix B — Control map")
    entries.append(("back", "Appendix B — Control map", aid))
    doc.p("Safety-category patterns and the controls they carry; every control maps to a pattern ID.")
    rows = []
    for p in pats["patterns"]:
        if not isinstance(p, dict) or p.get("cat") != "safety":
            continue
        rows.append([p["id"], p.get("name", ""),
                     "; ".join(p.get("protections", []) or [])[:160]])
    doc.table(["Pattern", "Name", "Controls"], rows)

    doc.chapter_break()
    aid = doc.heading(1, "Appendix C — Scenario index")
    entries.append(("back", "Appendix C — Scenario index", aid))
    doc.table(["Scenario", "Domain", "Severity", "Title"],
              [[s["id"], s.get("domain", ""), s.get("severity", ""), s.get("title", "")]
               for s in scen_list if isinstance(s, dict)])

    # -- contents + emit (same shape as the sibling books) ----------------- #
    def toc_line(label, target):
        toc.raw_html(
            f'<li><a href="#{target}"><span class="t">{esc(label)}</span>'
            f'<span class="dots"></span>'
            f'<span class="pg" data-pg="{target}">000</span></a></li>'
        )

    toc = Doc()
    toc.title_page(BOOK_TITLE, SUBTITLE, AUTHOR, EDITION)
    toc.p(
        "A security spine for the agentic-systems series: every pattern, "
        "scenario, deployment shape and swarm in this repository read from "
        "the attacker's side, then hardened."
    )
    toc.pagebreak()
    toc.heading(1, "Contents")
    toc.raw_html('<nav class="toc">')
    toc.raw_html("<ul>")
    for kind, label, target in entries:
        if kind == "front":
            toc_line(label, target)
    toc.raw_html("</ul>")
    for i, (kind, label, target) in enumerate(entries):
        if kind != "part":
            continue
        toc.raw_html(
            f'<div class="toc-part"><a href="#{target}">'
            f'<span class="t">{esc(label)}</span>'
            f'<span class="dots"></span>'
            f'<span class="pg" data-pg="{target}">000</span></a></div>'
        )
        toc.raw_html("<ul>")
        for k2, l2, t2 in entries[i + 1:]:
            if k2 != "chapter":
                break
            toc_line(l2, t2)
        toc.raw_html("</ul>")
    toc.raw_html("<ul>")
    for kind, label, target in entries:
        if kind == "back":
            toc_line(label, target)
    toc.raw_html("</ul>")
    toc.raw_html("</nav>")
    doc.m("**Contents**")
    doc.m()
    for kind, label, target in entries:
        if kind == "front":
            doc.m(f"- {label}")
    doc.m()
    for kind, label, target in entries:
        if kind == "part":
            doc.m(f"- {label}")
    doc.m()
    for kind, label, target in entries:
        if kind == "chapter":
            doc.m(f"  - {label}")
    doc.m()
    for kind, label, target in entries:
        if kind == "back":
            doc.m(f"- {label}")
    doc.m()
    # splice: toc html first, then the body built above (doc.html already
    # holds the full body; prepend the toc page html)
    doc.html = toc.html + doc.html

    BOOK_DIR.mkdir(exist_ok=True)
    md = doc.render()
    MD_OUT.write_text(md)
    HTML_OUT.write_text(HTML_SHELL.format(title=esc(BOOK_TITLE), css=CSS, body="\n".join(doc.html)))
    print(f"wrote {_rel(MD_OUT)}  ({len(md.splitlines())} lines)")
    print(f"wrote {_rel(HTML_OUT)}  ({len(doc.html)} blocks)")
    n_ch = sum(1 for k, _, _ in entries if k == "chapter")
    n_scen = len({m.group(1) for m in re.finditer(r"`([a-z0-9]+(?:-[a-z0-9]+)+)`", full)} & scen_ids)
    print(f"book: {len(entries)} headings ({n_ch} chapters), {n_mermaid} diagrams, "
          f"{n_scen} scenarios mapped, {len(incs)} incidents, {len(rows)} controls")


if __name__ == "__main__":
    main()
