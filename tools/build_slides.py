#!/usr/bin/env python3
"""Build a widescreen (16:9) academic slide deck from a book Markdown file.

Usage:
  build_slides.py --dump-sections SRC.md OUT.json
  build_slides.py SRC.md NOTES.json OUT.html [--pdf] [--course NAME]

Sections: H1 headings become divider slides, H2 headings become content
slides (title + bullets + first mermaid diagram). Speaker notes come from
NOTES.json (tools/gen_slide_notes.py; axiom-first, checkpointed); missing
entries fall back to an extractive summary. Offline: vendored Mermaid +
MathJax, keyboard nav, print CSS with notes (handout mode).
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CSS = """
:root{--bg:#0f2040;--accent:#f2a900;--ink:#1a1a1a;--muted:#5a6b8c}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:#0b1526;font-family:Georgia,'Times New Roman',serif;color:#fff}
#stage{width:1280px;height:720px;transform-origin:top left;position:relative;margin:0 auto}
.slide{width:1280px;height:720px;background:#fff;color:var(--ink);position:absolute;inset:0;display:none;padding:56px 72px;overflow:hidden}
.slide.active{display:block}
.slide h1{font-size:52px;margin:0 0 8px;color:var(--bg);border:none}
.slide h2{font-size:40px;margin:0 0 12px;color:var(--bg)}
.kicker{font-size:20px;letter-spacing:3px;text-transform:uppercase;color:var(--accent);margin-bottom:10px;font-family:Arial,Helvetica,sans-serif}
.slide ul{font-size:24px;line-height:1.55;margin:14px 0;padding-left:30px}
.slide li{margin-bottom:8px}
.slide .cols{display:flex;gap:28px}
.slide .col-list{flex:1.15;min-width:0}
.slide .col-fig{flex:1;min-width:0;display:flex;align-items:center;justify-content:center}
.mermaid{background:#f7f9fc;border:1px solid #dfe6f2;border-radius:8px;padding:10px;max-height:440px;overflow:auto}
.mermaid svg{max-width:100% !important;max-height:420px !important}
.footer{position:absolute;left:72px;right:72px;bottom:22px;display:flex;justify-content:space-between;font-size:15px;color:var(--muted);font-family:Arial,Helvetica,sans-serif}
.bar{position:absolute;left:0;bottom:0;height:6px;background:var(--accent);width:0%}
.cover{background:var(--bg);color:#fff}
.cover h1{color:#fff;font-size:64px}
.cover .sub{font-size:26px;color:#cdd8ee;margin-top:10px}
.cover .meta{font-size:20px;color:#9fb0cc;margin-top:26px}
.divider{background:var(--bg);color:#fff}
.divider h2{color:#fff;font-size:56px}
aside.notes{display:none}
body.shownotes aside.notes{display:block;background:#fff8e6;border-left:6px solid var(--accent);color:#222;font-size:17px;line-height:1.5;margin:12px auto;padding:14px 18px;max-width:1280px}
body.shownotes #stagewrap{margin-bottom:8px}
#hud{position:fixed;right:14px;bottom:12px;font-size:13px;color:#9fb0cc;font-family:Arial,sans-serif}
@media print{
  @page{size:13.333in 7.5in;margin:0}
  html,body{background:#fff}
  #stage{transform:none !important;width:auto;height:auto}
  #stage{transform:none !important}
  .slide{display:block;position:relative;page-break-after:always;border-bottom:1px solid #ccc}
  aside.notes{display:block;background:#fff;border:1px solid #ccc;color:#222;font-size:13px;margin:0;padding:10px 14px;page-break-after:always}
  #hud,.bar{display:none}
}
"""

JS = """
(function(){
var cur=0,slides=[].slice.call(document.querySelectorAll('.slide'));
var bar=document.getElementById('bar'),hud=document.getElementById('hud');
function fit(){var s=Math.min(innerWidth/1280,innerHeight/760);document.getElementById('stage').style.transform='scale('+s+')';}
function show(n){cur=Math.max(0,Math.min(slides.length-1,n));slides.forEach(function(el,i){el.classList.toggle('active',i===cur)});bar.style.width=((cur+1)/slides.length*100)+'%';hud.textContent=(cur+1)+' / '+slides.length;location.hash='s'+(cur+1);}
addEventListener('resize',fit);addEventListener('keydown',function(e){
if(e.key==='ArrowRight'||e.key===' '||e.key==='PageDown')show(cur+1);
else if(e.key==='ArrowLeft'||e.key==='PageUp')show(cur-1);
else if(e.key==='Home')show(0);else if(e.key==='End')show(slides.length-1);
else if(e.key==='n'||e.key==='N')document.body.classList.toggle('shownotes');
});
fit();var m=/s(\\d+)/.exec(location.hash);show(m?+m[1]-1:0);
})();
"""


def esc(s):
    return html.escape(s, quote=False)


def _even_dollars(s):
    """Unescaped $ count outside backticks (display $$ counts as two)."""
    s = re.sub(r"`[^`\n]*`", "", s)
    return len(re.findall(r"(?<!\\)\$", s)) % 2 == 0


def _close_cut(s, limit):
    """Truncate at a space near limit but never inside a $…$ span or word."""
    if len(s) <= limit:
        return s
    cut = s.rfind(" ", 0, limit)
    if cut < 0:
        cut = limit
    head = s[:cut]
    if not _even_dollars(head):
        nxt = s.find("$", cut)
        while nxt != -1 and s[nxt - 1] == "\\":
            nxt = s.find("$", nxt + 1)
        if nxt != -1:
            end = s.find(" ", nxt + 1)
            head = s[: end if end != -1 else min(len(s), nxt + 60)]
        else:
            # no closing $ ahead: drop the dangling opener, else it
            # pairs forward and garbles the slide
            opens = [m.start() for m in re.finditer(r"(?<!\\)\$", head)]
            head = head[: opens[-1]].rstrip() if opens else head
    return head


def rich(s):
    """HTML-escape plus real formatting: **bold**, *italic*, `code`;
    $math$ spans pass through untouched for MathJax."""
    mstore = {}

    def mstash(m):
        k = "\x00MATH%04d\x00" % len(mstore)
        mstore[k] = m.group(0)
        return k

    SHORTOP = re.compile(r"^[\w\s.,+\-%|]*[<>=][\w\s.,+\-%|]+$")
    THOUS = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?")
    KSUF = re.compile(r"\d+k\b")

    def math_keep(content):
        c = content.strip()
        if re.search(r"[\\_^]", c):
            return True
        if re.fullmatch(r"[\d][\d,.\s]*(k|/mo\w*|/M|/message|-per-request)?", c, re.I):
            return True
        if re.search(r"[\[\]:{}()]", c) and len(c) <= 15:
            return True
        if SHORTOP.match(c):
            return True
        if re.fullmatch(r"-?[\d][\d\s.,]*", c):
            return True
        if re.fullmatch(r"[A-Za-z](_[A-Za-z0-9]+)?", c):
            return True
        if "%" in c and len(c) <= 10:
            return True
        if " " not in c and len(c) <= 18:
            return True
        return False

    # pair remaining $ sequentially; escape prose pairs, stash math.
    # (thousands-style currency escaped per-segment so code spans stay raw)
    segs = re.split(r"(`[^`\n]*`)", s)
    for _j in range(0, len(segs), 2):
        t = segs[_j]
        t = re.sub(r"\$(?=\d{1,3}(?:,\d{3})+(?:\.\d+)?)", r"\\$", t)
        t = re.sub(r"\$(?=\d+k\b)", r"\\$", t)
        t = re.sub(r"\$\$.+?\$\$", mstash, t, flags=re.DOTALL)
        pos = [m.start() for m in re.finditer(r"(?<!\\)\$(?!\$)", t)]
        out, last, _i = [], 0, 0
        while _i < len(pos):
            o = pos[_i]
            if _i + 1 < len(pos):
                c = pos[_i + 1]
                if math_keep(t[o + 1:c]):
                    _i += 2
                    continue
                out.append(t[last:o] + "\\$" + t[o + 1:c] + "\\$")
                last = c + 1
                _i += 2
            else:
                if re.match(r"\d", t[o + 1:]):
                    out.append(t[last:o] + "\\$")
                    last = o + 1
                _i += 1
        out.append(t[last:])
        segs[_j] = "".join(out)
    s = "".join(segs)
    s = esc(s)
    s = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"<em>\1</em>", s)
    for k, v in mstore.items():
        s = s.replace(k, v)
    return s


def slug(s, i):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50]
    return f"h2-{i:03d}-{s or 'slide'}"


def parse(src, min_level=2):
    """Split markdown into sections at H1 (+H2 unless min_level=1) boundaries."""
    text = open(src, encoding="utf-8").read()
    pat = r"(?m)^(# )" if min_level == 1 else r"(?m)^(#{1,2} )"
    idx = [m.start() for m in re.finditer(pat, text)]
    chunks = [text[i:j].strip() for i, j in zip(idx, idx[1:] + [len(text)])]
    secs, n = [], 0
    for c in chunks:
        m = re.match(r"(#{1,2} )\s*(.*)", c.split("\n", 1)[0])
        if not m:
            continue
        n += 1
        secs.append({"id": ("h%d-" % len(m.group(1).strip())) + slug(m.group(2), n)[3:],
                     "level": len(m.group(1).strip()),
                     "title": m.group(2).strip(), "body": c})
    return secs


def bullets(body, want=6):
    out = []
    for line in body.split("\n"):
        m = re.match(r"\s*[-*]\s+(.*)", line)
        if m:
            t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", m.group(1)).strip()
            if len(t) > 20:
                out.append(_close_cut(t, 150))
        if len(out) >= want:
            break
    if len(out) < 3:
        for para in re.split(r"\n\n+", body):
            para = para.strip()
            if not para or para.startswith(("```", "|", "#", ">")) or len(para) < 60:
                continue
            t = re.sub(r"\s+", " ", para)
            for s in re.split(r"(?<=[.!?]) +", t):
                if len(s.strip()) > 50:
                    out.append(_close_cut(s.strip(), 160))
                if len(out) >= 5:
                    break
            if len(out) >= 5:
                break
    return out[:want]


def figure(body):
    m = re.search(r"```mermaid\n(.*?)```", body, flags=re.DOTALL)
    return m.group(1).strip() if m else None


def slide_html(kind, kicker, title, bullets_, fig, notes, no, total, part):
    lis = "".join(f"<li>{rich(b)}</li>" for b in bullets_)
    if fig and bullets_:
        body = (f'<div class="cols"><div class="col-list"><ul>{lis}</ul></div>'
                f'<div class="col-fig"><pre class="mermaid">{esc(fig)}</pre></div></div>')
    elif fig:
        body = f'<pre class="mermaid">{esc(fig)}</pre>'
    else:
        body = f"<ul>{lis}</ul>" if lis else "<p><i>See speaker notes.</i></p>"
    cls = "slide " + ("cover" if kind == "cover" else "divider" if kind == "divider" else "")
    return (f'<section class="{cls.strip()}" data-part="{esc(part)}">'
            f'<div class="kicker">{esc(kicker)}</div><h1>{rich(title)}</h1>{body}'
            f'<div class="footer"><span>{esc(part)}</span><span>{no} / {total}</span></div>'
            f"</section>" + (f"<aside class=\"notes\"><b>Speaker notes.</b> {rich(notes)}</aside>" if notes else ""))


CHAPTER_SKIP = {"preface", "acknowledgment", "acknowledgments", "acknowledgement",
                "contents", "glossary", "index of terms", "colophon", "about this edition"}


def build(src, notes_path, out_html, course, chapters=False):
    secs = parse(src, min_level=1 if chapters else 2)
    notes = json.load(open(notes_path, encoding="utf-8")) if notes_path and os.path.exists(notes_path) else {}
    h1s = [s for s in secs if s["level"] == 1]
    h2s = [s for s in secs if s["level"] == 2]
    title = h1s[0]["title"] if h1s else os.path.basename(src)
    if chapters:
        parts = [s["title"] for s in h1s[1:] if s["title"].lower().startswith("part ")]
        content_secs = [s for s in h1s[1:] if s["title"].lower() not in CHAPTER_SKIP
                        and not s["title"].lower().startswith("part ")]
        total = 5 + len(parts) + len(content_secs)
    else:
        parts = [s["title"] for s in h1s[1:]]
        total = 4 + len(h1s) + len(h2s)
    no, slides = 0, []

    def add(kind, kicker, title_, bullets_, fig, note, part):
        nonlocal no
        no += 1
        slides.append(slide_html(kind, kicker, title_, bullets_, fig, note, no, total, part))

    add("cover", course or "Academic slide pack", title, [],
        None, f"Full lecture pack for {title}. Advance with arrow keys; press N for speaker notes; print to PDF for handouts.", title)
    obj = [f"Explain {p.split('—')[0].split(':')[-1].strip().rstrip('.')[:70]}" for p in parts[:4]]
    add("", "Learning objectives", "By the end of this module you will be able to…",
        obj or ["Describe the core concepts", "Apply the controls in practice"], None,
        "Read the four objectives aloud. Tell students each maps to one part of the deck, and the closing discussion returns to them.", title)
    add("", "Roadmap", "Where we are going",
        parts or ["Foundations", "Practice", "Hardening", "Outlook"], None,
        "Walk the roadmap in thirty seconds. Name the part where the key exam concept lives.", title)
    cur_part = title
    for s in secs:
        if chapters and s["title"].lower() in CHAPTER_SKIP:
            continue
        if chapters and s["title"].lower().startswith("part "):
            cur_part = s["title"]
            add("divider", "Module", s["title"], [], None,
                f"Module transition. Pause, recap the previous module in one sentence, then state the question this module answers: {s['title']}.", cur_part)
        elif not chapters and s["level"] == 1 and s is not h1s[0]:
            cur_part = s["title"]
            add("divider", "Module", s["title"], [], None,
                f"Module transition. Pause, recap the previous module in one sentence, then state the question this module answers: {s['title']}.", cur_part)
        elif not chapters and s["level"] == 2:
            n = notes.get(s["id"], {})
            note = n.get("notes", "") if isinstance(n, dict) else ""
            if not note:
                ps = [p for p in re.split(r"\n\n+", s["body"]) if p.strip() and not p.startswith("```")][:2]
                note = "Cover: " + " ".join(re.sub(r"\s+", " ", p)[:300] for p in ps)
            add("", cur_part, s["title"], bullets(s["body"]), figure(s["body"]), note, cur_part)
        elif chapters and s["level"] == 1 and s is not h1s[0]:
            n = notes.get(s["id"], {})
            note = n.get("notes", "") if isinstance(n, dict) else ""
            if not note:
                ps = [p for p in re.split(r"\n\n+", s["body"]) if p.strip() and not p.startswith("```")][:2]
                note = "Cover: " + " ".join(re.sub(r"\s+", " ", p)[:300] for p in ps)
            add("", cur_part, s["title"], bullets(s["body"], want=7), figure(s["body"]), note, cur_part)
    if chapters:
        disc = ["Which failure mode of this pattern would bite first in your system, and what would detect it?",
                "What is the cheapest control in this chapter that still binds the worst case?",
                "When would you deliberately NOT use this pattern?"]
    else:
        disc = ["Where would this control fail in your organisation, and what would detect it?",
                "Which threshold in this module is a policy choice rather than a technical fact?",
                "What evidence would convince a sceptical auditor that the control holds?"]
    add("", "Discussion", "Seminar questions", disc,
        None, "Split the room into pairs for five minutes on question one, then take two reports back.", "Close")
    back = (notes.get("_meta", {}) if isinstance(notes, dict) else {})
    add("", "References", "Sources and provenance",
        [f"Source text: {os.path.basename(src)}",
         f"Speaker notes: {back.get('model', 'extractive')} via {back.get('_backend', 'deterministic fallback')}",
         "Diagrams: book Mermaid sources, rendered offline; maths via vendored MathJax"],
        None, "Point students at the source book for the full proofs and playbooks. State the provenance honestly: notes are study aids, not reviewed publications.", "Close")

    body = "\n".join(slides)
    html_doc = ("<!DOCTYPE html><html><head><meta charset='utf-8'>"
                f"<title>{esc(title)} — slides</title><style>{CSS}</style></head><body>"
                f"<div id='stagewrap'><div id='stage'>{body}<div class='bar' id='bar'></div></div></div>"
                f"<div id='hud'></div><script>{JS}</script>"
                "<script>window.MathJax={tex:{inlineMath:[['$','$']],displayMath:[['$$','$$']],processEscapes:true},svg:{scale:1.0}};</script>"
                "<script src='../../../tools/vendor_assets/mermaid.min.js'></script>"
                "<script src='../../../tools/vendor_assets/mathjax-svg.js'></script>"
                "<script>mermaid.initialize({startOnLoad:false,theme:'neutral',themeVariables:{fontFamily:'\"DejaVu Sans\",sans-serif'}});"
                "addEventListener('load',async function(){"
                "var els=[].slice.call(document.querySelectorAll('.slide'));var errs=[];"
                "var hm=/s(\\d+)/.exec(location.hash);var keep=hm?Math.min(els.length-1,+hm[1]-1):0;"
                "var stage=document.getElementById('stage');var prevT=stage.style.transform;stage.style.transform='none';"
                "try{for(var i=0;i<els.length;i++){els[i].classList.add('active');"
                "var nds=els[i].querySelectorAll('.mermaid');"
                "if(nds.length){try{await mermaid.run({nodes:nds});}"
                "catch(e){errs.push('slide '+(i+1)+': '+e);}}"
                "if(i!==keep)els[i].classList.remove('active');}"
                "}catch(e){errs.push('fatal: '+e);}"
                "stage.style.transform=prevT;"
                "window.__slidesErr=errs.length?errs.join(' | ').slice(0,800):null;"
                "window.__slidesReady=true;});</script>"
                "</body></html>")
    os.makedirs(os.path.dirname(out_html) or ".", exist_ok=True)
    open(out_html, "w", encoding="utf-8").write(html_doc)
    prov = {"deck": os.path.basename(out_html), "source": src,
            "slides": no, "sections": len(secs),
            "diagrams": html_doc.count('class="mermaid"'),
            "notes_backend": back.get("_backend"), "notes_model": back.get("model"),
            "course": course}
    open(os.path.splitext(out_html)[0] + ".provenance.json", "w").write(json.dumps(prov, indent=2) + "\n")
    print(f"WROTE {out_html} ({no} slides)")


def pdf(out_html):
    from playwright.sync_api import sync_playwright
    pdf_path = os.path.splitext(out_html)[0] + ".pdf"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 720})
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file://" + os.path.abspath(out_html), wait_until="domcontentloaded", timeout=120000)
        try:
            pg.wait_for_function("window.__slidesReady===true||window.__slidesErr", timeout=300000)
        except Exception as e:
            raise RuntimeError(f"slides never rendered ({e})")
        if pg.evaluate("window.__slidesErr||null"):
            print("mermaid slide errors (continuing): " + pg.evaluate("window.__slidesErr")[:400], flush=True)
        bad = [e for e in errs if "mermaid" in e.lower() or "mathjax" in e.lower()]
        if bad:
            raise RuntimeError("console: " + bad[0][:200])
        counts = pg.evaluate("({svg: document.querySelectorAll('.mermaid svg').length, mmd: document.querySelectorAll('.mermaid').length, mjx: document.querySelectorAll('mjx-container').length})")
        print(f"  mermaid: {counts['svg']}/{counts['mmd']} rendered, math spans: {counts['mjx']}", flush=True)
        if counts["mmd"] and not counts["svg"]:
            raise RuntimeError("no mermaid diagram rendered")
        import re as _re
        _txt = open(out_html, encoding="utf-8").read()
        _txt = _re.sub(r"<script.*?</script>", "", _txt, flags=_re.DOTALL)
        _txt = _re.sub(r"<pre.*?</pre>", "", _txt, flags=_re.DOTALL)
        _txt = _re.sub(r"<code>.*?</code>", "", _txt, flags=_re.DOTALL)
        if _re.search(r"(?<!\\)\$(?!\$)", _txt) and not counts["mjx"]:
            raise RuntimeError("math present but MathJax rendered nothing")
        pg.pdf(path=pdf_path, width="13.333in", height="7.5in",
               print_background=True, prefer_css_page_size=True)
        b.close()
    print(f"WROTE {pdf_path}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--dump-sections"]:
        src, out = a[1], a[2]
        lvl = 1 if "--level1" in a else 2
        secs = parse(src, min_level=lvl)
        if "--content-only" in a:
            if lvl == 1:
                first = next((s["id"] for s in secs if s["level"] == 1), None)
                secs = [s for s in secs if s["title"].lower() not in CHAPTER_SKIP
                        and not s["title"].lower().startswith("part ")]
                secs = [s for s in secs if not (s["level"] == 1 and s["id"] == first)]
            else:
                secs = [s for s in secs if s["level"] == 2]
        json.dump(secs, open(out, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"WROTE {out}")
    else:
        chapters = "--chapters" in a
        rest = [x for x in a if x != "--chapters"]
        src, notes_p, out = rest[0], rest[1] if len(rest) > 1 else None, rest[2] if len(rest) > 2 else None
        course = None
        if "--course" in rest:
            course = rest[rest.index("--course") + 1]
        build(src, notes_p, out, course, chapters=chapters)
        if "--pdf" in a:
            pdf(out)
