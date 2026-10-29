#!/usr/bin/env python3
"""Per-job summary reports for book-writing jobs: yield, quality, time,
token ingress/egress, and power.

Usage (expansion):
    expand_report.py --src SRC.md --dst DST.md --ckpt CKPT.json
                     --metrics METRICS.jsonl --model MODEL --backend BACKEND
                     --t-start EPOCH --t-end EPOCH --outdir DIR [--power-base URL]
Writes <DIR>/EXPAND-<stem>-<ts>.json and .md. Prints the .md path.
Power comes from the axiom power observer (/api/power); when unreachable
the report records power as unavailable rather than guessing.
"""
import argparse
import datetime
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request


def _read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def yield_stats(src, dst):
    s = _read(src)
    d = _read(dst)
    return {
        "src_chars": len(s),
        "dst_chars": len(d),
        "expansion_ratio": round(len(d) / max(1, len(s)), 2),
        "dst_bytes": os.path.getsize(dst),
    }


def quality_stats(dst):
    text = _read(dst)
    code_free = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    code_free = re.sub(r"`[^`\n]+`", " ", code_free)
    code_free = re.sub(r"<!--.*?-->", " ", code_free, flags=re.DOTALL)
    body = code_free.replace("\\$", "  ")
    body = re.sub(r"\$\$.+?\$\$", " ", body, flags=re.DOTALL)
    prev = None
    while prev != body:
        prev = body
        body = re.sub(r"\$.+?\$", " ", body, flags=re.DOTALL)
    strays = len(re.findall(r"\$", body))
    return {
        "definitions": len(re.findall(r"\*\*Definition \d+", text)),
        "theorems": len(re.findall(r"\*\*Theorem \d+", text)),
        "proofs": len(re.findall(r"\*Proof\.", text)),
        "math_markers": len(re.findall(r"\$[^$\n]+\$", text)),
        "latex_leaks": (text.count("```latex") + text.count(chr(92) + "textbf")
                         + text.count(chr(92) + "begin") + text.count(chr(92) + "[")),
        "mermaid_blocks": len(re.findall(r"```mermaid", text)),
        "unpaired_math": strays,
    }


def source_mermaid(src):
    return len(re.findall(r"```mermaid", _read(src)))


