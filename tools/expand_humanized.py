#!/usr/bin/env python3
"""Expand one book section-by-section with qwen3.6:27b. Resumable via checkpoint.
Usage: expand_book.py <SRC.md> <DST.md> <CKPT.json>
Chunking identical to pilot split; packs only when >100 atomic sections."""
import hashlib, json, os, re, sys, time, urllib.request

MODEL = os.environ.get("EXPAND_MODEL", "qwen3.6:27b")
URL = os.environ.get("EXPAND_URL", "http://127.0.0.1:11434/api/generate")
PACK_AT = 100
MAX_CHARS = 4000

SYSTEM = """You are rewriting one section of a practitioner's book on agentic AI design patterns. Rewrite it in a natural human voice: vary sentence length, prefer concrete words, cut throat-clearing. But ALSO expand it substantially:
1. Detailed explanation: unpack every claim, move, and control — why it works, how it fails, worked mini-examples with concrete numbers taken from the text.
2. Formal mathematics: where a claim admits formalization (idempotency, retry budgets, quorum/dual-control rules, determinism, halt conditions, complexity, coverage), add Definition/Theorem/Proof blocks. Proofs must be real, step-by-step, and only formalize what the section actually claims.
Formatting rules (must follow exactly):
- Typeset ALL math with $...$ inline and $$...$$ display. NEVER use ```latex fences, \\textbf, \\begin/\\end, or \\[ \\].
- Mark blocks as **Definition n.**, **Theorem n.**, *Proof.* in markdown. End proofs with ∎.
- Keep markdown structure and heading levels. Keep all mermaid diagrams exactly. Keep counsel-verification bullets and their verdicts.
- Preserve every fact, number, unit, date, name and quotation from the original. Never invent empirical data, benchmarks, or citations. Output the section only, starting with its heading.
- NEVER use `$` for currency or dollar amounts (write USD 8 million, never $8 million): `$...$` is reserved for mathematics, and a stray dollar sign opens a math span that corrupts rendering. Currency always in words/USD.
EVIDENCE RULES (non-negotiable):
- Annotate before you formalize. Every new claim must trace to the input
  section or be explicitly labelled illustrative ("for example", "say,",
  "illustrative"). Never present an invented ID, number, or schema field
  as if it came from the repository.
- Formalize only where a real invariant exists (a bound, a rule with a
  checkable condition, a defined protocol). If no theorem exists, write an
  *Argument.* or *Sketch.* block instead of a *Proof.* — a forced proof of
  nothing is worse than an honest argument.
MANDATORY OUTPUT REQUIREMENTS (non-negotiable):
- Your output MUST be LONGER than the input section (expand, do not summarize or merely paraphrase).
- Your output MUST contain at least one **Definition**, one **Theorem**, and one *Proof.* block with real $...$/$$...$$ mathematics.
- If no obvious theorem exists, formalize the section's core control as a state-transition rule and prove it preserves its invariant.
A short paraphrase without mathematics is a FAILED response."""

EDITION_PAGE = "## About this edition (read this first)\n\nThis edition was **expanded section-by-section by `{model}`**\n(Ollama, temperature {temp}, no seed) through `{tool}`, whose gate checks length plus Definition/Theorem/Proof markers — **not truth, not schema validity, not duplication**. Sections that failed all retries were published best-effort. **No independent human has verified this output.**\nWorked examples that name IDs, validators, or environment variables that do not resolve in `data/` or `tools/` are **illustrative fiction, not this repository's schema**. The counsel/researcher voices are **editorial personas, not independent reviewers of this expansion**.\nMachine-readable provenance: `{sidecar}` — or see the per-job report in `Books/Humanized/runs/`. Verify every claim against `data/` before relying on it.\n"


def atomic_sections(text):
    idx = [m.start() for m in re.finditer(r'(?m)^(#{1,2} )', text)]
    return [text[i:j].strip() for i, j in zip(idx, idx[1:] + [len(text)])]

