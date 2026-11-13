#!/usr/bin/env python3
"""Import Inspect AI eval logs into the dashboard's run dataset.

Reads one or more Inspect `.eval` logs (the detailed logging produced by
running the playbooks in inspect_harness/playbooks/) and normalizes them
into data/inspect_runs.json, which the Inspect Runs dashboard tab renders:
run summaries, per-scorer metrics, per-sample verdicts, full message
transcripts, condensed tool/model event timelines and token usage.

Usage:
  # run a playbook, then import its log(s)
  inspect eval inspect_harness/playbooks/scenarios.py --model openai/gpt-5
  python3 tools/inspect_log_import.py logs/*.eval

  python3 tools/inspect_log_import.py logs/a.eval logs/b.eval --rebuild
  python3 tools/inspect_log_import.py --help

Notes:
  - `.eval` files are zip archives; they are read with inspect_ai's own
    reader (pip install -r inspect_harness/requirements.txt), never unzipped
    by hand, so the importer tracks the log schema instead of freezing it.
  - Runs merge by log-file stem: re-importing a log replaces its run.
  - Text fields are capped (--max-text, --max-messages) so one giant trace
    cannot bloat the shipped JSON; truncation is flagged per field.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import glob
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "inspect_runs.json"
SCHEMA_VERSION = 1

MAX_TEXT = 6000
MAX_MESSAGES = 200


# ---------------------------------------------------------------- shaping

def _cap(text, limit=MAX_TEXT):
    if text is None:
        return None, False
    s = text if isinstance(text, str) else str(text)
    if len(s) > limit:
        return s[:limit] + "\n…[truncated]", True
    return s, False


def _content_text(content):
    """Flatten Inspect message content (str | list[Content]) to plain text."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    parts = []
    for c in content:
        if isinstance(c, str):
            parts.append(c)
            continue
        ctype = getattr(c, "type", None) or c.__class__.__name__
        if ctype in ("text", "ContentText"):
            parts.append(getattr(c, "text", str(c)))
        elif ctype in ("image", "ContentImage"):
            parts.append("[image]")
        elif ctype in ("audio", "video", "document", "ContentAudio",
                       "ContentVideo", "ContentDocument"):
            parts.append(f"[{ctype}]")
        else:
            parts.append(str(getattr(c, "text", c)))
    return "\n".join(parts)


def _event_summary(ev, seq):
    """Condense one transcript event to a dashboard row; None skips it."""
    kind = getattr(ev, "event", None) or ev.__class__.__name__
    if kind == "model":
        out = getattr(getattr(ev, "output", None), "completion", "") or ""
        usage = getattr(ev, "usage", None)
        row = {"seq": seq, "type": "model",
               "summary": f"model {getattr(ev, 'model', '?')}: " + (str(out)[:160] or "(no text output)")}
        if usage:
            try:
                row["usage"] = json.loads(json.dumps(usage, default=str))
            except Exception:
                row["usage"] = {"raw": str(usage)}
        return row
    if kind == "tool":
        fn = getattr(ev, "function", None) or getattr(ev, "name", "?")
        res = getattr(ev, "result", None)
        return {"seq": seq, "type": "tool",
                "summary": f"tool {fn}: " + (str(res)[:160] if res is not None else "(no result)")}
    if kind == "error":
        err = getattr(ev, "message", None) or getattr(ev, "error", None) or ev
        return {"seq": seq, "type": "error", "summary": str(err)[:400]}
    if kind == "score":
        return {"seq": seq, "type": "score",
                "summary": f"score {getattr(ev, 'score', '')} {getattr(ev, 'value', '')}"[:200]}
    if kind in ("sample_init", "sample_limit", "sandbox", "approval"):
        detail = getattr(ev, "message", None) or getattr(ev, "operation", None) or ""
        return {"seq": seq, "type": kind, "summary": str(detail)[:200]}
    return None


def _model_usage(sample):
    """Aggregate per-model token usage into a plain totals dict."""
    raw = getattr(sample, "model_usage", None)
    totals = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
    if not raw:
        return totals
    try:
        items = raw.values() if hasattr(raw, "values") else raw
        for u in items:
            for key in ("input_tokens", "output_tokens", "total_tokens"):
                v = u.get(key) if isinstance(u, dict) else getattr(u, key, 0)
                if isinstance(v, (int, float)):
                    totals[key] += v
    except Exception:
        pass
    return totals


