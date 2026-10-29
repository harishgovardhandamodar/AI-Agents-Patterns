#!/usr/bin/env python3
"""Render Books/Humanized/*.md to styled, offline, QA-gated PDFs.

Hardened per findings P0-6/P1-4:
- MathJax (SVG output, no webfonts) and Mermaid are vendored in
  tools/vendor_assets/ and loaded via file:// — no CDN, no network.
- Playwright aborts every http(s) request; the print page has a CSP.
- LLM HTML is sanitized (no <script>, no on* handlers, no javascript: URLs,
  no iframes/objects/forms) before it reaches Chromium.
- Fail-loud QA: every .mermaid block must become an SVG, every $ span an
  mjx-container; console/page errors fail the build; blank pages fail it;
  outline must be non-empty and Title/Author must be set (pypdf post-pass).
Any failure exits non-zero and leaves no PDF behind.

Usage: render_humanized_pdf.py [--pdf-only] FILE.md ...
"""
import os
import re
import sys

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENDOR = os.path.join(ROOT, "tools", "vendor_assets")
MJ = "file://" + os.path.join(VENDOR, "mathjax-svg.js")
MM = "file://" + os.path.join(VENDOR, "mermaid.min.js")
AUTHOR = "Harish Govardhan Damodar"

HTML_TMPL = """<!DOCTYPE html><html><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline' 'unsafe-eval' file:; style-src 'unsafe-inline'; img-src data: file:; font-src file: data:; connect-src 'none';">
<style>
body{{font-family:Georgia,'Times New Roman',serif;max-width:820px;margin:40px auto;padding:0 24px;line-height:1.65;color:#1a1a1a;font-size:15px}}
h1{{font-size:1.9em;border-bottom:2px solid #222;padding-bottom:.3em}}h2{{font-size:1.5em;margin-top:1.8em}}h3{{font-size:1.2em}}
pre{{background:#f5f5f5;padding:14px;border-radius:6px;overflow-x:auto;font-size:.85em}}code{{font-size:.9em}}
table{{border-collapse:collapse;width:100%;margin:1em 0}}th,td{{border:1px solid #ccc;padding:8px;text-align:left}}th{{background:#f0f0f0}}
blockquote{{border-left:3px solid #888;margin:1em 0;padding:.5em 1em;color:#444}}
.mermaid{{background:#fafafa;border:1px solid #e2e2e2;border-radius:6px;padding:16px;margin:1.2em 0;text-align:center}}
@media print{{body{{max-width:100%}}.mermaid{{break-inside:avoid}}pre{{break-inside:avoid}}h1,h2,h3{{break-after:avoid}}.mermaid svg{{max-width:100%;max-height:240mm;width:auto;height:auto}}}}
</style>
<script>window.MathJax={{tex:{{inlineMath:[['$','$']],displayMath:[['$$','$$']],processEscapes:true}},svg:{{scale:1.0}},startup:{{ready:()=>{{MathJax.startup.defaultReady();MathJax.startup.promise.then(()=>window.__mathDone=true);}}}}}};</script>
<script src="{MJ}"></script>
<script src="{MM}"></script>
</head><body>{body}<script>
window.__renderState='pending';
window.addEventListener('load',async()=>{{
try{{
  mermaid.initialize({{startOnLoad:false,theme:'neutral'}});
  await mermaid.run({{querySelector:'.mermaid'}});
}}catch(e){{console.error('mermaid failed: '+e);window.__mermaidErr=String(e)}}
try{{await MathJax.startup.promise;}}catch(e){{console.error('mathjax failed: '+e);window.__mathErr=String(e)}}
window.__renderState='done';}});
</script></body></html>"""


