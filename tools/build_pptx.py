#!/usr/bin/env python3
"""Build a widescreen (16:9) .pptx from a book's sections + speaker notes.

Usage: build_pptx.py SECTIONS_ALL.json NOTES.json DECK.html OUT.pptx [--course NAME] [--shots DIR]

Slide order mirrors tools/build_slides.py exactly (cover, objectives,
agenda, divider/content per section, discussion, references) so diagram
screenshots taken per HTML slide index line up. Mermaid diagrams are
screenshotted from DECK.html via Playwright; TeX math becomes readable
Unicode (no OMML); speaker notes land in the notes pane.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
from build_slides import parse, bullets  # noqa: E402  (shared ordering/content)

from pptx import Presentation  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.text import PP_ALIGN  # noqa: E402

NAVY = RGBColor(0x0F, 0x20, 0x40)
AMBER = RGBColor(0xF2, 0xA9, 0x00)
INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x5A, 0x6B, 0x8C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

SYM = {
    "\\leq": "≤", "\\geq": "≥", "\\to": "→", "\\land": "∧", "\\wedge": "∧",
    "\\lor": "∨", "\\vee": "∨", "\\in": "∈", "\\notin": "∉", "\\subset": "⊂",
    "\\subseteq": "⊆", "\\cup": "∪", "\\cap": "∩", "\\setminus": "∖",
    "\\times": "×", "\\ldots": "…", "\\cdots": "⋯", "\\dots": "…",
    "\\equiv": "≡", "\\neq": "≠", "\\varnothing": "∅", "\\bot": "⊥",
    "\\infty": "∞", "\\sum": "Σ", "\\prod": "Π", "\\alpha": "α", "\\beta": "β",
    "\\sigma": "σ", "\\Sigma": "Σ", "\\delta": "δ", "\\tau": "τ", "\\pi": "π",
    "\\rho": "ρ", "\\gamma": "γ", "\\lambda": "λ", "\\mu": "μ", "\\theta": "θ",
    "\\phi": "φ", "\\psi": "ψ", "\\omega": "ω", "\\Delta": "Δ", "\\Gamma": "Γ",
    "\\Lambda": "Λ", "\\Omega": "Ω", "\\Pi": "Π", "\\Phi": "Φ", "\\Psi": "Ψ",
    "\\ell": "ℓ", "\\Rightarrow": "⇒", "\\xrightarrow": "→", "\\rightarrow": "→",
    "\\leftarrow": "←", "\\approx": "≈", "\\sim": "∼", "\\dagger": "†",
}


def tex_plain(t):
    t = re.sub(r"\\(?:text|textbf|textit|texttt|mathbf|mathit|mathrm|mathsf|boldsymbol|mathtt|hat|bar|dot|tilde|vec)\{([^{}]*)\}", r"\1", t)
    t = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"\1/\2", t)
    for cmd, sym in SYM.items():
        t = t.replace(cmd, sym)
    t = re.sub(r"\\[;,:\!]", " ", t)
    t = re.sub(r"\\(?:left|right|big|Big|bigg|Bigg)\s*", "", t)
    t = re.sub(r"\\[a-zA-Z]+", "", t)
    t = t.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", t).strip()


def runs(para, text, size=20, base_bold=False, color=INK):
    """Append formatted runs for **bold**, *italic*, `code`, $math$."""
    parts = re.split(r"(\$\$.+?\$\$|(?<!\\)\$.+?\$)", text)
    for k, part in enumerate(parts):
        if k % 2 == 1:
            r = para.add_run()
            r.text = tex_plain(part.strip("$"))
            r.font.size, r.font.italic, r.font.color.rgb = Pt(size), True, color
            continue
        for kk, cp in enumerate(re.split(r"(`[^`\n]*`)", part)):
            if kk % 2 == 1:
                r = para.add_run()
                r.text = cp[1:-1]
                r.font.size, r.font.name, r.font.color.rgb = Pt(size - 1), "Consolas", color
                continue
            for kkk, seg in enumerate(re.split(r"(\*\*.+?\*\*|(?<!\*)\*[^*\n]+?\*(?!\*))", cp)):
                if not seg:
                    continue
                r = para.add_run()
                if kkk % 2 == 1:
                    if seg.startswith("**"):
                        r.text, r.font.bold = seg[2:-2], True
                    else:
                        r.text, r.font.italic = seg[1:-1], True
                else:
                    r.text = seg
                r.font.size = Pt(size)
                r.font.bold = r.font.bold or base_bold
                r.font.color.rgb = color


def textbox(slide, l, t, w, h):
    return slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h)).text_frame


def bg(slide, color):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def footer(slide, part, no, total):
    tf = textbox(slide, 0.6, 7.0, 12.1, 0.3)
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text, p.alignment = f"{part}  ·  {no} / {total}", PP_ALIGN.RIGHT
    for r in p.runs:
        r.font.size, r.font.color.rgb = Pt(10), MUTED


def notes(slide, text):
    try:
        slide.notes_slide.placeholders[1].text_frame.text = text
    except Exception:
        pass


def add_cover(prs, title, course, note):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s, NAVY)
    tf = textbox(s, 0.8, 1.2, 11.7, 2.2)
    p = tf.paragraphs[0]
    runs(p, title, size=44, base_bold=True, color=WHITE)
    tf2 = textbox(s, 0.8, 3.6, 11.7, 1.0)
    runs(tf2.paragraphs[0], course or "", size=26, color=AMBER)
    tf3 = textbox(s, 0.8, 4.8, 11.7, 1.5)
    runs(tf3.paragraphs[0], "Academic lecture pack · widescreen 16:9 · offline diagrams", size=18, color=WHITE)
    notes(s, note)
    return s


def add_bullets(prs, kicker, title, items, note, part, no, total, shot=None, navy=False):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    if navy:
        bg(s, NAVY)
    fg = WHITE if navy else INK
    sub = WHITE if navy else INK
    tf = textbox(s, 0.6, 0.25, 12.1, 0.4)
    p = tf.paragraphs[0]
    runs(p, kicker.upper(), size=14, base_bold=True, color=AMBER if not navy else AMBER)
    tf2 = textbox(s, 0.6, 0.65, 12.1, 1.1)
    runs(tf2.paragraphs[0], title, size=32, base_bold=True, color=NAVY if not navy else WHITE)
    left_w = 7.0 if shot else 12.1
    tf3 = textbox(s, 0.6, 1.8, left_w, 4.9)
    tf3.word_wrap = True
    first = True
    for it in items[:6]:
        p = tf3.paragraphs[0] if first else tf3.add_paragraph()
        first = False
        p.level, p.space_after = 0, Pt(8)
        runs(p, it, size=18, color=sub)
    if shot and os.path.exists(shot):
        s.shapes.add_picture(shot, Inches(8.0), Inches(1.8), width=Inches(4.7))
    footer(s, part, no, total)
    notes(s, note)
    return s


def screenshots(html_path, outdir):
    """Screenshot each slide's first mermaid SVG -> outdir/slide_NNN.png."""
    from playwright.sync_api import sync_playwright
    os.makedirs(outdir, exist_ok=True)
    paths = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 720})
        pg.goto("file://" + os.path.abspath(html_path), wait_until="domcontentloaded", timeout=120000)
        pg.wait_for_function("window.__slidesReady===true||window.__slidesErr", timeout=300000)
        n = pg.evaluate("document.querySelectorAll('.slide').length")
        svgs = []
        for i in range(n):
            pg.evaluate(f"document.querySelectorAll('.slide').forEach((el,j)=>el.classList.toggle('active',j==={i}))")
            pg.wait_for_timeout(300)
            h = pg.evaluate("()=>{const s=document.querySelector('.slide.active .mermaid svg');return s?s.outerHTML:null;}")
            if h:
                svgs.append((i, h))
        pg.close()
        # isolated full-size capture: no slide clipping, no scroll artifacts
        pg2 = b.new_page(viewport={"width": 1700, "height": 900}, device_scale_factor=3)
        for i, h in svgs:
            pg2.set_content(
                "<!DOCTYPE html><html><head><style>"
                "body{margin:0;background:#fff}"
                "svg{width:1600px !important;height:auto !important;display:block}"
                "</style></head><body>" + h + "</body></html>")
            pg2.wait_for_timeout(300)
            el = pg2.query_selector("svg")
            if el:
                fp = os.path.join(outdir, f"slide_{i:03d}.png")
                el.screenshot(path=fp)
                paths[i] = fp
        b.close()
    print(f"diagram screenshots: {len(paths)}")
    return paths


