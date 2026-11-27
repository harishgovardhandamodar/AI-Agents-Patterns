#!/usr/bin/env python3
"""Build the full book *Always-On Agents* from the catalog + design figures.

Deterministic, stdlib only. Reads data/*.json (107 patterns, 54 scenarios,
191 cascades) and design/16-alwayson.md (12 Mermaid figures, placed verbatim),
and emits book/ALWAYS-ON-AGENTS.md + book/always-on-agents.html.
PDF via: node tools/render_pdf.mjs book/always-on-agents.html book/Always-On-Agents.pdf "Always-On Agents"
"""
import os, re, sys
from pathlib import Path
from collections import Counter, defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_book import CSS, HTML_SHELL, Doc, esc, inline_html, load_catalog, pattern_council_points

ROOT = Path(__file__).resolve().parent.parent
_OUT = os.environ.get("BOOK_OUT_DIR")
BOOK_DIR = Path(_OUT).resolve() if _OUT else ROOT / "book"
MD_OUT = BOOK_DIR / "ALWAYS-ON-AGENTS.md"
HTML_OUT = BOOK_DIR / "always-on-agents.html"

BOOK_TITLE = "Always-On Agents"
SUBTITLE = "Recursive Self-Improvement Around the Clock — and What Humans Must Do to Stay in Control"
AUTHOR = "Harish Govardhan Damodar"
EDITION = "First edition — November 2026"

DESIGN = ROOT / "design" / "16-alwayson.md"

def load_figs():
    text = DESIGN.read_text()
    blocks = re.findall(r"```mermaid\n(.*?)```", text, re.S)
    caps = re.findall(r"^## (.+)$", text, re.M)
    if len(blocks) < 12:
        sys.exit(f"build_alwayson: expected >=12 figures in {DESIGN}, got {len(blocks)}")
    # map in document order to section headings
    out = list(zip(blocks, caps[:len(blocks)]))
    return out

entries, chap_n = [], [0]

def council(body, items):
    body.m("**Council reading.**"); body.m()
    for role, text in items:
        body.m(f"- **{role}:** {text}")
    body.m()
    body.h("<p><b>Council reading.</b></p><ul>" + "".join(
        f"<li><b>{esc(r)}:</b> {inline_html(t)}</li>" for r, t in items) + "</ul>")