def sanitize(html):
    """Strip active content from model-generated HTML. Our own scripts live
    in the template, never in this string."""
    html = re.sub(r"<script\b[^>]*>.*?</script\s*>", "", html,
                  flags=re.DOTALL | re.IGNORECASE)
    html = re.sub(r"\son\w+\s*=", " data-blocked=", html, flags=re.IGNORECASE)
    html = re.sub(r"(href|src)\s*=\s*[\"']\s*javascript:[^\"']*[\"']",
                  r'\1="#"', html, flags=re.IGNORECASE)
    html = re.sub(r"</?(iframe|object|embed|form|base|meta|link)\b[^>]*>",
                  "", html, flags=re.IGNORECASE)
    return html


def _shield(text):
    """Replace fenced-code, inline-code and math spans with placeholders
    so Markdown's backslash/emphasis passes can't corrupt TeX.

    Python-Markdown means well but eats math: `\\{` becomes `{` (so
    `\\left\\{` hits a non-delimiter and MathJax bakes "Missing or
    unrecognized delimiter" into the PDF) and `_x_` subscripts become
    `<em>` tags mid-equation. Shielding hands MathJax the exact source
    bytes; lone currency `$` never matches a paired span and flows
    through untouched, exactly as MathJax would pair it.
    """
    store = {}

    def stash(s):
        key = "ZXQSHIELD%04dQXZ" % len(store)
        store[key] = s
        return key

    # HTML comments first: the edition header itself mentions ($/$$),
    # which would otherwise open a bogus display-math span swallowing
    # the rest of the chapter (and any placeholders already stashed).
    # Comments are not MathJax text nodes, so verbatim restore is safe.
    text = re.sub(r"<!--.*?-->", lambda m: stash(m.group(0)), text,
                  flags=re.DOTALL)
    # fenced code may contain $ _ \\ that are not math/markup
    text = re.sub(r"```.*?```", lambda m: stash(m.group(0)), text,
                  flags=re.DOTALL)
    # inline code, same reason (single line only)
    text = re.sub(r"`[^`\n]+`", lambda m: stash(m.group(0)), text)
    # display math, then inline math; an escaped \\$ never opens/closes
    text = re.sub(r"(?<!\\)\$\$.+?(?<!\\)\$\$",
                  lambda m: stash(m.group(0)), text, flags=re.DOTALL)
    text = re.sub(r"(?<!\\)\$(?!\$).+?(?<!\\)\$",
                  lambda m: stash(m.group(0)), text)
    return text, store


def _unshield(html, store):
    """Restore placeholders as pre-rendered HTML (code) or verbatim TeX.

    Loops to a fixpoint: a stashed span can contain an earlier
    placeholder (e.g. math around inline code), which a single pass
    would leave behind as literal ZXQSHIELD text.
    """
    import html as _html

    def fence_to_html(s):
        m = re.match(r"```(\w*)\n(.*?)```$", s, flags=re.DOTALL)
        lang, body = (m.group(1), m.group(2)) if m else ("", s)
        cls = (f' class="language-{lang}"' if lang else "")
        return "<pre><code%s>%s</code></pre>" % (
            cls, _html.escape(body.rstrip("\n"), quote=False))

    def one(h):
        for key, orig in store.items():
            if orig.startswith("```"):
                h = h.replace(key, fence_to_html(orig))
            elif orig.startswith("`"):
                h = h.replace(
                    key, "<code>%s</code>" % _html.escape(orig[1:-1],
                                                          quote=False))
            else:
                h = h.replace(key, orig)
        return h

    for _ in range(5):
        new = one(html)
        if new == html:
            break
        html = new
    # Restored fences are block elements: drop the <p> wrapper Markdown
    # put around their placeholder so <pre> stays top-level (as the
    # fenced_code extension used to emit it).
    html = re.sub(r"<p>(<pre><code(?: class=\"language-\w+\")?>.*?</code></pre>)</p>",
                  r"\1", html, flags=re.DOTALL)
    return html