def main():
    a = sys.argv[1:]
    chapters = "--chapters" in a
    a = [x for x in a if x != "--chapters"]
    src, notes_p, html_p, out = a[0], a[1], a[2], a[3]
    course = a[a.index("--course") + 1] if "--course" in a else ""
    shots = a[a.index("--shots") + 1] if "--shots" in a else os.path.splitext(out)[0] + "_shots"
    from build_slides import CHAPTER_SKIP
    secs = json.load(open(src, encoding="utf-8"))
    notes = json.load(open(notes_p, encoding="utf-8")) if notes_p and os.path.exists(notes_p) else {}
    back = notes.get("_meta", {}) if isinstance(notes, dict) else {}
    h1s = [s for s in secs if s["level"] == 1]
    title = h1s[0]["title"] if h1s else os.path.basename(src)
    if chapters:
        parts = [s["title"] for s in h1s[1:] if s["title"].lower().startswith("part ")]
        content_secs = [s for s in h1s[1:] if s["title"].lower() not in CHAPTER_SKIP
                        and not s["title"].lower().startswith("part ")]
        total = 5 + len(parts) + len(content_secs)
    else:
        parts = [s["title"] for s in h1s[1:]]
        total = 4 + len(h1s) + len([s for s in secs if s["level"] == 2])
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    no = [0]

    def note_for(s):
        n = notes.get(s["id"], {})
        t = n.get("notes", "") if isinstance(n, dict) else ""
        if t:
            return t
        ps = [p for p in re.split(r"\n\n+", s["body"]) if p.strip() and not p.startswith("```")][:2]
        return "Cover: " + " ".join(re.sub(r"\s+", " ", p)[:300] for p in ps)

    def nxt():
        no[0] += 1
        return no[0]

    shots_map = screenshots(html_p, shots)
    idx = [0]  # html slide index tracker mirroring build_slides order

    def shot_here():
        fp = shots_map.get(idx[0])
        idx[0] += 1
        return fp

    add_cover(prs, title, course,
              f"Full lecture pack for {title}. Advance with click or arrow keys; speaker notes in the notes pane; print handouts from the PDF companion.")
    nxt()  # cover consumes a slide number just like the HTML deck
    idx[0] += 1
    obj = [f"Explain {p.split('—')[0].split(':')[-1].strip().rstrip('.')[:70]}" for p in parts[:4]] or ["Describe the core concepts"]
    add_bullets(prs, "Learning objectives", "By the end of this module you will be able to…",
                obj, "Read the four objectives aloud; each maps to one part of the deck.", title, nxt(), total)
    idx[0] += 1
    add_bullets(prs, "Roadmap", "Where we are going", parts or ["Foundations", "Practice"],
                "Walk the roadmap in thirty seconds.", title, nxt(), total)
    idx[0] += 1
    cur = title
    for s in secs:
        if chapters and s["title"].lower() in CHAPTER_SKIP:
            continue
        if chapters and s["title"].lower().startswith("part "):
            cur = s["title"]
            add_bullets(prs, "Module", s["title"], [],
                        f"Module transition. Pause, recap in one sentence, then state the question this module answers: {s['title']}.",
                        cur, nxt(), total, navy=True)
            idx[0] += 1
        elif not chapters and s["level"] == 1 and s is not h1s[0]:
            cur = s["title"]
            add_bullets(prs, "Module", s["title"], [],
                        f"Module transition. Recap in one sentence, then state the question this module answers: {s['title']}.",
                        cur, nxt(), total, navy=True)
            idx[0] += 1
        elif not chapters and s["level"] == 2:
            fp = shot_here()
            add_bullets(prs, cur, s["title"], bullets(s["body"]), note_for(s), cur, nxt(), total, shot=fp)
        elif chapters and s["level"] == 1 and s is not h1s[0]:
            fp = shot_here()
            add_bullets(prs, cur, s["title"], bullets(s["body"], want=7), note_for(s), cur, nxt(), total, shot=fp)
    if chapters:
        disc = ["Which failure mode of this pattern would bite first in your system, and what would detect it?",
                "What is the cheapest control in this chapter that still binds the worst case?",
                "When would you deliberately NOT use this pattern?"]
    else:
        disc = ["Where would this control fail in your organisation, and what would detect it?",
                "Which threshold in this module is a policy choice rather than a technical fact?",
                "What evidence would convince a sceptical auditor that the control holds?"]
    add_bullets(prs, "Discussion", "Seminar questions", disc,
                "Pairs for five minutes on question one, then take two reports back.", "Close", nxt(), total)
    add_bullets(prs, "References", "Sources and provenance",
                [f"Source text: {os.path.basename(src)}",
                 f"Speaker notes: {back.get('model', 'extractive')} via {back.get('_backend', 'deterministic fallback')}",
                 "Diagrams: book Mermaid sources, rendered offline"],
                "Point students at the source book for the full proofs and playbooks.", "Close", nxt(), total)
    prs.save(out)
    prov = {"pptx": os.path.basename(out), "slides": no[0], "diagrams": len(shots_map),
            "notes_backend": back.get("_backend"), "notes_model": back.get("model"), "course": course}
    json.dump(prov, open(os.path.splitext(out)[0] + ".provenance.json", "w"), indent=2)
    print(f"WROTE {out} ({no[0]} slides, {len(shots_map)} diagrams)")


main()