def chunks(text):
    secs = atomic_sections(text)
    if len(secs) <= PACK_AT:
        return secs
    out, buf, blen = [], [], 0
    for s in secs:
        new_part = s.startswith("# ") and not s.startswith("## ")
        if buf and (blen + len(s) > MAX_CHARS or new_part):
            out.append("\n\n".join(buf)); buf, blen = [], 0
        buf.append(s); blen += len(s)
    if buf:
        out.append("\n\n".join(buf))
    return out

PROMPT_VERSION = "2026-10-28.2-annotate-first"


def _passes_checks(sec, out):
    if len(out) < max(800, int(len(sec) * 1.2)):
        return False, "too short"
    for marker in ("**Definition", "**Theorem"):
        if marker not in out:
            return False, "missing " + marker.strip("*")
    if "*Proof" not in out and "*Argument" not in out and "*Sketch" not in out:
        return False, "missing reasoning block (*Proof*/*Argument*/*Sketch*)"
    return True, "ok"


def call(sec, retries=4):
    body = {"model": MODEL, "stream": False, "system": SYSTEM,
            "prompt": "Rewrite and expand this section:\n\n" + sec,
            "options": {"temperature": 0.7, "top_p": 0.95,
                        "num_ctx": 32768, "num_predict": 8192}}
    best, best_note = "", "none"
    for a in range(retries):
        try:
            req = urllib.request.Request(URL, json.dumps(body).encode(),
                                         {"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=1500) as r:
                out = json.load(r)["response"].strip()
        except Exception as e:
            print(f"  [retry {a+1}] {e}", flush=True)
            time.sleep(10)
            continue
        ok, note = _passes_checks(sec, out)
        if len(out) > len(best):
            best, best_note = out, note
        if ok:
            return out
        print(f"  [check failed: {note}; {len(out)}ch] nudging and retrying", flush=True)
        body["prompt"] = ("Your previous response FAILED the requirements (%s). "
                          "Respond again with a LONGER expansion that includes "
                          "**Definition**, **Theorem** and *Proof.* blocks with $ math. "
                          "Original section:\n\n" % note) + sec
    print(f"  [NEEDS-REVIEW kept best: {best_note}]", flush=True)
    if not best:
        raise RuntimeError("model call failed")
    return best

def main(src, dst, ckpt):
    secs = chunks(open(src, encoding="utf-8").read())
    print(f"{src}: {len(secs)} chunks", flush=True)
    raw = open(src, encoding="utf-8").read()
    sha = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    if os.path.dirname(ckpt):
        os.makedirs(os.path.dirname(ckpt), exist_ok=True)
    done = json.load(open(ckpt, encoding="utf-8")) if os.path.exists(ckpt) else {}
    meta = done.get("_meta")
    if meta and (meta.get("source_sha256") != sha or meta.get("model") != MODEL):
        print(f"REFUSING resume: checkpoint is for a different source or model "
              f"({meta.get('source_sha256', '?')[:12]} / {meta.get('model', '?')})", flush=True)
        sys.exit("re-run with a fresh checkpoint path")
    done["_meta"] = {"source_sha256": sha, "model": MODEL,
                      "prompt_version": PROMPT_VERSION}
    print(f"resuming: {len(done)} cached", flush=True)
    for i, s in enumerate(secs):
        if str(i) in done:
            continue
        t0 = time.time()
        done[str(i)] = call(s)
        json.dump(done, open(ckpt, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"  [{i+1}/{len(secs)}] {len(s)}ch -> {len(done[str(i)])}ch in {time.time()-t0:.0f}s :: {s.splitlines()[0][:60]}", flush=True)
    out = "\n\n".join(done[str(i)] for i in range(len(secs)))
    import datetime as _dt  # local import: keeps top-level deps untouched
    edition = EDITION_PAGE.format(
        model=MODEL, temp=0.7, tool="tools/expand_humanized.py",
        sidecar=os.path.splitext(dst)[0] + ".provenance.json",
        date=_dt.date.today().isoformat())
    header = ("<!-- Expanded: %s (temp 0.7). Human-voiced explanations + formal math ($/$$). "
              "Proofs formalize chapter claims only; verify before relying on them. -->\n\n" % MODEL)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8").write(header + edition + "\n" + out.strip() + "\n")
    print(f"WROTE {dst} ({len(out)} chars)", flush=True)

main(*sys.argv[1:4])