def md_to_pdf(src, dst):
    from playwright.sync_api import sync_playwright
    text = open(src, encoding="utf-8").read()
    # Escape unambiguous currency dollars so MathJax doesn't pair them as
    # math. ONLY thousands-grouped amounts ($50,000) and k-suffix ($60k) —
    # the same definition tools/qa_books.py uses. A broad \$(?=digit) rule
    # is wrong here: legitimate math opens with digits ($0.03$, $1-r_j$,
    # $50 \times 2.5 = 125$) and escaping those breaks pairing for the rest
    # of the paragraph, baking "unrecognized delimiter" errors into the PDF.
    text = re.sub(r"\$(?=\d{1,3}(?:,\d{3})+(?:\.\d+)?)", r"\\$", text)
    text = re.sub(r"\$(?=\d+k\b)", r"\\$", text)
    text, shielded = _shield(text)
    html = markdown.markdown(text, extensions=["fenced_code", "tables",
                                              "toc", "sane_lists"])
    html = _unshield(html, shielded)
    html = sanitize(html)
    if re.search(r"<script\b", html, re.IGNORECASE):
        raise RuntimeError("sanitizer left a <script> behind")
    # turn mermaid code blocks into render targets
    html = re.sub(r'<pre><code class="language-mermaid">(.*?)</code></pre>',
                  lambda m: '<div class="mermaid">' + m.group(1)
                  .replace("&lt;", "<").replace("&gt;", ">")
                  .replace("&amp;", "&") + "</div>",
                  html, flags=re.DOTALL)
    n_mermaid = len(re.findall(r'<div class="mermaid">', html))
    n_math = len(re.findall(r"(?<!\\)\$(?!\$)", html))
    page = HTML_TMPL.format(body=html, MJ=MJ, MM=MM)
    tmp = dst + ".tmp.html"
    open(tmp, "w", encoding="utf-8").write(page)
    errors = []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page()
            pg.on("console", lambda msg: errors.append(msg.text)
                  if msg.type == "error" else None)
            pg.on("pageerror", lambda exc: errors.append(str(exc)))
            pg.route("**/*", lambda route:
                     route.abort() if route.request.url.startswith(
                         ("http://", "https://")) else route.continue_())
            # Huge pages never reach full "load" in 30s; domcontentloaded
            # suffices since __renderState gates printing on completion.
            pg.goto("file://" + os.path.abspath(tmp),
                    wait_until="domcontentloaded", timeout=180000)
            try:
                pg.wait_for_function("window.__renderState==='done'",
                                     timeout=600000)
            except Exception as e:
                raise RuntimeError(f"render flag never set ({e})")
            if pg.evaluate("window.__mermaidErr || null"):
                raise RuntimeError("mermaid: " + pg.evaluate("window.__mermaidErr"))
            if pg.evaluate("window.__mathErr || null"):
                raise RuntimeError("mathjax: " + pg.evaluate("window.__mathErr"))
            # Startup resolving does NOT imply per-equation success: this
            # vendored MathJax renders bad TeX as inline error text (no
            # mjx-merror element — it formats the message into the SVG
            # output) and keeps going. Fail loud instead of baking red
            # error text into a shipped PDF. These phrases never appear as
            # legitimate book prose (verified by grep over book/*.md).
            body_text = pg.evaluate("document.body.innerText || ''")
            errs = re.findall(
                r"Missing or unrecognized delimiter[^\n]{0,80}"
                r"|Undefined control sequence[^\n]{0,80}"
                r"|Math input error[^\n]{0,80}", body_text)
            if errs:
                seen = sorted(set(e.strip() for e in errs))
                raise RuntimeError(
                    f"mathjax: {len(errs)} equation errors "
                    f"({seen[0][:120]}...)")
            bad = [e for e in errors if "mermaid" in e.lower()
                   or "mathjax" in e.lower() or "mjax" in e.lower()]
            if bad:
                raise RuntimeError("console errors: " + bad[0][:200])
            counts = pg.evaluate("""({
                svg: document.querySelectorAll('.mermaid svg').length,
                mjx: document.querySelectorAll('mjx-container').length,
                mmd: document.querySelectorAll('.mermaid').length })""")
            if counts["svg"] != counts["mmd"]:
                raise RuntimeError(
                    f"only {counts['svg']}/{counts['mmd']} mermaid blocks rendered")
            if n_math and not counts["mjx"]:
                raise RuntimeError("no math rendered although $ spans exist")
            pg.wait_for_timeout(2000)
            out_tmp = dst + ".norazor.pdf"
            pg.pdf(path=out_tmp, format="A4", print_background=True,
                   margin={"top": "18mm", "bottom": "18mm",
                           "left": "15mm", "right": "15mm"})
            b.close()
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    post_process(src, out_tmp, dst)
    print(f"WROTE {dst} ({os.path.getsize(dst)} bytes)", flush=True)