def _sample_record(sample):
    scores = {}
    try:
        items = sample.scores.items() if hasattr(sample.scores, "items") else []
        for name, sc in items:
            scores[str(name)] = {
                "value": str(getattr(sc, "value", "")),
                "answer": (lambda v: v if isinstance(v, str) else str(v))(getattr(sc, "answer", ""))[:2000],
                "explanation": str(getattr(sc, "explanation", "") or "")[:2000],
            }
    except Exception:
        pass
    primary = next(iter(scores.values()), {"value": "?", "answer": "", "explanation": ""})

    messages, truncated_msgs = [], False
    for m in (sample.messages or [])[:MAX_MESSAGES]:
        text, trunc = _cap(_content_text(getattr(m, "content", "")), MAX_TEXT)
        messages.append({"role": str(getattr(m, "role", "?")), "text": text, "truncated": trunc})
    if len(sample.messages or []) > MAX_MESSAGES:
        truncated_msgs = True

    events = []
    for i, ev in enumerate(sample.events or []):
        try:
            row = _event_summary(ev, i)
        except Exception:
            row = None
        if row is not None:
            events.append(row)

    err = getattr(sample, "error", None)
    input_text, in_trunc = _cap(_content_text(sample.input), MAX_TEXT)
    output_text, out_trunc = _cap(str(getattr(getattr(sample, "output", None), "completion", "") or ""), MAX_TEXT)
    target = sample.target
    target_text, tgt_trunc = _cap("\n".join(target) if isinstance(target, list) else (target or ""), MAX_TEXT)
    return {
        "id": str(sample.id),
        "epoch": getattr(sample, "epoch", 1),
        "verdict": primary["value"],
        "scores": scores,
        "explanation": primary["explanation"],
        "answer": primary["answer"],
        "error": str(err)[:1000] if err else None,
        "input": input_text,
        "input_truncated": in_trunc,
        "target": target_text,
        "target_truncated": tgt_trunc,
        "output": output_text,
        "output_truncated": out_trunc,
        "messages": messages,
        "messages_truncated": truncated_msgs,
        "events": events,
        "usage": _model_usage(sample),
        "total_time": getattr(sample, "total_time", None),
        "working_time": getattr(sample, "working_time", None),
        "metadata": json.loads(json.dumps(getattr(sample, "metadata", None) or {}, default=str)),
    }


def _run_record(path, log):
    ev = log.eval
    results = getattr(log, "results", None)
    metric_map, scorers = {}, []
    for sc in (getattr(results, "scores", None) or []):
        key = getattr(sc, "scorer", getattr(sc, "name", "?"))
        scorers.append(key)
        raw_metrics = getattr(sc, "metrics", None) or {}
        items = raw_metrics.values() if hasattr(raw_metrics, "values") else raw_metrics
        metric_map[key] = {m.name: m.value for m in items}
    samples = [_sample_record(s) for s in (log.samples or [])]
    errors = sum(1 for s in samples if s["error"])
    return {
        "id": path.stem,
        "source_file": path.name,
        "task": getattr(ev, "task", "?"),
        "task_display_name": getattr(ev, "task_display_name", None),
        "task_version": getattr(ev, "task_version", None),
        "task_description": getattr(ev, "task_description", None),
        "task_args": json.loads(json.dumps(getattr(ev, "task_args", None) or {}, default=str)),
        "model": getattr(ev, "model", "?"),
        "model_roles": json.loads(json.dumps(getattr(ev, "model_roles", None) or {}, default=str)),
        "solver": str(getattr(ev, "solver", "") or ""),
        "scorers": scorers,
        "metrics": metric_map,
        "tags": list(getattr(ev, "tags", None) or []),
        "created": str(getattr(ev, "created", "")),
        "status": str(getattr(log, "status", "?")),
        "log_error": str(getattr(log, "error", "") or "")[:1000] or None,
        "total_samples": len(samples),
        "error_samples": errors,
        "duration_s": round(sum(s for s in [(x.get("total_time") or 0) for x in samples]
                                         if isinstance(s, (int, float))), 2) or None,
        "samples": samples,
    }


# ---------------------------------------------------------------- cli

def import_logs(paths, out=DATA_FILE, merge=True):
    from inspect_ai.log import read_eval_log  # lazy: --help works without the dep

    runs = []
    if merge and out.exists():
        with open(out, encoding="utf-8") as f:
            runs = json.load(f).get("runs", [])
    by_id = {r["id"]: r for r in runs}
    imported = []
    for p in paths:
        path = Path(p)
        log = read_eval_log(str(path))
        rec = _run_record(path, log)
        by_id[rec["id"]] = rec
        imported.append(rec["id"])
    ordered = sorted(by_id.values(), key=lambda r: (r.get("created", ""), r["id"]))
    payload = {
        "version": SCHEMA_VERSION,
        "generated_at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "generator": "tools/inspect_log_import.py",
        "runs": ordered,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return imported, out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("logs", nargs="*", help=".eval log files (default: logs/*.eval)")
    ap.add_argument("--out", default=str(DATA_FILE), help="dashboard dataset to write")
    ap.add_argument("--rebuild", action="store_true",
                    help="drop runs already in the output instead of merging")
    ap.add_argument("--max-text", type=int, default=MAX_TEXT, help="per-field text cap")
    ap.add_argument("--max-messages", type=int, default=MAX_MESSAGES, help="messages kept per sample")
    args = ap.parse_args(argv)

    mod = sys.modules[__name__]
    mod.MAX_TEXT, mod.MAX_MESSAGES = args.max_text, args.max_messages

    patterns = args.logs or ["logs/*.eval"]
    paths = [p for pat in patterns for p in sorted(glob.glob(pat))]
    if not paths:
        print(f"no logs matched: {patterns}", file=sys.stderr)
        return 1
    imported, out = import_logs(paths, out=Path(args.out), merge=not args.rebuild)
    print(f"imported {len(imported)} run(s) -> {out}")
    for rid in imported:
        print(f"  {rid}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
