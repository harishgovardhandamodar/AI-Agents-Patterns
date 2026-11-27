#!/usr/bin/env python3
"""Generate academic speaker notes for slide sections, via Axiom first.

Usage: gen_slide_notes.py <SECTIONS.json> <NOTES.json>
Env: AXIOM_OLLAMA_URL (default http://100.101.3.115:11434),
     LOCAL_OLLAMA_URL (default http://127.0.0.1:11434),
     NOTES_MODEL (default qwen3.8:27b).

Reads a sections file (list of {id, title, body}) produced by
tools/build_slides.py --dump-sections, writes {id: {notes,...}} with a
_meta record naming the backend actually used. Resumable: existing ids
are skipped. Deterministic extractive fallback when no backend answers.
"""
import hashlib
import json
import os
import re
import sys
import time
import urllib.request

MODEL = os.environ.get("NOTES_MODEL", "quai-gemma-4-12b-it-qat:latest")
AXIOM = os.environ.get("AXIOM_OLLAMA_URL", "http://100.101.3.115:11434").rstrip("/")
LOCAL = os.environ.get("LOCAL_OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")

SYSTEM = (
    "You write spoken lecture notes for one university slide. Rules: "
    "90 to 130 words of plain spoken English, no markdown, no bullets, no headings. "
    "Ground every claim ONLY in the section text; never invent facts, numbers, names, or citations. "
    "Start with the single takeaway, then why it matters, then one concrete example from the text. "
    "Speak any mathematics in words (never read symbols aloud). "
    "Output the notes only."
)


def _tags(base):
    try:
        req = urllib.request.Request(base + "/api/tags", headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=8) as r:
            if r.status != 200:
                return []
            return [m.get("name") for m in json.load(r).get("models", [])]
    except Exception:
        return []


def pick_backend():
    """Axiom first (user requirement); local fallback. Returns (label, url)."""
    if MODEL in _tags(AXIOM) or _tags(AXIOM):
        return ("axiom", AXIOM)
    return ("local", LOCAL)


def extractive(title, body):
    """Deterministic fallback: takeaway + first two substantive sentences."""
    paras = [p.strip() for p in re.split(r"\n\n+", body) if p.strip()]
    paras = [p for p in paras if not p.startswith("```") and not p.startswith("|") and len(p) > 40]
    sents = []
    for p in paras[:3]:
        p = re.sub(r"[#*_`>\[\]()]", "", p)
        sents += [s.strip() for s in re.split(r"(?<=[.!?]) +", p) if len(s.strip()) > 30]
    take = "The takeaway: " + re.sub(r"^#+\s*", "", title).strip() + "."
    return " ".join([take] + sents[:3])[:900]


def call(url, title, body):
    trick = re.sub(r"```.*?```", "[diagram omitted]", body, flags=re.DOTALL)
    trick = trick[:2500]
    payload = {
        "model": MODEL, "stream": False,
        "system": SYSTEM,
        "prompt": f"Slide title: {title}\nSection text:\n{trick}",
        "options": {"temperature": 0.3, "top_p": 0.9, "num_ctx": 8192, "num_predict": 512},
    }
    req = urllib.request.Request(url + "/api/generate", json.dumps(payload).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        out = json.load(r)["response"].strip()
    out = re.sub(r"\s+", " ", out)
    if len(out.split()) < 40 or len(out.split()) > 260:
        raise RuntimeError(f"notes length out of band ({len(out.split())} words)")
    return out


def main(src, dst):
    sections = json.load(open(src, encoding="utf-8"))
    sha = hashlib.sha256(open(src, "rb").read()).hexdigest()
    done = json.load(open(dst, encoding="utf-8")) if os.path.exists(dst) else {}
    meta = done.get("_meta")
    if meta and meta.get("sections_sha256") != sha:
        sys.exit("refusing resume: sections file changed; use a fresh notes path")
    backend, base = pick_backend() if "_backend" not in (meta or {}) else (meta["_backend"], meta["_url"])
    if meta and meta.get("model") != MODEL:
        sys.exit("refusing resume: model changed; use a fresh notes path")
    done["_meta"] = {"sections_sha256": sha, "model": MODEL,
                     "_backend": backend, "_url": base,
                     "note": "axiom-first per requirement; fallback recorded honestly"}
    print(f"backend={backend} model={MODEL} sections={len(sections)}", flush=True)
    for i, s in enumerate(sections):
        sid = s["id"]
        if sid in done and isinstance(done[sid], dict) and done[sid].get("notes"):
            continue
        t0 = time.time()
        try:
            notes = call(base, s["title"], s["body"])
            how = "llm"
        except Exception as e:
            print(f"  [{i+1}/{len(sections)}] llm failed ({type(e).__name__}); extractive fallback", flush=True)
            notes = extractive(s["title"], s["body"])
            how = "extractive"
        done[sid] = {"notes": notes, "how": how, "backend": backend,
                     "model": MODEL if how == "llm" else None,
                     "took_s": round(time.time() - t0, 1)}
        json.dump(done, open(dst, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"  [{i+1}/{len(sections)}] {sid} ({how}, {done[sid]['took_s']}s)", flush=True)
    print(f"WROTE {dst}", flush=True)


main(*sys.argv[1:3])