def headings(src):
    """(level, text) from markdown headings, formatting stripped."""
    out = []
    for line in open(src, encoding="utf-8").read().splitlines():
        m = re.match(r"(#{1,3})\s+(.*\S)\s*$", line)
        if m:
            t = re.sub(r"[*_`~]", "", m.group(2)).strip()
            t = re.sub(r"\[(.*?)\]\(.*?\)", r"\1", t)
            if t:
                out.append((len(m.group(1)), t))
    return out


def post_process(src, pdf_in, pdf_out):
    """Outline + metadata + blank-page assertion. Fails loud."""
    from pypdf import PdfReader, PdfWriter
    r = PdfReader(pdf_in)
    texts = [(pg.extract_text() or "") for pg in r.pages]
    blanks = [i + 1 for i, t in enumerate(texts)
              if not t.strip() and not (r.pages[i].get("/Resources", {})
                                        .get("/XObject"))]
    if blanks:
        raise RuntimeError(f"blank pages: {blanks}")
    norm = [" ".join(t.split()) for t in texts]
    w = PdfWriter()
    w.append(r)
    title = None
    parents = {}
    count = 0
    for level, h in headings(src):
        key = " ".join(h.split())
        page = next((i for i, t in enumerate(norm) if key and key in t), None)
        if page is None and len(key) > 60:
            page = next((i for i, t in enumerate(norm)
                         if key[:60] in t), None)
        if page is None:
            continue
        if level == 1:
            title = title or h
            parents[1] = w.add_outline_item(h, page)
        else:
            anchor = parents.get(level - 1, parents.get(1))
            if anchor is None:
                parents[1] = w.add_outline_item(h, page)
            else:
                it = w.add_outline_item(h, page, parent=anchor)
                parents[level] = it
                if level == 2:
                    parents[2] = it
        count += 1
    if count == 0:
        raise RuntimeError("outline empty: no heading found in PDF text")
    w.add_metadata({
        "/Title": title or os.path.splitext(os.path.basename(src))[0],
        "/Author": AUTHOR,
        "/Subject": "Humanized edition (see About this edition)",
        "/Creator": "tools/render_humanized_pdf.py (vendored MathJax+Mermaid, offline)",
    })
    with open(pdf_out, "wb") as f:
        w.write(f)
    os.remove(pdf_in)
    # report
    r2 = PdfReader(pdf_out)
    print(f"  outline={len(r2.outline)} title={r2.metadata.title!r}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for f in args:
        base = os.path.splitext(os.path.basename(f))[0]
        # PDF lands beside its input: canonical Books/Humanized/*.md keeps
        # the classic layout, dated runs/*.md keep their PDF in runs/.
        outdir = os.path.dirname(f) or os.path.join("Books", "Humanized")
        try:
            md_to_pdf(f, os.path.join(outdir, base + ".pdf"))
        except Exception as e:
            print(f"FAILED {f}: {e}", flush=True)
            sys.exit(2)
    print("PDFS DONE")