def token_stats(metrics_path, t_start=None, t_end=None):
    recs = []
    if metrics_path and os.path.exists(metrics_path):
        with open(metrics_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        recs.append(json.loads(line))
                    except ValueError:
                        pass
    # Resumed jobs share one metrics log across runs: an optional
    # [t_start, t_end] window scopes token counts to this job only.
    # Records without a t_end stamp predate windowing — keep them only
    # when no window is requested.
    if t_start is not None or t_end is not None:
        lo = t_start if t_start is not None else float("-inf")
        hi = t_end if t_end is not None else float("inf")
        recs = [r for r in recs
                if isinstance(r.get("t_end"), (int, float))
                and lo <= r["t_end"] <= hi]
    pin = sum(a.get("prompt_tokens", 0)
              for r in recs for a in r.get("attempts", []))
    gen = sum(a.get("gen_tokens", 0)
              for r in recs for a in r.get("attempts", []))
    gen_ms = sum(a.get("gen_ms", 0)
                 for r in recs for a in r.get("attempts", []))
    walls = [r.get("wall_s", 0) for r in recs if r.get("wall_s")]
    return {
        "chunks": len(recs),
        "retried_chunks": sum(1 for r in recs if len(r.get("attempts", [])) > 1),
        "unaccepted_chunks": sum(1 for r in recs if not r.get("accepted", True)),
        "ingress_prompt_tokens": pin,
        "egress_gen_tokens": gen,
        "total_tokens": pin + gen,
        "decode_throughput_tps": round(gen / max(1, gen_ms / 1000.0), 1),
        "avg_chunk_wall_s": round(sum(walls) / len(walls), 1) if walls else 0,
    }


def power_stats(power_base, t_start, t_end):
    """Ask the axiom power observer for the exact job window."""
    out = {"available": False}
    if not power_base:
        out["error"] = "no power backend configured"
        return out
    qs = urllib.parse.urlencode({
        "from": datetime.datetime.fromtimestamp(t_start,
                                                datetime.timezone.utc).isoformat(),
        "to": datetime.datetime.fromtimestamp(t_end,
                                              datetime.timezone.utc).isoformat(),
        "include_raw": "0",
    })
    try:
        req = urllib.request.Request(power_base.rstrip("/") + "/api/power?" + qs,
                                     headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
    except Exception as e:
        out["error"] = f"{type(e).__name__}"
        return out
    summ = (d.get("summary") or {})
    by_src = {}
    for s in d.get("sources", []) or []:
        st = s.get("stats") or {}
        by_src[s.get("source")] = {
            "avg_w": st.get("avg_w"), "latest_w": st.get("latest_w"),
            "max_w": st.get("max_w"), "energy_wh": st.get("energy_wh"),
            "samples": st.get("samples"),
        }
    tot = (summ.get("system") or {})
    gpus = sum((by_src.get(k) or {}).get("energy_wh") or 0
               for k in by_src if k.startswith("gpu:"))
    out.update({
        "available": True,
        "window_s": round(t_end - t_start),
        "sources": by_src,
        "system_avg_w": (summ.get("system") or {}).get("avg_w"),
        "system_energy_wh": tot.get("energy_wh"),
        "gpu_energy_wh": round(gpus, 3) if gpus else None,
    })
    return out


def build_report(args):
    t0 = time.time()
    ckpt = {}
    if args.ckpt and os.path.exists(args.ckpt):
        try:
            ckpt = json.load(open(args.ckpt, encoding="utf-8"))
        except ValueError:
            ckpt = {}
    ckpt.pop("_meta", None)
    y = yield_stats(args.src, args.dst)
    q = quality_stats(args.dst)
    q["mermaid_src"] = source_mermaid(args.src)
    q["mermaid_delta"] = q["mermaid_blocks"] - q["mermaid_src"]
    tok = token_stats(args.metrics, args.t_start, args.t_end)
    power = power_stats(args.power_base, args.t_start, args.t_end)
    wall = args.t_end - args.t_start
    report = {
        "kind": "expansion",
        "source": args.src,
        "output": args.dst,
        "model": args.model,
        "backend": args.backend,
        "started": datetime.datetime.fromtimestamp(
            args.t_start, datetime.timezone.utc).isoformat(),
        "finished": datetime.datetime.fromtimestamp(
            args.t_end, datetime.timezone.utc).isoformat(),
        "wall_s": round(wall),
        "wall_hms": str(datetime.timedelta(seconds=int(wall))),
        "chunks_cached": len(ckpt),
        "yield": y,
        "quality": q,
        "tokens": tok,
        "power": power,
        "generated_by": "tools/expand_report.py",
    }
    stem = re.sub(r"\W+", "_",
                  os.path.splitext(os.path.basename(args.dst))[0]).strip("_")
    ts = time.strftime("%Y%m%d-%H%M%S", time.gmtime(args.t_end))
    os.makedirs(args.outdir, exist_ok=True)
    base = os.path.join(args.outdir, args.tag or f"EXPAND-{stem}-{ts}")
    json.dump(report, open(base + ".json", "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
    md = render_md(report)
    open(base + ".md", "w", encoding="utf-8").write(md)
    print(base + ".md")
    return base + ".md"


def fmt(v, digits=1):
    if v is None:
        return "n/a"
    try:
        return f"{float(v):.{digits}f}"
    except (TypeError, ValueError):
        return str(v)


def render_md(r):
    y, q, tok, p = r["yield"], r["quality"], r["tokens"], r["power"]
    L = [f"# Expansion report: `{os.path.basename(r['output'])}`",
         "",
         f"Model `{r['model']}` via `{r['backend']}` · "
         f"{r['started']} → {r['finished']} ({r['wall_hms']}) · "
         f"{r['chunks_cached']} chunks (resume-safe).",
         "",
         "## Yield",
         "",
         f"- Source: {y['src_chars']:,} chars → output: {y['dst_chars']:,} chars "
         f"({y['dst_bytes'] / 1048576:.2f} MB) — **{y['expansion_ratio']}x**.",
         f"- Formal blocks: {q['definitions']} definitions, {q['theorems']} "
         f"theorems, {q['proofs']} proofs; {q['math_markers']} `$` math markers.",
         "",
         "## Quality",
         "",
         f"- Latex leakage markers: {q['latex_leaks']}; unpaired `$`: "
         f"{q['unpaired_math']}.",
         f"- Mermaid diagrams: {q['mermaid_blocks']} in output vs "
         f"{q['mermaid_src']} in source "
         f"({'MATCH' if q['mermaid_delta'] == 0 else 'DELTA ' + str(q['mermaid_delta']) }).",
         "",
         "## Time",
         "",
         f"- Wall: {r['wall_hms']} for {tok['chunks']} chunks "
         f"(avg {tok['avg_chunk_wall_s']} s/chunk).",
         f"- Retried chunks: {tok['retried_chunks']}; unaccepted: "
         f"{tok['unaccepted_chunks']}.",
         "",
         "## Tokens (Ollama counters)",
         "",
         f"- Ingress (prompt): {tok['ingress_prompt_tokens']:,} tok.",
         f"- Egress (generated): {tok['egress_gen_tokens']:,} tok.",
         f"- Total: {tok['total_tokens']:,} tok at "
         f"{tok['decode_throughput_tps']} tok/s decode.",
         "",
         "## Power (axiom observer, job window)",
         ""]
    if p.get("available"):
        L.append(f"- System avg: {fmt(p.get('system_avg_w'))} W; "
                 f"system energy: {fmt(p.get('system_energy_wh'), 3)} Wh; "
                 f"GPU energy: {fmt(p.get('gpu_energy_wh'), 3)} Wh "
                 f"over {p.get('window_s')} s.")
        for src, st in sorted((p.get("sources") or {}).items()):
            L.append(f"- `{src}`: avg {fmt(st.get('avg_w'))} W, "
                     f"max {fmt(st.get('max_w'), 0)} W, "
                     f"energy {fmt(st.get('energy_wh'), 3)} Wh "
                     f"({st.get('samples')} samples).")
        if tok["egress_gen_tokens"] and p.get("system_energy_wh"):
            L.append(f"- Rated: {tok['egress_gen_tokens'] / max(p['system_energy_wh'], 1e-9):,.0f} "
                     f"generated tok/Wh (system).")
    else:
        L.append(f"- unavailable: {p.get('error', 'no data')} "
                 "(observer retention is 90 days; live runs only).")
    L += ["",
          "## Verdict",
          "",
          ("PASS" if (q["latex_leaks"] == 0 and q["unpaired_math"] == 0
                      and q["mermaid_delta"] == 0) else "NEEDS REVIEW")
          + ": " + ("no leaks, math balanced, diagrams preserved."
                    if (q["latex_leaks"] == 0 and q["unpaired_math"] == 0
                        and q["mermaid_delta"] == 0)
                    else "see Quality section. Do not ship as-is; "
                         "run tools/clean_math.py and check fixtures."),
          ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", required=True)
    ap.add_argument("--ckpt", default="")
    ap.add_argument("--metrics", default="")
    ap.add_argument("--model", default="")
    ap.add_argument("--backend", default="")
    ap.add_argument("--t-start", type=float, required=True)
    ap.add_argument("--t-end", type=float, required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--power-base", default="")
    ap.add_argument("--tag", default="",
                    help="explicit report basename (no ext); defaults to EXPAND-<dst-stem>-<ts>")
    build_report(ap.parse_args())


if __name__ == "__main__":
    main()
