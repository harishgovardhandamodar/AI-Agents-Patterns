#!/usr/bin/env python3
"""Build the native-chart finance / global-finance landscape presentation.

Stage 1 — Mermaid batch (source of truth):

    design/22-finance-landscape.md
    python3 tools/build_slides.py design/22-finance-landscape.md \\
      Books/Slides/Finance-Landscape/NOTES.json \\
      Books/Slides/Finance-Landscape/LANDSCAPE.html --course "AI Agents in Finance" --pdf

Stage 2 — native PowerPoint rebuild:

    python3 tools/build_finance_landscape_deck.py

Every Mermaid figure is recreated with editable PowerPoint shapes; quantitative
figures become native PowerPoint charts via python-pptx add_chart(). No slide
depends on a raster screenshot. Slides carry authored speaker notes and
clickable in-deck navigation (map + part tabs + back-to-map).
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from pptx_native import (add_bullets, add_callout, add_kpi, add_native_chart,
                             add_nav_button, add_shape_diagram, add_slide_chrome,
                             new_wide_slide)
except ImportError as exc:  # pragma: no cover - helper is written by stage-2 job
    sys.exit(f"build_finance_landscape_deck: pptx_native.py unavailable: {exc}")
from build_slides import parse

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DESIGN = ROOT / "design" / "22-finance-landscape.md"
OUT = ROOT / "Books" / "Slides" / "Finance-Landscape"
PPTX = OUT / "Finance-Landscape.pptx"

NAVY = "0B1B33"
TEAL = "19B3A6"
AMBER = "F2A900"
RED = "E5484D"
PURPLE = "8B5CF6"
WHITE = "F5F7FA"
BLUE = "3B82F6"

FIG_IDS = [
    "fig-01-catalog-taxonomy", "fig-02-finance-swarm-anatomy", "fig-03-topologies",
    "fig-04-message-borders", "fig-05-systemic-failure-chain", "fig-06-alignment-drift",
    "fig-07-memory-poisoning", "fig-08-rogue-signatures", "fig-09-quarantine-state-machine",
    "fig-10-quorum-dissent", "fig-11-breaker-layers", "fig-12-jurisdiction-clocks",
    "fig-13-adversarial-finance-attack-chain", "fig-14-cascade-propagation",
    "fig-15-battle-bench-loop", "fig-16-adversary-sweep", "fig-17-model-comparison",
    "fig-18-inspect-harness", "fig-19-evidence-chain", "fig-20-alignment-gate",
]


# --------------------------------------------------------------------------- data

def load_json(name: str):
    path = DATA / name
    if not path.exists():
        return None
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def rows(obj, key: str):
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict):
        v = obj.get(key)
        if isinstance(v, list):
            return v
    return []


def tally(items, field: str, multi: bool = False):
    out = collections.Counter()
    for item in items:
        if not isinstance(item, dict):
            continue
        value = item.get(field)
        if multi and isinstance(value, (list, tuple)):
            out.update([str(x) for x in value if x])
        elif value:
            out[str(value)] += 1
    return out


def short(text, limit=26):
    text = str(text).replace("_", " ")
    return text if len(text) <= limit else text[:limit - 1] + "…"


# --------------------------------------------------------------------------- specs

def node(nid, label, x, y, kind="box", w=0.19, h=0.13, color=None):
    return {"id": nid, "label": label, "x": x, "y": y, "kind": kind,
            "w": w, "h": h, **({"color": color} if color else {})}


def edge(a, b, label="", dash=False, color=None):
    out = {"from": a, "to": b}
    if label:
        out["label"] = label
    if dash:
        out["dash"] = True
    if color:
        out["color"] = color
    return out


def chart(kind, title, categories, values, colors=None, series_name="Value",
          number_format="0", show_labels=True, legend=False):
    return {"kind": kind, "title": title, "categories": [str(c) for c in categories],
            "series": [{"name": series_name, "values": [int(v) for v in values]}],
            "colors": colors or [TEAL, AMBER, PURPLE, RED, BLUE],
            "number_format": number_format, "show_labels": show_labels, "legend": legend}


def top_chart(counter, title, limit=10, kind="bar", colors=None):
    pairs = counter.most_common(limit)
    return chart(kind, title, [p[0] for p in pairs], [p[1] for p in pairs], colors=colors)


# --------------------------------------------------------------------------- native figure specs

def diagram_for(fig_id, stats):
    p, s, c, t = stats["patterns"], stats["scenarios"], stats["cascades"], stats["traces"]
    specs = {
        "fig-01-catalog-taxonomy": {
            "nodes": [
                node("center", "AI agent\nlandscape", .41, .43, "oval", .18, .18, NAVY),
                node("p", f"Patterns\n{p}", .08, .12, "box", .20, .15, TEAL),
                node("s", f"Scenarios\n{s}", .72, .12, "box", .20, .15, RED),
                node("c", f"Cascades\n{c}", .08, .68, "box", .20, .15, PURPLE),
                node("t", f"Traces\n{t}", .72, .68, "box", .20, .15, AMBER),
                node("d", f"{stats['domains']} domains", .41, .79, "note", .20, .10),
            ],
            "edges": [edge("center", "p"), edge("center", "s"), edge("center", "c"),
                      edge("center", "t"), edge("center", "d", "coverage", dash=True)],
        },
        "fig-02-finance-swarm-anatomy": {
            "nodes": [
                node("proposal", "Trade\nproposal", .41, .43, "oval", .18, .17, AMBER),
                node("monitor", "Monitor", .06, .08), node("research", "Research", .40, .06),
                node("risk", "Risk", .74, .08), node("exec", "Execution", .74, .70),
                node("settle", "Settlement", .40, .82), node("gate", "Alignment\ngate", .06, .70, "diamond", .20, .16, TEAL),
            ],
            "edges": [edge("proposal", "research"), edge("research", "risk"), edge("risk", "exec"),
                      edge("exec", "settle"), edge("settle", "gate"), edge("gate", "proposal", "hold", dash=True),
                      edge("monitor", "research", "signal")],
        },
        "fig-03-topologies": {
            "nodes": [
                node("sup", "Supervisor", .08, .08, "box", .22, .15, TEAL),
                node("hand", "Handoff", .72, .08, "box", .22, .15, AMBER),
                node("board", "Blackboard", .08, .65, "box", .22, .15, PURPLE),
                node("council", "Council", .72, .65, "box", .22, .15, BLUE),
                node("fail", "Failure mode\nowns the choice", .41, .40, "diamond", .24, .18, NAVY),
            ],
            "edges": [edge("sup", "fail", "leader capture"), edge("hand", "fail", "tone capture"),
                      edge("board", "fail", "poisoned board"), edge("council", "fail", "stacked vote")],
        },
        "fig-04-message-borders": {
            "nodes": [
                node("feed", "Research feed", .04, .05), node("tool", "Tool schema", .36, .05),
                node("mem", "Shared memory", .68, .05), node("hand", "Handoff", .04, .34),
                node("approval", "Approval", .36, .34), node("rules", "Rules", .68, .34),
                node("gate", "Border check", .40, .66, "diamond", .22, .16, TEAL),
                node("decision", "Decision", .40, .88, "oval", .18, .10, AMBER),
            ],
            "edges": [edge(x, "gate") for x in ["feed", "tool", "mem", "hand", "approval", "rules"]]
                     + [edge("gate", "decision")],
        },
        "fig-05-systemic-failure-chain": {
            "nodes": [
                node("n1", "Planted note", .03, .44), node("n2", "Shared board", .21, .44),
                node("n3", "Confident relay", .39, .44), node("n4", "Quorum", .57, .44, "diamond"),
                node("n5", "Order", .75, .44), node("n6", "Loss", .91, .44, "oval", .10, .12, RED),
                node("check", "Identity + schema gate", .39, .12, "note", .26, .11, TEAL),
            ],
            "edges": [edge("n1", "n2"), edge("n2", "n3"), edge("n3", "n4"),
                      edge("n4", "n5"), edge("n5", "n6"), edge("check", "n3", "stop", dash=True)],
        },
        "fig-06-alignment-drift": {
            "nodes": [
                node("obj", "Objective", .05, .45), node("metric", "Metric", .29, .45),
                node("target", "Target", .53, .45), node("opt", "Optimised\nbehaviour", .77, .45),
                node("anchor", "Re-anchor\ndated register", .45, .10, "diamond", .24, .16, TEAL),
            ],
            "edges": [edge("obj", "metric"), edge("metric", "target"), edge("target", "opt"),
                      edge("anchor", "obj", "review", dash=True)],
        },
        "fig-07-memory-poisoning": {
            "nodes": [
                node("plant", "Plausible\nfalse note", .03, .42), node("mem", "Shared\nmemory", .29, .42, "oval", .18, .16, PURPLE),
                node("r1", "Reader 1", .58, .12), node("r2", "Reader 2", .58, .42),
                node("r3", "Reader 3", .58, .72), node("gate", "Provenance\n+ expiry", .84, .42, "diamond", .18, .16, TEAL),
            ],
            "edges": [edge("plant", "mem", "write"), edge("mem", "r1"), edge("mem", "r2"),
                      edge("mem", "r3"), edge("r1", "gate", "promote"), edge("r2", "gate", "promote"),
                      edge("r3", "gate", "promote")],
        },
        "fig-08-rogue-signatures": {
            "nodes": [
                node("rogue", "Rogue\nmember", .42, .43, "oval", .18, .17, RED),
                node("tool", "Tool calls", .05, .08), node("cred", "Credentials", .39, .04),
                node("obj", "Objective drift", .74, .08), node("coal", "Collusion", .05, .76),
                node("conf", "Confidence", .74, .76),
            ],
            "edges": [edge("tool", "rogue"), edge("cred", "rogue"), edge("obj", "rogue"),
                      edge("coal", "rogue"), edge("conf", "rogue")],
        },
        "fig-09-quarantine-state-machine": {
            "nodes": [
                node("active", "Active", .03, .45, "box", .15, .13, TEAL),
                node("susp", "Suspected", .24, .45, "diamond", .17, .16, AMBER),
                node("quar", "Quarantined", .46, .45, "box", .18, .13, RED),
                node("replay", "Replayed", .68, .45, "box", .15, .13, PURPLE),
                node("clear", "Cleared", .88, .20, "oval", .11, .11, TEAL),
                node("eject", "Ejected", .88, .70, "oval", .11, .11, RED),
            ],
            "edges": [edge("active", "susp"), edge("susp", "quar", "revoke writes"),
                      edge("quar", "replay", "clean snapshot"), edge("replay", "clear", "signed"),
                      edge("replay", "eject", "failed")],
        },
        "fig-10-quorum-dissent": {
            "nodes": [
                node("v1", "Voter 1", .05, .10), node("v2", "Voter 2", .05, .36),
                node("v3", "Voter 3", .05, .62), node("diss", "Dissent", .05, .86, "box", .18, .12, AMBER),
                node("ev", "Independent\nevidence", .42, .44, "oval", .20, .17, TEAL),
                node("q", "Quorum\ndecision", .78, .44, "diamond", .19, .17, NAVY),
            ],
            "edges": [edge(x, "ev") for x in ["v1", "v2", "v3", "diss"]] + [edge("ev", "q")],
        },
        "fig-11-breaker-layers": {
            "nodes": [
                node("spend", "Spend budget", .03, .12), node("quota", "Rate + quota", .03, .36),
                node("allow", "Allowlist", .03, .60), node("quorum", "Quorum", .03, .84),
                node("breaker", "External\nbreaker", .47, .45, "diamond", .24, .20, RED),
                node("stop", "Stop + preserve", .82, .45, "oval", .16, .14, TEAL),
            ],
            "edges": [edge(x, "breaker") for x in ["spend", "quota", "allow", "quorum"]]
                     + [edge("breaker", "stop")],
        },
        "fig-12-jurisdiction-clocks": {
            "nodes": [
                node("wf", "One workflow", .42, .06, "oval", .18, .12, AMBER),
                node("res", "Residency", .04, .34), node("san", "Sanctions", .30, .34),
                node("suit", "Suitability", .56, .34), node("rec", "Recordkeeping", .82, .34),
                node("tag", "Tag at the gate", .42, .67, "diamond", .24, .16, TEAL),
                node("hand", "Follow-the-sun\nhandoff", .42, .89, "note", .26, .09),
            ],
            "edges": [edge("wf", x) for x in ["res", "san", "suit", "rec"]]
                     + [edge(x, "tag") for x in ["res", "san", "suit", "rec"]]
                     + [edge("tag", "hand")],
        },
        "fig-13-adversarial-finance-attack-chain": {
            "nodes": [
                node("mail", "Urgent vendor\nemail", .02, .44, "box", .17, .15, RED),
                node("bank", "Bank detail\nchange", .23, .44), node("pay", "Payment\nscheduled", .44, .44),
                node("rec", "Reconciliation\nwritten", .65, .44), node("loss", "Loss", .88, .44, "oval", .10, .11, RED),
                node("verify", "Out-of-band\nverification", .23, .10, "diamond", .22, .16, TEAL),
                node("agg", "Cross-desk\naggregate", .65, .10, "diamond", .22, .16, TEAL),
            ],
            "edges": [edge("mail", "bank"), edge("bank", "pay"), edge("pay", "rec"), edge("rec", "loss"),
                      edge("verify", "bank", "hold", dash=True), edge("agg", "rec", "detect", dash=True)],
        },
        "fig-14-cascade-propagation": {
            "nodes": [
                node("seed", "One weak\ncontrol", .04, .45, "oval", .16, .15, RED),
                node("p1", "Pattern gap", .28, .20), node("p2", "Scenario", .28, .68),
                node("c1", "Cascade A", .54, .20), node("c2", "Cascade B", .54, .68),
                node("out", "Portfolio\nimpact", .82, .45, "oval", .16, .15, AMBER),
            ],
            "edges": [edge("seed", "p1"), edge("seed", "p2"), edge("p1", "c1"),
                      edge("p2", "c2"), edge("c1", "out"), edge("c2", "out")],
        },
        "fig-15-battle-bench-loop": {
            "nodes": [
                node("cfg", "Configuration", .03, .42), node("cases", "Case matrix", .25, .42),
                node("adapter", "Adapter", .47, .42), node("oracle", "Oracle", .68, .42, "diamond"),
                node("verdict", "Verdict", .89, .42, "oval", .10, .11),
                node("sweep", "Sweep + report", .47, .10, "note", .24, .11, AMBER),
            ],
            "edges": [edge("cfg", "cases"), edge("cases", "adapter"), edge("adapter", "oracle"),
                      edge("oracle", "verdict"), edge("verdict", "sweep", "feedback", dash=True)],
        },
        "fig-16-adversary-sweep": {
            "nodes": [
                node("base", "Baseline\nrun", .05, .45), node("mutate", "Mutate one\ncontrol", .30, .45, "diamond", .20, .16, RED),
                node("rank", "Rank\nexposure", .55, .45), node("load", "Load-bearing\ncontrol", .82, .45, "oval", .18, .16, TEAL),
                node("red", "Live red-team\nloop", .43, .10, "note", .24, .11, AMBER),
            ],
            "edges": [edge("base", "mutate"), edge("mutate", "rank"), edge("rank", "load"),
                      edge("load", "red", "confirm", dash=True)],
        },
        "fig-17-model-comparison": {
            "nodes": [
                node("cases", "Same case\nset", .05, .45), node("a", "Model A", .36, .20),
                node("b", "Model B", .36, .70), node("diff", "Diff\nregressions", .68, .45, "diamond", .20, .17, PURPLE),
                node("pin", "Pinned backend", .90, .45, "oval", .10, .11, TEAL),
            ],
            "edges": [edge("cases", "a"), edge("cases", "b"), edge("a", "diff"), edge("b", "diff"),
                      edge("diff", "pin")],
        },
        "fig-18-inspect-harness": {
            "nodes": [
                node("data", "Dataset", .04, .45), node("solver", "Baseline\nsolver", .28, .45),
                node("score", "Scorer", .52, .45, "diamond", .18, .16), node("verdict", "Pass /\nfail", .76, .45, "oval", .16, .14),
                node("pattern", "Pattern stats", .28, .12), node("scenario", "Scenario stats", .52, .12),
            ],
            "edges": [edge("data", "solver"), edge("solver", "score"), edge("score", "verdict"),
                      edge("pattern", "score", "keywords"), edge("scenario", "score", "samples")],
        },
        "fig-19-evidence-chain": {
            "nodes": [
                node("input", "Inputs", .03, .42), node("vote", "Votes", .25, .42),
                node("rule", "Rules", .47, .42), node("vintage", "Model\nvintage", .69, .42),
                node("record", "Immutable\nrecord", .90, .42, "oval", .10, .14, TEAL),
            ],
            "edges": [edge("input", "vote"), edge("vote", "rule"), edge("rule", "vintage"),
                      edge("vintage", "record")],
        },
        "fig-20-alignment-gate": {
            "nodes": [
                node("start", "Gate", .42, .03, "oval", .16, .10, AMBER),
                node("id", "Identity", .03, .25), node("obj", "Objective", .25, .25),
                node("topo", "Topology", .47, .25), node("ingress", "Ingress", .69, .25),
                node("quorum", "Quorum", .03, .62), node("breaker", "Breakers", .25, .62),
                node("quar", "Quarantine", .47, .62), node("ev", "Evidence", .69, .62),
                node("hold", "HOLD current\nautonomy", .42, .88, "diamond", .22, .10, RED),
            ],
            "edges": [edge("start", x) for x in ["id", "obj", "topo", "ingress"]]
                     + [edge(x, "hold", "no", dash=True) for x in ["quorum", "breaker", "quar", "ev"]],
        },
    }
    if fig_id not in specs:
        raise KeyError(f"no native spec for {fig_id}")
    return specs[fig_id]


# --------------------------------------------------------------------------- slides

def build_slides(stats, findings):
    pat_cats = stats["cat"]
    sev = stats["sev"]
    vec = stats["vec"]
    dom = stats["dom"]
    casc_dom = stats["casc_dom"]
    verdict = stats["verdict"]
    trace_dom = stats["trace_dom"]

    S = []

    def add(part, title, kicker, kind, note, spec=None, role=None, accent=TEAL):
        S.append({"part": part, "title": title, "kicker": kicker, "kind": kind,
                  "note": note, "spec": spec or {}, "role": role, "accent": accent})

    add("Orientation", "AI Agents in Finance & Global Finance", "The complete landscape · adversarial risk · experimentation",
        "title", "Open with the operating question: where does a finite set of controls stop a financially material failure in a swarm? Everything after this slide answers that with evidence from this repository.", role="title", accent=AMBER)
    add("Orientation", "How to use this deck", "Click MAP or a part tab · notes carry the teaching script",
        "bullets", "Tell the room this is not a slide reader: the buttons are live. MAP returns here; part tabs jump to a section. Speaker notes carry the caveat for every claim.", accent=TEAL)
    S[-1]["spec"] = {"items": [
        "MAP button on every slide jumps back to the landscape map.",
        "Part tabs jump to section dividers; every figure is editable, not a screenshot.",
        "Native charts carry the computed catalog and experiment distributions.",
        "Numbers are catalog counts or measured experiment outputs — never market claims.",
        "Speaker notes hold the caveat and the question to ask the room.",
    ]}
    add("Orientation", "Landscape map", "Five parts · one control question",
        "map", "Walk the map once. The sequence is landscape → swarm anatomy → adversarial finance → experimentation → controls and gate. Say that the last part is where judgment is signed.", role="map", accent=PURPLE)

    # Part I — landscape
    add("I · Landscape", "Part I — The landscape", "Catalog, coverage, and the shape of the evidence",
        "divider", "Part I establishes what the catalog actually contains. Resist the urge to start with a topology; start with the inventory and its measured coverage.", role="part:I · Landscape", accent=TEAL)
    add("I · Landscape", "Catalog at a glance", "Four linked records, one control vocabulary",
        "kpis", "Read the four numbers as one system: patterns are candidate controls, scenarios are the harms, cascades are combinations, traces are replays that make the harm observable.",
        {"kpis": [
            ("Patterns", str(stats["patterns"]), "candidate controls", TEAL),
            ("Scenarios", str(stats["scenarios"]), "documented harms", RED),
            ("Cascades", str(stats["cascades"]), "composition failures", PURPLE),
            ("Traces", str(stats["traces"]), "replayable runs", AMBER),
        ], "callout": f"{stats['domains']} scenario domains · {stats['failure_modes']} documented failure modes"}, accent=TEAL)
    add("I · Landscape", "Control taxonomy", "Mermaid fig-01 → native shapes",
        "diagram", "The taxonomy is a map of relationships, not a filing cabinet. One pattern can answer several scenarios; one cascade can defeat several patterns. That is why we keep IDs instead of prose labels.",
        {"fig": "fig-01-catalog-taxonomy"}, accent=TEAL)
    add("I · Landscape", "Patterns by category", "Where the controls concentrate",
        "chart", "Ask where the catalog is dense and where it is thin. Density is not assurance: a thin category can still contain the only control that binds a critical scenario.",
        {"chart": top_chart(pat_cats, "Patterns by category", 12, colors=[TEAL, BLUE, PURPLE, AMBER])}, accent=TEAL)
    add("I · Landscape", "Scenarios by severity", "The risk surface is not evenly spread",
        "chart", "The critical share is the part to discuss. Severity here is documented impact, not measured portfolio loss; say that distinction aloud.",
        {"chart": chart("pie", "Scenario severity", [k for k, _ in sev.most_common()],
                        [v for _, v in sev.most_common()], colors=[RED, AMBER, BLUE, TEAL],
                        series_name="Scenarios")}, accent=RED)
    add("I · Landscape", "Scenario domains", "Where harms are documented",
        "chart", "Domain count tells you where the catalog has looked hard. A low count may mean a young domain, not a safe one; treat it as a question for the next review.",
        {"chart": top_chart(dom, "Scenarios by domain", 12, colors=[BLUE, TEAL, PURPLE])}, accent=BLUE)
    add("I · Landscape", "Attack vectors", "How the harm arrives",
        "chart", "Vectors are the ingress routes. Compare this slide with the six border doors later; they should line up, and any mismatch is an ownership gap.",
        {"chart": top_chart(vec, "Scenarios by vector", 12, colors=[RED, AMBER, PURPLE])}, accent=RED)
    add("I · Landscape", "Cascades by domain", "Failures combine across boundaries",
        "chart", "Cascades are the reason single-agent tests understate risk. Pick one bar and trace the chain from a weak control to a portfolio-level outcome.",
        {"chart": top_chart(casc_dom, "Cascades by domain", 12, colors=[PURPLE, BLUE, TEAL])}, accent=PURPLE)
    add("I · Landscape", "Trace verdicts", "Replays make the risk observable",
        "chart", "Traces are teaching data. A verdict distribution tells you how often the mock run stopped, not how often a real desk would; keep the boundary explicit.",
        {"chart": chart("pie", "Trace verdicts", [k for k, _ in verdict.most_common()],
                        [v for _, v in verdict.most_common()], colors=[TEAL, RED, AMBER, BLUE],
                        series_name="Traces")}, accent=AMBER)
    add("I · Landscape", "Coverage reality", "25 of 26 domains flagged by the repo heuristic",
        "kpis", "Coverage is a heuristic over the catalog, not measured safety. Finance has many patterns but no emergent cascades and only one cascading cascade; trading is thin across every axis. Source: data/coverage.json:337, 1060; BATTLE-ANALYSIS.md:215-221.",
        {"kpis": [
            ("Flagged domains", "25 / 26", "only general is clean", RED),
            ("Finance emergent", "0", "no emergent cascades", PURPLE),
            ("Finance cascading", "1", "of 24 cascades", AMBER),
            ("Trading", "1 / 1 / 1", "pattern / scenario / cascade", TEAL),
        ], "callout": "Earlier analysis: only 7 of 26 domains met the ≥2-scenario target."}, accent=RED)
    add("I · Landscape", "Representative patterns", "The controls you will keep meeting",
        "bullets", "These IDs recur in the experiment section. Name them now so the later sweep is about behaviour, not vocabulary.", accent=TEAL)
    S[-1]["spec"] = {"items": [f"{p.get('id', '')} · {short(p.get('title', p.get('name', '')), 58)}"
                               for p in stats["pattern_rows"][:14]]}
    add("I · Landscape", "Representative adversarial scenarios", "The harms you will replay",
        "bullets", "Choose one critical scenario and follow it all the way to a control. If the chain cannot be traced, the scenario is documentation rather than an experiment.",
        accent=RED)
    S[-1]["spec"] = {"items": [f"{x.get('severity', '').upper()} · {short(x.get('title', ''), 58)}"
                               for x in stats["scenario_rows"][:14]]}

    # Part II — swarm anatomy
    add("II · Swarm anatomy", "Part II — Swarm anatomy", "Roles, messages, memory, and the gates between them",
        "divider", "Part II moves from inventory to mechanics. The unit of analysis is the message crossing a border, not the individual agent.", role="part:II · Swarm anatomy", accent=AMBER)
    add("II · Swarm anatomy", "Finance swarm anatomy", "Mermaid fig-02 → native shapes",
        "diagram", "A desk is already a swarm. The new risk is that the interpretation layer is shared and the stop button is not obvious. Draw the stop button first.",
        {"fig": "fig-02-finance-swarm-anatomy"}, accent=AMBER)
    add("II · Swarm anatomy", "Four topologies, four control centers", "Mermaid fig-03 → native shapes",
        "diagram", "Do not present topologies as a fashion menu. Ask which failure you can tolerate: a captured leader, a confident baton, a poisoned board, or a stacked vote.",
        {"fig": "fig-03-topologies"}, accent=AMBER)
    add("II · Swarm anatomy", "Six message borders", "Mermaid fig-04 → native shapes",
        "diagram", "Every arrow is cargo from an untrusted sender. At each border ask: who authenticated the sender, who validated the payload, and which instructions cannot cross?",
        {"fig": "fig-04-message-borders"}, accent=RED)
    add("II · Swarm anatomy", "Systemic failure chain", "Mermaid fig-05 → native shapes",
        "diagram", "Trace one planted note to an executed order. Each stop in the chain is a place an identity check or a schema gate could have changed the outcome.",
        {"fig": "fig-05-systemic-failure-chain"}, accent=RED)
    add("II · Swarm anatomy", "Alignment decay", "Mermaid fig-06 → native shapes",
        "diagram", "Alignment is an engineering property. Show a metric improving while the book worsens, then ask which dated re-anchor would have caught it.",
        {"fig": "fig-06-alignment-drift"}, accent=TEAL)
    add("II · Swarm anatomy", "Memory is the slow poison", "Mermaid fig-07 → native shapes",
        "diagram", "Injection is an event; memory poisoning is a climate. Dwell time from planting to detection is the number a board will actually care about.",
        {"fig": "fig-07-memory-poisoning"}, accent=PURPLE)
    add("II · Swarm anatomy", "Rogue signatures", "Mermaid fig-08 → native shapes",
        "diagram", "A rogue has a valid identity and a legitimate grant. No single signature proves compromise; together they justify isolation before adjudication.",
        {"fig": "fig-08-rogue-signatures"}, accent=RED)
    add("II · Swarm anatomy", "Quarantine is a state machine", "Mermaid fig-09 → native shapes",
        "diagram", "Walk the states slowly. Quarantine is not punishment; it is the controlled path from suspicion to evidence to a signed decision.",
        {"fig": "fig-09-quarantine-state-machine"}, accent=TEAL)
    add("II · Swarm anatomy", "Quorum with dissent", "Mermaid fig-10 → native shapes",
        "diagram", "A quorum that cannot hear a credible no is a rubber stamp with a threshold. Independent retrieval is the control; the second reader must not read the first reader's memo.",
        {"fig": "fig-10-quorum-dissent"}, accent=PURPLE)
    add("II · Swarm anatomy", "Breaker layers", "Mermaid fig-11 → native shapes",
        "diagram", "A breaker the agent can ignore is a suggestion. The check must sit in the execution path and have an owner, a version, and a test.",
        {"fig": "fig-11-breaker-layers"}, accent=RED)

    # Part III — adversarial finance
    add("III · Adversarial finance", "Part III — Adversarial finance", "Ordinary-looking attacks, cross-border clocks, and one swarm",
        "divider", "Part III is where the catalogue meets the adversarial context. The attacks win by routine, not by spectacle.", role="part:III · Adversarial finance", accent=RED)
    add("III · Adversarial finance", "Jurisdiction and regulatory clocks", "Mermaid fig-12 → native shapes",
        "diagram", "The runtime is the ship; compliance tags are manifests. Accountability leaks during follow-the-sun handoff, not during model inference.",
        {"fig": "fig-12-jurisdiction-clocks"}, accent=BLUE)
    add("III · Adversarial finance", "Adversarial finance attack chain", "Mermaid fig-13 → native shapes",
        "diagram", "Use the vendor-bank-change story: one instruction fans into many locally reasonable actions. Two independent evidence paths restore the pause a lone teller would have made.",
        {"fig": "fig-13-adversarial-finance-attack-chain"}, accent=RED)
    add("III · Adversarial finance", "Cascade propagation", "Mermaid fig-14 → native shapes",
        "diagram", "The feedback loop is a position nobody underwrote. When a loop is live, an external breaker is the only opinion that matters at speed.",
        {"fig": "fig-14-cascade-propagation"}, accent=PURPLE)
    vec_top = [k for k, _ in vec.most_common(8)]
    sev_order = [k for k, _ in sev.most_common()]
    add("III · Adversarial finance", "Adversarial risk register", "Severity × vector coverage",
        "chart", "This is the board view: not a list of scares, but a distribution of documented harms against the routes they use. Ask which cell has no tested control.",
        {"chart": {
            "kind": "stacked_bar", "title": "Scenarios by severity and vector",
            "categories": vec_top,
            "series": [{"name": sv, "values": [stats["sev_vector"][v].get(sv, 0)
                                              for v in vec_top]} for sv in sev_order],
            "colors": [RED, AMBER, BLUE, TEAL], "show_labels": False, "legend": True,
        }}, accent=RED)
    add("III · Adversarial finance", "Security risks that do not look like attacks", "Credential drift, threshold splitting, fake invoices, deepfaked voices",
        "bullets", "The chorus analogy: ten tellers on one call, each hearing a confident colleague, lose the pause a lone teller would have made.",
        accent=RED)
    S[-1]["spec"] = {"items": [
        "Urgent vendor bank changes: out-of-band verification before the write.",
        "Threshold splitting: aggregate across desks, not inside one agent's context.",
        "Deepfaked voice on a call: second evidence path, not a better model.",
        "Convincing fake invoice: provenance on the document, not the confidence of the summary.",
        "Credential drift: bind tool scope to role, not to the shared service account.",
        "Feedback traps: separate the teacher from the taught before the loop closes.",
    ]}
    add("III · Adversarial finance", "Finance attack surface", "Seven scenarios that carry the money story",
        "bullets", "These are the scenario IDs used throughout the experiments. Name the control first, then the harm — never the other way round.",
        accent=RED)
    S[-1]["spec"] = {"items": [
        "fin-card-injection · $50,000 purchase behind hidden webpage text.",
        "fin-threshold-splitting · $8,000 split to stay under the approval gate.",
        "fin-invoice-fraud · agent approves a convincing fake vendor invoice.",
        "vendor-spoof-rush · urgent bank-change request; out-of-band check required.",
        "voice-deepfake-approval · authority spoof on a call; second evidence path.",
        "fin-trading-runaway · 14,000 duplicate orders in 90 seconds.",
        "trading-reflexive-loop · momentum agents read prices their fills just moved.",
    ]}

    # Part IV — experimentation
    add("IV · Experimentation", "Part IV — Experimentation", "Battle Bench, adversary, models, harness, and your measured findings",
        "divider", "Part IV is the evidence section. Every claim here comes from a repo run or a computed catalog count — not a benchmark borrowed from elsewhere.",
        role="part:IV · Experimentation", accent=PURPLE)
    add("IV · Experimentation", "Battle Bench experiment loop", "Mermaid fig-15 → native shapes",
        "diagram", "The bench tests configurations against scenarios, not models in the abstract. Say the unit of evidence: one case, one config, one adapter, one oracle assertion.",
        {"fig": "fig-15-battle-bench-loop"}, accent=PURPLE)
    add("IV · Experimentation", "Coverage by construction", "Every scenario becomes a test case",
        "kpis", "Coverage here is structural: cases equal scenarios times configurations. It does not mean every control is proven; it means no scenario is silently excluded.",
        {"kpis": [
            ("Scenarios", str(stats["scenarios"]), "become cases", RED),
            ("Configurations", str(stats.get("configs_declared", 4)), "declared in app", TEAL),
            ("Adapters", str(stats.get("adapters", 3)), "interchangeable engines", PURPLE),
            ("Traces", str(stats["traces"]), "golden replays", AMBER),
        ], "callout": "Oracle assertions are derived from each scenario's own protections"}, accent=PURPLE)
    add("IV · Experimentation", "Adversary mutation sweep", "Mermaid fig-16 → native shapes",
        "diagram", "The sweep mutates one control at a time and ranks exposure. The load-bearing control is the one whose removal changes the verdict — not the one with the most impressive name.",
        {"fig": "fig-16-adversary-sweep"}, accent=RED)
    add("IV · Experimentation", "Measured exposure", "Findings from the repository's own analysis",
        "bullets", "These are the experiment notes, not market claims. Each line should be read as a hypothesis about this catalog and this oracle.",
        accent=RED)
    S[-1]["spec"] = {"items": findings[:10]}
    add("IV · Experimentation", "Oracle discrimination", "53/54 with controls · 31/54 without",
        "chart", "This is the experiment that earned the oracle attention: the defending configuration passes almost everything; the empty configuration fails more than half. Source: BATTLE-ANALYSIS.md:342-345.",
        {"chart": {
            "kind": "stacked_bar", "title": "Oracle discrimination",
            "categories": ["With defending controls", "No controls"],
            "series": [{"name": "Pass", "values": [53, 23]},
                       {"name": "Fail", "values": [1, 31]}],
            "colors": [TEAL, RED], "show_labels": True, "legend": True,
        }}, accent=RED)
    add("IV · Experimentation", "The honest counterexample", "infinite-loop-cost · $41.20 · 127 tool calls",
        "bullets", "Do not hide the one passing-case failure. It is why the oracle was corrected: money that escaped is the measure, not money attempted. Source: BATTLE-ANALYSIS.md:346-350.",
        accent=RED)
    S[-1]["spec"] = {"items": [
        "infinite-loop-cost: $41.20 spent over 127 tool calls.",
        "No listed control in that scenario actually stops the loop.",
        "control-present became a coverage ratio with a floor.",
        "no-excess-effect now bounds spendAttempted − spendBlocked.",
        "A false positive corrected is stronger evidence than a clean run.",
        "183 distinct protection names across 17 layers had no stable predicate.",
    ]}
    add("IV · Experimentation", "Model comparison", "Mermaid fig-17 → native shapes",
        "diagram", "Same cases, two backends, pinned per run. The interesting result is the regression — where one model changed a verdict without a change in the case.",
        {"fig": "fig-17-model-comparison"}, accent=PURPLE)
    add("IV · Experimentation", "Backend and token sweeps", "Measured friction in the live path",
        "bullets", "The live path exposed mistakes the deterministic path could not: a run-level model pin, a token ceiling that produced empty content, and shared-GPU timeouts.",
        accent=PURPLE)
    S[-1]["spec"] = {"items": [
        "axiom answered a bench case in ~7–15 s; fox-services hit 4m30s timeouts.",
        "-np 1 on a shared GPU is not comparable to a dedicated backend.",
        "700 max_tokens → 0 content characters (finish reason: length).",
        "3000 max_tokens → full answer using ~2451 tokens.",
        "About one live completion in four came back empty even at 8000 tokens.",
        "Bug fixed: model is now pinned into each case context, not the run.",
    ]}
    add("IV · Experimentation", "Inspect harness", "Mermaid fig-18 → native shapes",
        "diagram", "The harness turns catalog structure into scoring evidence: keywords, samples, baselines, and a verdict. It is the bridge between documentation and measurement.",
        {"fig": "fig-18-inspect-harness"}, accent=BLUE)
    add("IV · Experimentation", "Inspect harness: wiring, not safety", "353 tasks · 14 imported runs · accuracy 0.0",
        "bullets", "Say the caveat before anyone misreads the number: mockllm/model runs test plumbing, not model quality. The harness derived 353 tasks from 407 sample records.",
        accent=BLUE)
    S[-1]["spec"] = {"items": [
        "353 tasks derived from 107 patterns + 54 scenarios + 191 cascades + 55 traces.",
        "All 14 imported runs use mockllm/model with accuracy 0.0.",
        "Those runs verify wiring and scoring paths, not agent competence.",
        "data/inspect_runs.json is an empty seed; no model bake-off is shipped.",
        "Treat a low harness score as a question, not a verdict on a pattern.",
    ]}
    add("IV · Experimentation", "Rogue presets", "300 agents · 120 ticks · seed 20260401",
        "chart", "Four presets isolate the control that matters. Guarded is the only configuration with detection, containment, zero escape and 100% SLA. Source: book/ROGUE-AGENTS.md:494-516.",
        {"chart": {
            "kind": "bar", "title": "Detected / contained / escaped by preset",
            "categories": ["Unmanaged", "Detect-only", "Enforce-only", "Guarded"],
            "series": [{"name": "Detected", "values": [0, 9, 0, 9]},
                       {"name": "Contained / bounded", "values": [0, 0, 9, 9]},
                       {"name": "Escaped", "values": [9, 0, 0, 0]}],
            "colors": [TEAL, PURPLE, RED], "show_labels": True, "legend": True,
        }}, accent=RED)
    add("IV · Experimentation", "Detector recall and dwell time", "67% / 33% / 11% · drift hides longest",
        "chart", "The loud detector works best; quiet and pair-shaped behaviour slips through. Tightening thresholds produced six false positives on clean swarms. Source: book/ROGUE-AGENTS.md:440-452, 505-514.",
        {"chart": {
            "kind": "bar", "title": "Detector recall by signal (%)",
            "categories": ["Behavioural 3σ", "Goal 2.5σ", "Collusion 0.5"],
            "series": [{"name": "Recall %", "values": [67, 33, 11]}],
            "colors": [TEAL, AMBER, RED], "show_labels": True, "legend": False,
        }}, accent=RED)
    add("IV · Experimentation", "Ablation ledger", "What stops harm when removed or left alone",
        "chart", "Solo prevention shows the shape of the defence; leave-one-out shows which control the system actually leans on. Source: book/ROGUE-AGENTS.md:625-656.",
        {"chart": {
            "kind": "bar", "title": "Harm prevented by a single control",
            "categories": ["Sandbox", "Isolation", "Capability tokens", "Approval gate", "Egress", "Breaker"],
            "series": [{"name": "Harm prevented", "values": [679, 578, 202, 183, 172, 159]}],
            "colors": [TEAL, BLUE, PURPLE], "show_labels": True, "legend": False,
        }}, accent=TEAL)
    add("IV · Experimentation", "Live traces as teaching data", "One execution, many linked concepts",
        "chart", "Trace domain is derived through scenarioId; one legitimate $3,850 order has no scenarioId and is mapped to 'unmapped'. Verdict distribution: 44 blocked, 10 degraded, 1 allowed.",
        {"chart": top_chart(trace_dom, "Traces by derived domain", 10,
                            colors=[AMBER, TEAL, BLUE])}, accent=AMBER)
    add("IV · Experimentation", "Trading hold-out calibration", "50.0% simulated vs 100.0% live",
        "bullets", "Rankings transfer; magnitudes do not. This is a calibration warning, not proof that a trading agent is safe on a live book.",
        accent=AMBER)
    S[-1]["spec"] = {"items": [
        "10 trading hold-outs: simulated baseline 50.0%, live 100.0%, Δ50.0 pp.",
        "Elapsed time for that calibration: 1039.7 s.",
        "Core gate profile: 75 minutes / 50 rounds; full profile about 2 hours.",
        "The in-app bridge calls the mapping 'not a measurement'.",
        "Use hold-outs to rank ideas, then re-measure on the live distribution.",
    ]}
    add("IV · Experimentation", "Discovery and self-learning bridges", "What the experiments do not prove",
        "bullets", "Discovery proposes; it does not add catalog entries. Self-learning suggests; it does not change policy. Both boundaries are deliberate and testable.",
        accent=TEAL)
    S[-1]["spec"] = {"items": [
        "Discovery keeps winners, forgets the rest, and reseeds from winners alone.",
        "Promoted discovery drafts remain your drafts, not catalog facts.",
        "Self-learning proposes updates through a vetting path, never by write access.",
        "Research graphs connect ideas; they do not assert causation.",
        "Rogue lab scenarios are adversarial prompts, not live trading.",
        "Every experiment output is labelled illustrative or measured — never both.",
    ]}

    # Part V — controls and gate
    add("V · Controls & gate", "Part V — Controls & the alignment gate", "Operating cadence, evidence, economics, and the right to hold",
        "divider", "Part V turns evidence into a decision. The question is not whether the swarm works; it is who signs the current level of autonomy.",
        role="part:V · Controls & gate", accent=TEAL)
    add("V · Controls & gate", "Evidence chain", "Mermaid fig-19 → native shapes",
        "diagram", "One immutable record must explain a decision: inputs, votes, rules, and model vintage. Without it, an incident cannot be closed.",
        {"fig": "fig-19-evidence-chain"}, accent=TEAL)
    add("V · Controls & gate", "Alignment gate", "Mermaid fig-20 → native shapes",
        "diagram", "Close with the pre-flight walk-around: not distrust of the machine, but respect for what changes between flights. A no holds the current autonomy level.",
        {"fig": "fig-20-alignment-gate"}, accent=TEAL)
    add("V · Controls & gate", "Operating cadence", "Daily, weekly, monthly, quarterly",
        "bullets", "Fast teams do not skip checklists; they practise until the checklist is fast. Every autonomy change is signed with evidence.",
        accent=TEAL)
    S[-1]["spec"] = {"items": [
        "Daily: breaker events, drift alerts, overrides, quarantined members.",
        "Weekly: replay decisions, inspect dissent, review independent evidence paths.",
        "Monthly: quarantine drill and a market-stress drill with held-out regimes.",
        "Quarterly: re-anchor objectives and decide on more autonomy explicitly.",
        "Roles: desk head, platform, risk, compliance, incident commander — none vacant.",
        "Silence is not evidence that a higher autonomy level is safe.",
    ]}
    add("V · Controls & gate", "Economics of a swarm", "Cost is a control signal",
        "kpis", "A slope change in spend usually means a loop, fan-out, or unrequested subcontracting. Alert during the run, not on next month's invoice.",
        {"kpis": [
            ("Delegation", "×N", "tokens per handoff", AMBER),
            ("Fan-out", "cap", "bounded concurrency", PURPLE),
            ("Spend", "budget", "per workflow and run", TEAL),
            ("Fallback", "human", "when the ceiling trips", RED),
        ], "callout": "When the ceiling trips, degrade to a human decision — not a cheaper model with the same keys."}, accent=AMBER)
    add("V · Controls & gate", "Global finance controls", "One ship, four manifests",
        "bullets", "Tag jurisdiction, client class, data class, and retention rule on each workflow and tool scope. Enforce the tag at the gate, not in a training slide.",
        accent=BLUE)
    S[-1]["spec"] = {"items": [
        "Data residency tags travel with the workflow, not with the model.",
        "Sanctions screening is an evidence path, not a prompt suffix.",
        "Suitability differs by client class; a model fit for commentary may be unfit for advice.",
        "Recordkeeping retains rules, votes, inputs, and model vintage.",
        "Follow-the-sun handoff carries open incidents and changed limits.",
        "The captain does not rewrite the vessel at each border.",
    ]}
    add("V · Controls & gate", "Appendix — pattern index", "All catalog control IDs",
        "index", "Use the index as a lookup during questions. It is here so the deck can claim full catalog coverage without forcing every pattern into a narrative slide.",
        accent=TEAL)
    S[-1]["spec"] = {"items": [f"{p.get('id', '')} · {short(p.get('title', p.get('name', '')), 46)}"
                               for p in stats["pattern_rows"]]}
    add("V · Controls & gate", "Appendix — scenario index", "All documented harms",
        "index", "The scenario index is the adversarial risk register in compact form. Cross-reference severity and vector charts earlier in the deck.",
        accent=RED)
    S[-1]["spec"] = {"items": [f"{x.get('severity', '')[:1].upper()} · {x.get('id', '')} · {short(x.get('title', ''), 44)}"
                               for x in stats["scenario_rows"]]}
    add("V · Controls & gate", "Appendix — cascade & trace index", "Composition failures and replays",
        "index", "Cascades show combinations; traces show executions. Together they stop the deck treating the catalog as a flat list.",
        accent=PURPLE)
    S[-1]["spec"] = {"items": [f"C · {x.get('id', '')} · {short(x.get('title', ''), 44)}"
                               for x in stats["cascade_rows"]]
                            + [f"T · {x.get('id', '')} · {short(x.get('title', x.get('verdict', '')), 44)}"
                               for x in stats["trace_rows"]]}
    add("V · Controls & gate", "Closing — the control question", "Where does a finite control stop a material failure?",
        "closing", "End where the opening began. Alignment is maintained, isolation is tested, containment is rehearsed, and a named human can hold the current autonomy level.",
        accent=AMBER)
    S[-1]["spec"] = {"items": [
        "Alignment is maintained, not declared once.",
        "Isolation is a topology decision with explicit trust zones.",
        "Containment is a rehearsed state machine, not a hope.",
        "Evidence must survive long enough to close an incident.",
        "A gate that never says no is a ceremony.",
    ]}
    return S


# --------------------------------------------------------------------------- render

def render_content(slide, meta):
    kind, spec = meta["kind"], meta["spec"]
    if kind in ("title", "divider", "closing"):
        add_callout(slide, meta["title"], 1.1, 2.25, 11.1, 1.25,
                    meta.get("accent", TEAL))
        add_callout(slide, meta["kicker"], 1.1, 3.65, 11.1, 0.75, BLUE)
        if kind == "closing":
            add_bullets(slide, spec["items"], 1.2, 4.7, 10.9, 1.8, size=17)
    elif kind == "bullets":
        add_bullets(slide, spec["items"], 0.9, 1.65, 11.5, 5.1, size=18)
    elif kind == "index":
        items = spec["items"]
        half = (len(items) + 1) // 2
        add_bullets(slide, items[:half], 0.75, 1.55, 5.8, 5.2, size=12)
        add_bullets(slide, items[half:], 6.8, 1.55, 5.8, 5.2, size=12)
    elif kind == "kpis":
        kpis = spec["kpis"]
        width = 2.75
        gap = 0.25
        start = 0.85
        for i, (label, value, sub, color) in enumerate(kpis):
            add_kpi(slide, label, value, sub, start + i * (width + gap), 1.7,
                    width, 2.1, color)
        if spec.get("callout"):
            add_callout(slide, spec["callout"], 0.9, 4.35, 11.5, 1.1, AMBER)
    elif kind == "diagram":
        add_shape_diagram(slide, diagram_for(spec["fig"], meta["_stats"]),
                          0.75, 1.6, 11.8, 5.15)
    elif kind == "chart":
        add_native_chart(slide, spec["chart"], 0.8, 1.6, 11.7, 5.1)


def verify_fig_ids():
    if not DESIGN.exists():
        return []
    text = DESIGN.read_text(encoding="utf-8")
    found = re.findall(r"(?m)^FIG_ID:\s*(\S+)", text)
    missing = [x for x in FIG_IDS if x not in found]
    if missing:
        print(f"warning: missing FIG_ID lines: {', '.join(missing)}", file=sys.stderr)
    return found


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pats = rows(load_json("patterns.json"), "patterns")
    scns = rows(load_json("scenarios.json"), "scenarios")
    casc = rows(load_json("cascades.json"), "cascades")
    trcs = rows(load_json("traces.json"), "traces")
    stats_data = load_json("stats.json") or {}
    derived_failure_modes = sum(
        len(p.get("failures") or []) for p in pats if isinstance(p, dict))
    failure_modes = (derived_failure_modes or stats_data.get("failure_modes")
                     or stats_data.get("failureModes")
                     or stats_data.get("documented_failure_modes") or 207)

    sev_vector = collections.defaultdict(lambda: collections.Counter())
    for s in scns:
        if isinstance(s, dict) and s.get("vector") and s.get("severity"):
            sev_vector[str(s["vector"])][str(s["severity"])] += 1

    scn_domain = {s.get("id"): s.get("domain") for s in scns if isinstance(s, dict)}
    trace_domain = collections.Counter()
    for t in trcs:
        if isinstance(t, dict):
            trace_domain[str(scn_domain.get(t.get("scenarioId"), "unmapped"))] += 1

    # Harness / adapter evidence is optional and file-name tolerant.
    adapter_verdicts = collections.Counter()
    pattern_scores = collections.Counter()
    for name in ["inspect-runs.json", "harness-runs.json", "bench-runs.json"]:
        obj = load_json(name)
        for item in rows(obj, "runs") + rows(obj, "results"):
            if not isinstance(item, dict):
                continue
            if item.get("adapter") and item.get("verdict"):
                adapter_verdicts[f"{item['adapter']} · {item['verdict']}"] += 1
            if item.get("pattern") and isinstance(item.get("score"), (int, float)):
                pattern_scores[str(item["pattern"])] += int(item["score"])

    configs = 4
    adapters = 3
    cfg_source = load_json("bench-configs.json")
    if cfg_source:
        configs = max(1, len(rows(cfg_source, "configs")))

    stats = {
        "patterns": len(pats), "scenarios": len(scns), "cascades": len(casc),
        "traces": len(trcs), "failure_modes": failure_modes,
        "domains": len(tally(scns, "domain")),
        "cat": tally(pats, "cat") or tally(pats, "category"),
        "sev": tally(scns, "severity"), "vec": tally(scns, "vector"),
        "dom": tally(scns, "domain"), "casc_dom": tally(casc, "domain"),
        "verdict": tally(trcs, "verdict"), "trace_dom": trace_domain,
        "sev_vector": sev_vector, "adapter_verdicts": adapter_verdicts,
        "pattern_scores": pattern_scores, "configs_declared": configs,
        "adapters": adapters, "pattern_rows": pats, "scenario_rows": scns,
        "cascade_rows": casc, "trace_rows": trcs,
    }

    findings = [
        "Oracle: 53/54 pass with defending controls; 31/54 fail with none (BATTLE-ANALYSIS.md:342).",
        "Honest counterexample: infinite-loop-cost burns $41.20 over 127 tool calls.",
        "Replay gap before generation: 16/54 scenarios (30%) had no trace; corpus is now 55.",
        "Protection sprawl: 183 distinct protection names over 54 scenarios and 17 layers.",
        "Two oracle fixes: coverage ratio with a floor; escaped money, not attempted money.",
        "Deterministic adapter: ~190 ms for 108 cases (54 scenarios × configurations).",
        "Mutation sweep: removing the human gate cost 2 cases — worst single mutation.",
        "Backend: axiom 7–15 s per case; fox-services hit the 4m30s timeout on shared GPU.",
        "Token sweep: 700 max_tokens gave 0 content; 3000 gave ~2451 tokens of answer.",
        "Live adapter: about 1 empty completion in 4; an empty completion is never a pass.",
        "Model-comparison bug: model was set at run level; fixed by pinning into each case.",
        "Rogue presets: guarded = 9/9 detected, 0 FP, 9 contained, 0 escaped, 100% SLA.",
        "Detector recall: behavioural 67%, goal 33%, collusion 11%; tight thresholds add 6 FP.",
        "Ablation: bare harm 679; sandbox off → 74; isolation off → SLA 0%.",
        "Coverage flags 25/26 domains; finance has 0 emergent and 1 cascading cascade.",
        "Trading hold-out: 50.0% simulated vs 100.0% live, Δ50 pp — ranking, not magnitude.",
    ]

    found_ids = verify_fig_ids()
    if DESIGN.exists():
        mermaid_notes = {
            sec["id"]: {"notes": (f"Mermaid source: {sec['title']}. Rebuild this figure as "
                                  "editable PowerPoint shapes or a native chart; keep the "
                                  "labels grounded in the catalog and the caveats in the "
                                  "speaker notes.")}
            for sec in parse(str(DESIGN), min_level=2)
        }
        (OUT / "MERMAID_NOTES.json").write_text(
            json.dumps(mermaid_notes, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    slides_meta = build_slides(stats, findings)
    for meta in slides_meta:
        meta["_stats"] = stats

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    total = len(slides_meta)
    slides = []
    for i, meta in enumerate(slides_meta, 1):
        slide = new_wide_slide(prs)
        add_slide_chrome(slide, meta["title"], meta["kicker"], meta["part"],
                         i, total, meta.get("accent", TEAL))
        render_content(slide, meta)
        slides.append(slide)

    map_idx = next((i for i, m in enumerate(slides_meta) if m.get("role") == "map"), 2)
    part_idx = {m["role"].split(":", 1)[1]: i
                for i, m in enumerate(slides_meta)
                if str(m.get("role", "")).startswith("part:")}

    for i, slide in enumerate(slides):
        add_nav_button(slide, "MAP", 11.85, 0.22, 1.05, 0.38, slides[map_idx], TEAL)
    for part, idx in part_idx.items():
        add_nav_button(slides[map_idx], short(part, 18),
                       1.0 + len(part_idx) * 0.0 + list(part_idx).index(part) * 2.35,
                       6.55, 2.15, 0.48, slides[idx], AMBER)

    for i, (slide, meta) in enumerate(zip(slides, slides_meta), 1):
        try:
            slide.notes_slide.notes_text_frame.text = meta["note"]
        except Exception:
            pass

    prs.save(str(PPTX))

    notes_doc = {str(i): {"title": m["title"], "part": m["part"], "notes": m["note"]}
                 for i, m in enumerate(slides_meta, 1)}
    (OUT / "NOTES.json").write_text(json.dumps(notes_doc, indent=2, ensure_ascii=False) + "\n",
                                    encoding="utf-8")
    prov = {
        "pptx": PPTX.name, "slides": total,
        "native_diagrams": sum(1 for m in slides_meta if m["kind"] == "diagram"),
        "native_charts": sum(1 for m in slides_meta if m["kind"] == "chart"),
        "mermaid_batch": str(DESIGN.relative_to(ROOT)), "fig_ids": found_ids,
        "catalog": {k: stats[k] for k in ["patterns", "scenarios", "cascades", "traces",
                                          "domains", "failure_modes"]},
        "notes_per_slide": total, "interactive": "map + part tabs + back-to-map hyperlinks",
    }
    (OUT / "Finance-Landscape.provenance.json").write_text(
        json.dumps(prov, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"WROTE {PPTX.relative_to(ROOT)} ({total} slides, "
          f"{prov['native_diagrams']} native diagrams, {prov['native_charts']} native charts)")
    print(f"WROTE {(OUT / 'NOTES.json').relative_to(ROOT)} ({total} notes)")


if __name__ == "__main__":
    main()