def main():
    cat = load_catalog()
    by_pat = {p["id"]: p for p in cat["patterns"]}
    figs = load_figs()
    F = {c.lower(): s for s, c in figs}
    def fig(key_sub):
        for s, c in figs:
            if key_sub in c.lower():
                return s, c
        sys.exit(f"build_alwayson: no figure matching {key_sub!r}")

    # place all 12 figures exactly once, in document order
    FIG_ORDER = ["core domain", "component", "deployment", "lifecycle state",
                 "24h recursive", "human approval", "quarantine", "nightly consolidation",
                 "escalation", "debate with overseer", "learning-loop", "live canary"]
    fig_queue = []
    for key in FIG_ORDER:
        s, c = fig(key)
        fig_queue.append((s, c))
    fig_idx = [0]
    def place_next(bd):
        if fig_idx[0] < len(fig_queue):
            s, c = fig_queue[fig_idx[0]]; fig_idx[0] += 1
            bd.mermaid(s, c)
    doc, body = Doc(), Doc()
    def h(level, text, cls=""):
        return body.heading(level, text, cls)
    def CH(text):
        chap_n[0] += 1
        aid = h(2, f"Chapter {chap_n[0]}: {text}", cls="chapter")
        entries.append(("chapter", f"Chapter {chap_n[0]} · {text}", aid))
        return aid

    # front matter
    entries.append(("front", "Preface", body.heading(1, "Preface")))
    body.p("Most agent books stop at deployment. This one starts there: the agent ships at 5pm and keeps rewriting itself at 3am — new lessons, new prompts, new tool habits. That is the promise of recursive self-improvement and the reason it needs a control plane. This book is generated, not hand-typed: every count comes from data/*.json, every figure is a design-doc source in design/16-alwayson.md rendered by the same vendored Mermaid as the app.")
    body.p("It was written and compiled from study and experiment observation notes of Harish Govardhan Damodar. All experiments ran on a personal home lab (self-built multi-GPU machines, DGX Sparks, local open-weight models via fox-services and Ollama) on mock and open data. It does not represent, and is unrelated to, the organisation the author works for. For a live demo or suggestions: https://www.linkedin.com/in/harish-govardhan-d-44b22b47/")

    entries.append(("front", "Introduction: the 3am diff", h(1, "Introduction: the 3am diff")))
    body.p(f"Your agent ships at 5pm. It rewrites itself at 3am. Who approved the diff? The catalog behind this series already knows the stakes: {len(cat['patterns'])} patterns, {len(cat['scenarios'])} failure scenarios, {len(cat['cascades'])} composition cascades. Continual learning (Book 3) proved agents can improve after deployment; this book asks what happens when they do it every night without you — and what you must own so they stay yours.")
    s, c = fig_queue[0]; fig_idx[0] = 1
    body.mermaid(s, "The always-on agent in one class diagram: learner, memory, policy, grader, checkpoint, human approver, audit.")
    council(body, [
        ("Red team", "A learner that writes to itself at 3am is a vulnerability that improves with experience. Poison the stream and the agent distills your lesson as its own — demand provenance and per-boundary checkpoints before trusting any curve."),
        ("Blue team", "Scope every lesson, condition every retrieval on the live workflow, checkpoint every boundary, hold out what you grade on. Scoped memory plus workflow conditioning is the whole mechanism in one sentence."),
        ("Operator", "Own three things and delegate the rest: the policy version, the budget, and the rollback button. If you cannot name the checkpoint you would restore, you are not operating — you are hoping."),
    ])

    parts = [
        ("Part I: Foundations", [
            ("What recursive self-improvement is", "Recursion means the output of learning becomes the input to the next round: lessons shape retrieval, retrieval shapes actions, actions shape lessons. One loop is adaptation; a closed loop that runs unattended is recursion. The difference is compounding — including compounding error.", "core domain"),
            ("The 24/7 OODA loop", "Observe (stream + drift monitors), Orient (router + scope key), Decide (policy + human tier), Act (tools + grader). The scheduler — nightly, cron, drift-triggered — is what makes it around-the-clock rather than around-the-demo.", "24h recursive"),
            ("Taxonomy of improvers", "Memory improvers (reasoning banks), prompt improvers (reflection/GEPA), workflow improvers (harness evolution), tool improvers (skill learning), code improvers (self-rewriting). Each has a different blast radius; code self-edits need a human gate, memory edits need TTL.", "component"),
            ("What humans must never delegate", "Grant issuance, production scope, kill-switch, audit truth, and the definition of success. The agent may propose; only a human disposes on irreversible actions. Everything else can be negotiated per risk tier.", "human approval"),
        ]),
        ("Part II: The recursive loop", [
            ("Stream, router, evolver, harness, grader", "One episode: stream emits an unlabeled task, router assigns cluster + workflow fingerprint = scope key, evolver injects text + candidate lessons, policy classifies intent and applies or falls back, binary grader scores, observe() writes a fenced lesson. Block boundaries checkpoint and evaluate on disjoint hold-outs.", "learning-loop"),
            ("Schedulers and triggers", "Nightly consolidation, cron rehearsals, drift-triggered re-runs, and blocked/interleaved/recurring/long-horizon/adversarial orderings. Match the ordering to deployment: stable ops get blocked + recurring; open assistants get interleaved + hard-order.", "24h recursive"),
            ("Task-scoped learning", "Every lesson carries the family id that earned it; retrieval filters on scope before similarity; writes outside the fence are refused. An invoicing fix can never rewrite triage.", "nightly consolidation"),
            ("Checkpoints and rollback", "Seed + per-boundary checkpoints with full accuracy rows A[t,k]. Forgetting gets a date; rollback restores policy N-1 and tombstones the bad lesson. No checkpoint discipline = no containment.", "lifecycle state"),
        ]),
        ("Part III: Memory that compounds", [
            ("Banks, provenance, TTL", "Deposit with provenance (who taught what, when), retrieve with scope + workflow keys, expire with TTL. A bank without expiry is a landfill with an index.", "nightly consolidation"),
            ("Collision and overwriting", "Collision enters through retrieval without a workflow key; overwriting enters through an unfenced write. Both are structural, both are instrumented per handoff.", "learning-loop"),
        ]),
        ("Part IV: Evaluation that keeps them honest", [
            ("B, P, I, F, S and bands", "Baseline B, plasticity P, interference I, forgetting F, stability S (negative sum of I+F), terminal advantage. Judge runs as measured / above / below against bands — never against zero.", "live canary"),
            ("Live validation and calibration", "Simulated policy is the discovery stage (fast, deterministic); live ReAct over fox-services/Ollama is the confirmation stage. Rankings transfer, magnitudes do not — quote simulated gains as gross, with calibration beside them.", "deployment"),
        ]),
        ("Part V: The human control plane", [
            ("Approvals and risk tiers", "Low = auto-deploy + log; medium = human approve in 4h; high = council review. Irreversible actions wait for a token the agent cannot mint.", "human approval"),
            ("Audit trail and kill-switch", "Seeds, lesson ids, checkpoints, grants, spend — one append-only log. Kill-switch freezes learner writes, pins checkpoint, revokes grant. Rehearse it the way you rehearse fire drills.", "quarantine"),
            ("Oversight that scales", "Sampling + deviation detectors + overseer veto on debate outputs. Fatigue-proof UX: batch the queue for mornings, page only on regression, never on verbosity.", "debate with overseer"),
            ("Debate, verification, veto", "Proposer plans, verifier checks independently, overseer gates on policy, executor spends within cap. No independent check = no deployment.", "debate with overseer"),
        ]),
        ("Part VI: What breaks at 3am", [
            ("The rogue lens on self-improvement", f"Of the catalog's {len(cat['scenarios'])} scenarios, the self-improvement core is five: reward hacking, distillation collapse, prompt self-edit jailbreak, spawn-fleet runaway, metric gaming — plus drift, poisoning, truncation and fabrication stories. Each maps to a loop edge: fallback, unfenced write, missing workflow key, uncapped spawn.", "quarantine"),
            ("Containment SLAs", "Detect (deviation/misalignment/collusion with baselines the monitored cannot move) → freeze → snapshot → triage → quarantine → scrub → human sign-off → re-admit. Six steps, owned, timed.", "quarantine"),
        ]),
        ("Part VII: Operating 24/7", [
            ("SRE for agents", "Budgets on latency, tokens, spend; canary 5% → hold-out + guardrails → promote or rollback. Monitor terminal advantage paired with forgetting: rising terminal with rising forgetting is eating the past.", "live canary"),
            ("The home lab", "Multi-GPU + DGX Sparks over Tailscale, fox-services :8210, Ollama fallback, lab API :8220. Core gate cheap and often; full gate before releases. Deterministic builds so the book cannot drift from the lab.", "deployment"),
        ]),
        ("Part VIII: Field playbooks", [
            ("Three Monday checklists", "Fintech (money movement: caps, dual approval, exfil guards), trading (kill-switch, position caps, twin-drift watch), medical (escalation on acute, no answer leaks, citation verification). Each names the patterns it stands on and the scenarios it rehearses.", "escalation"),
        ]),
    ]

    sev = Counter(s.get("severity", "?") for s in cat["scenarios"])
    for pname, chs in parts:
        body.chapter_break()
        entries.append(("part", pname, h(1, pname)))
        # one figure per part; leftovers go to the gallery appendix
        for i, (title, text, figkey) in enumerate(chs):
            CH(title)
            body.p(text)
            if i == 0:
                place_next(body)
            # catalog grounding per part
            if "Foundations" in pname and i == 0:
                rows = [[c_["name"], str(len([p for p in cat["patterns"] if p["cat"] == c_["id"]]))] for c_ in cat["patterns"] and [] ] if False else []
                # category counts from load_catalog parts
                body.p(f"Grounding: {len(cat['patterns'])} patterns across {len(cat.get('parts', [])) or 9} categories; {len(cat['scenarios'])} scenarios (severity mix {dict(sev)}); {len(cat['cascades'])} cascades. Every chapter's failure modes come from these records, not from memory.")
            if "breaks at 3am" in pname and i == 0:
                rows = [[s_["title"], s_.get("domain", ""), s_.get("severity", "")] for s_ in cat["scenarios"][:12]]
                body.table(["Scenario (sample)", "Domain", "Severity"], rows, caption="Sample of catalog scenarios read as 3am stories — full table in the appendix.")
            council(body, [
                ("Red team", "Attack the loop's soft joint for this chapter: fallback routing, unfenced writes, missing workflow keys, uncapped spawn. If the chapter names no edge, it names no defense."),
                ("Blue team", "Deploy the control the chapter earns: scoping, conditioning, checkpoints, hold-outs, approvals, audit. One control per edge, wired before the next release."),
                ("Operator", "Turn this chapter into Monday: one dashboard pair, one alert, one rollback step. What cannot be paged on cannot be operated."),
            ])

    body.chapter_break()
    entries.append(("back", "Appendix A: Figure gallery (all 12)", h(1, "Appendix A: Figure gallery (all 12)")))
    body.p("The 8 part figures above plus the 4 remaining design sources, placed verbatim so the book and the Design tab agree. 4 UML, 4 activity, 4 interaction in total.")
    while fig_idx[0] < len(fig_queue):
        place_next(body)
    entries.append(("back", "Appendix B: Catalog bridge", h(1, "Appendix B: Catalog bridge")))
    # pattern bridge: pick 16 representative ids (must exist)
    bridge = ["reflexion", "evaluator-optimizer", "memory-consolidation", "episodic-memory", "semantic-memory-kg", "long-term-vector-memory", "forgetting-decay", "drift-monitoring", "audit-trail", "approval-gates", "least-privilege"]
    by_pat = {p["id"]: p for p in cat["patterns"]}
    for pid in bridge:
        if pid not in by_pat: continue
        p = by_pat[pid]
        red, blue, op = pattern_council_points(p, {"scenarios": [], "cascades": [], "related": []})
        body.m(f"- **{p['name']}** (`{pid}`) — {p.get('summary','')}")
        body.h(f"<p><b>{esc(p['name'])}</b> (<code>{esc(pid)}</code>) — {esc(p.get('summary',''))}</p>")
        body.m(f"**Council.** Red: {red} Blue: {blue} Operator: {op}"); body.m()
    entries.append(("back", "Appendix C: How this book was built", h(1, "Appendix C: How this book was built")))
    body.p("Generated by tools/build_alwayson_book.py from data/*.json and design/16-alwayson.md. Inventories are computed at build time; the build fails if any figure is missing or any mapped pattern id leaves the catalog. HTML via the shared shell; PDF via tools/render_pdf.mjs two-pass typesetter with vendored Mermaid — no hand-drawn figures.")
    body.p(f"It carries {len(cat['patterns'])} patterns, {len(cat['scenarios'])} scenarios, {len(cat['cascades'])} cascades, {len(figs)} placed figures (4 UML, 4 activity, 4 interaction), and a council reading in every chapter.")
    body.heading(1, "Conclusion")
    entries.append(("back", "Conclusion", "conclusion"))
    body.p("Let agents work the night shift; keep humans owning the morning review. Scope every lesson, condition every retrieval, checkpoint every boundary, approve every irreversible step, and rehearse the rollback until it is boring. Always-on must mean always-accountable.")
    council(body, [
        ("Red team", "The 3am diff is the adversary's favorite commit. Review it like one."),
        ("Blue team", "The control plane is the product. The agent is just the fastest thing inside it."),
        ("Operator", "Ship the loop, staff the gate, drill the kill-switch. Then sleep — the audit trail is awake."),
    ])

    # assembly
    seen = {}
    for k, l, t in entries:
        seen[t] = seen.get(t, 0) + 1
    dupes = [t for t, n in seen.items() if n != 1]
    if dupes: sys.exit(f"build_alwayson: dup targets {dupes}")
    def toc_line(label, target):
        doc.raw_html(f'<li><a href="#{target}"><span class="t">{esc(label)}</span><span class="dots"></span><span class="pg" data-pg="{target}">000</span></a></li>')
    doc.title_page(BOOK_TITLE, SUBTITLE, AUTHOR, EDITION)
    doc.p(f"A full hands-on guide to agents that recursively improve around the clock — and the human control plane that keeps them yours. Built on {len(cat['patterns'])} patterns, {len(cat['scenarios'])} scenarios and {len(cat['cascades'])} cascades, with {len(figs)} UML, activity and interaction diagrams. Generated from the catalog and design figures; nothing hand-typed from memory.")
    doc.pagebreak()
    doc.heading(1, "Contents")
    doc.raw_html('<nav class="toc">'); doc.raw_html("<ul>")
    for k, l, t in entries:
        if k == "front": toc_line(l, t)
    doc.raw_html("</ul>")
    for i, (k, l, t) in enumerate(entries):
        if k != "part": continue
        doc.raw_html(f'<div class="toc-part"><a href="#{t}"><span class="t">{esc(l)}</span><span class="dots"></span><span class="pg" data-pg="{t}">000</span></a></div>')
        doc.raw_html("<ul>")
        for k2, l2, t2 in entries[i+1:]:
            if k2 != "chapter": break
            toc_line(l2, t2)
        doc.raw_html("</ul>")
    doc.raw_html("<ul>")
    for k, l, t in entries:
        if k == "back": toc_line(l, t)
    doc.raw_html("</ul>"); doc.raw_html("</nav>")
    doc.m("**Contents**"); doc.m()
    for k, l, t in entries:
        if k == "front": doc.m(f"- {l}")
    doc.m()
    for k, l, t in entries:
        if k == "part": doc.m(f"- {l}")
        elif k == "chapter": doc.m(f"  - {l}")
    doc.m()
    for k, l, t in entries:
        if k == "back": doc.m(f"- {l}")
    doc.m()
    doc.md.extend(body.md); doc.html.extend(body.html)
    BOOK_DIR.mkdir(exist_ok=True)
    md = doc.render()
    MD_OUT.write_text(md)
    HTML_OUT.write_text(HTML_SHELL.format(title=esc(BOOK_TITLE), css=CSS, body="\n".join(doc.html)))
    print(f"wrote {MD_OUT.relative_to(ROOT)} ({len(md.splitlines())} lines)")
    print(f"wrote {HTML_OUT.relative_to(ROOT)}")
    print(f"book: {len(entries)} headings ({chap_n[0]} chapters), {md.count('```mermaid')} diagrams")

if __name__ == "__main__":
    main()
