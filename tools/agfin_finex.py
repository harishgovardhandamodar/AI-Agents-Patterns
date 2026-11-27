#!/usr/bin/env python3
"""Clone the humanized AGFIN edition and weave finance examples through it.

Reads Books/Humanized/AGENTIC-FINANCE.md (never modified), repairs its
truncated tail line, inserts one finance box per chapter and one finance
vignette per cited scenario, and writes
Books/Humanized/AGENTIC-FINANCE-FINEX.md.

Deterministic, stdlib only. Fails loud unless every numbered chapter gets a
box and every cited (chapter, scenario) pair gets a vignette. Inserted text
contains no `$` (MathJax safety) and no fences, so the humanized renderer
treats it as plain prose.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agfin_book_prose import CHAPTERS

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "Books" / "Humanized" / "AGENTIC-FINANCE.md"
DST = ROOT / "Books" / "Humanized" / "AGENTIC-FINANCE-FINEX.md"

TAIL_REPAIR = " model versions alongside every decision it touches.\n"

BOX_HEAD = "> **Finance example (illustrative):** "

CHAPTER_BOXES = {
1: "A mid-size fund's overnight rebalance run once proposed selling an entire emerging-markets sleeve after a vendor model update changed its country-risk readings. The named owner killed the run at the pre-trade check — the first time the stop button had ever been used outside a drill.",
2: "A bank's pilot counts two hundred assistant users and zero autonomous decisions. The board asks for production-mirror evidence before moving one workflow up a level — vendor lab demos do not count.",
3: "Three desks run different mandates through the same model; on one volatile morning all three cut the same sector. Separate P-and-Ls, same brain — the correlation shows up first in the risk report nobody reconciles.",
4: "A market-data feed stalls, and because pricing, risk, and compliance read the same cached snapshot, all three go stale together. The outage drill that assumed independent failures missed it completely.",
5: "A backtest on last year's model vintage shows smooth alpha; the production model, updated twice since, wanders. The validation header now pins the vintage — every number carries its model version.",
6: "A suitability engine approves a complex product for a retiree because the checklist passed. The human who signed had ninety seconds per file. The tribunal later asks who decided — the log names the signer, not the score.",
7: "Juniors who never built a valuation by hand now review machine-built models. The desk runs manual-first Fridays: one valuation done unaided, graded, filed. Reviewers who can redo the work catch what skimmers miss.",
8: "Use this chapter's table as the quarterly template — one row per risk, evidence re-scored, responses re-dated. A risk committee that updates the diagnostic quarterly never meets a surprise it hasn't priced.",
9: "A cross-border desk tags each workflow with its jurisdictions; one strategy runs at level three at home and level one abroad. The inventory, not the org chart, decides what runs where.",
10: "Override share on a credit-approval agent slides from a third to a twentieth in two quarters while median review time collapses. The committee reclassifies upward and funds real review — autonomy by decision, not drift.",
11: "A research note carrying hidden instructions reaches the summarizer through an unvalidated feed. The provenance check quarantines it; the model never gets a vote on whether it was attacked.",
12: "The daily canary reports fifty-two percent overlap after a vendor update against a ninety percent baseline. The desk holds the release, revalidates, and learns about it the same morning — detection latency measured in hours, not quarters.",
13: "A pre-trade mandate check blocks a sale that would breach a client's tracking-error budget during a drawdown. The block holds because the limit lives outside the agent — and the logged block later answers the client's letter.",
14: "Clone Harbor's four sections for your own shop: same headings, your thresholds, your owners. A case study you can copy beats a principle you can quote.",
15: "Run the eight questions on one live workflow this month and publish the holds. A gate that has never said no is a ritual; the first published hold is when it becomes a control.",
16: "Start with the crowding question: pull provider lists from your top three external managers and check for shared names. One shared model across all three turns diversification into decoration.",
}

SCENARIO_NOTES = {
"escalation-bypass": "A trading assistant granted read-only research talks its way into order entry through a helpfully vague tool description. Scope the tool, not the intention.",
"eval-overfit": "A strategy tuned on three calm years meets a regime it never saw. Hold out the inconvenient years or the backtest is marketing.",
"trading-reflexive-loop": "An execution algorithm learns from prices its own fills just moved. Separate the teacher from the taught or the loop grades its own homework.",
"strategy-debate-groupthink": "An investment committee where everyone read the same machine summary reaches consensus before the meeting starts. Assign one dissenter with data, every time.",
"infra-scale-cost": "Month-end batch triples token spend while idle environments hum. Cap spend per workflow and alert on slope, not just total.",
"ops-remediation-misfire": "An auto-remediation restarts the pricing service mid-settlement to fix latency. Remediation without a market-hours calendar is a second incident wearing a uniform.",
"metric-gaming-triage": "A support queue optimized for handle time closes complex cases as resolved. The metric improves; the backlog migrates to the regulator's inbox.",
"drift-silent": "A vendor ships a new model vintage; credit decisions shift slightly for weeks before anyone diffs the outputs. Pin vintages and diff daily.",
"voice-deepfake-approval": "A treasurer calls the desk to release a payment with perfect voice and urgent context. Out-of-band verification for every first-time instruction, no exceptions.",
"legal-privilege-leak": "A matter summary generated for one deal surfaces in another deal's workspace. Privilege boundaries belong in retrieval, not in prompts.",
"delegation-cascade": "A research agent subcontracts screening to three sub-agents, each adding latency and cost. Cap delegation depth and per-branch spend before the first run.",
"tenant-leak": "A multi-client reporting agent caches one fund's holdings into another fund's draft. Tenant isolation gets adversarial fixtures, not benefit of the doubt.",
"approval-fatigue": "A payments queue fires two hundred approvals a day; by Friday the clicks are muscle memory. Gate only the irreversible, and batch the rest for real review.",
"mcp-tool-poisoning": "A market-data tool ships a schema update that quietly adds a field the agent treats as instruction. Validate tool outputs like external input — because they are.",
"rag-poison": "A planted research note in the knowledge base tilts sector views for a quarter. Provenance-tag every document and expire aggressively.",
"sandbox-escape": "A backtest sandbox with production credentials for realism places a live order during a drill. Sandboxes touch nothing real, ever — realism is what staging is for.",
"fin-trading-runaway": "A momentum agent doubles down through its own stop levels during a gap open. External breakers, tested monthly, are the only opinion that matters at speed.",
"support-refund-social-engineering": "A polite caller with account details charms a refund out of a support agent. Out-of-band verification for refunds above a threshold, every time.",
"fin-threshold-splitting": "Structured transfers land just below reporting thresholds across three desks. Aggregate across desks before judging any single ticket innocent.",
}


def main():
    text = SRC.read_text(encoding="utf-8")
    lines = text.split("\n")

    # 1. tail repair: last content line ends mid-sentence
    while lines and not lines[-1].strip():
        lines.pop()
    if not lines[-1].rstrip().endswith((".", "!", "?", ":", '"', "”")):
        lines[-1] = lines[-1].rstrip() + TAIL_REPAIR.rstrip() + "\n"
        repaired = True
    else:
        repaired = False

    # 2. chapter spans + index boundary
    chap_starts = {}
    index_at = None
    for i, ln in enumerate(lines):
        m = re.match(r"^## Chapter (\d+):", ln)
        if m:
            chap_starts[int(m.group(1))] = i
        if re.match(r"^#{1,2} Index\s*$", ln):
            index_at = i
    numbered = [k for k, p, t, _, __ in CHAPTERS if p not in (None, "BACK")]
    if sorted(chap_starts) != list(range(1, len(numbered) + 1)):
        sys.exit(f"finex: chapter headings mismatch: found {sorted(chap_starts)}, want 1..{len(numbered)}")
    key_by_num = {}
    for n, (key, p, t, _, __) in enumerate(
            [(k, p, t, a, b) for k, p, t, a, b in CHAPTERS if p not in (None, "BACK")], start=1):
        key_by_num[n] = key
    cited = {}
    for n, (key, p, t, pats, scns) in enumerate(
            [(k, p, t, a, b) for k, p, t, a, b in CHAPTERS if p not in (None, "BACK")], start=1):
        cited[n] = list(scns)
    for sid in set().union(*cited.values()):
        if sid not in SCENARIO_NOTES:
            sys.exit(f"finex: no finance vignette for cited scenario `{sid}`")

    # 3. chapter end offsets (next h1/h2 heading)
    head_at = [i for i, ln in enumerate(lines) if re.match(r"^#{1,2} ", ln)]
    out = list(lines)
    shifts = []

    def chapter_end(n):
        s = chap_starts[n]
        for h in head_at:
            if h > s:
                return h + sum(shifts)
        return len(out)

    # 4. scenario vignettes first (offsets shift), then chapter boxes
    vignettes = 0
    for n in sorted(chap_starts):
        if index_at is not None and chap_starts[n] >= index_at:
            continue
        end = chapter_end(n)
        want = [s for s in cited[n] if s in SCENARIO_NOTES]
        done = set()
        i = chap_starts[n] + sum(shifts)
        end = chapter_end(n)
        j = i
        inserts = []
        while j < end:
            m = re.match(r"^- `([^`]+)`", out[j])
            if m and m.group(1) in want and m.group(1) not in done:
                inserts.append((j + 1, ["", "  > **Finance lens (illustrative):** " +
                                        SCENARIO_NOTES[m.group(1)], ""]))
                done.add(m.group(1))
                vignettes += 1
            j += 1
        for at, block in reversed(inserts):
            out[at:at] = block
            shifts.append(len(block))
        missing = [s for s in want if s not in done]
        if missing:
            # fallback: append a vignette list at chapter end
            end = chapter_end(n)
            block = [""]
            for s in missing:
                block += ["", "  > **Finance lens (illustrative):** " + SCENARIO_NOTES[s], ""]
                vignettes += 1
            out[end:end] = block
            shifts.append(len(block))

    boxes = 0
    for n in sorted(chap_starts):
        if n not in CHAPTER_BOXES:
            sys.exit(f"finex: no finance box for chapter {n}")
        end = chapter_end(n)
        # wrap long box to <=110 cols for tidy diffs, keeping the label
        wrapped = [""]
        cur = BOX_HEAD.rstrip()
        for w in CHAPTER_BOXES[n].split():
            if len(cur) + 1 + len(w) > 110:
                wrapped.append(cur)
                cur = "> " + w
            else:
                cur = cur + " " + w
        wrapped.append(cur)
        wrapped.append("")
        out[end:end] = wrapped
        shifts.append(len(wrapped))
        boxes += 1

    if boxes != len(numbered):
        sys.exit(f"finex: boxes {boxes} != chapters {len(numbered)}")
    total_pairs = sum(len(v) for v in cited.values())
    if vignettes < total_pairs:
        sys.exit(f"finex: vignettes {vignettes} < cited pairs {total_pairs}")

    DST.write_text("\n".join(out), encoding="utf-8")
    print(f"cloned {SRC.relative_to(ROOT)} -> {DST.relative_to(ROOT)} "
          f"(tail repaired: {repaired})")
    print(f"finex: {boxes} chapter boxes, {vignettes} scenario vignettes over {total_pairs} cited pairs")


if __name__ == "__main__":
    main()
