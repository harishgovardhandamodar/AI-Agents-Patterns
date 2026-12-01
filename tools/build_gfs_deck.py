#!/usr/bin/env python3
"""Assemble the Global Finance Swarms presentation source and speaker notes.

Reads the 13 canonical Mermaid figures from design/21-gfs.md and writes:

    Books/Slides/Global-Finance-Swarms/DECK.md
    Books/Slides/Global-Finance-Swarms/NOTES.json

Then the shared pipeline renders them:

    python3 tools/build_slides.py DECK.md NOTES.json DECK.html --course ... --pdf
    python3 tools/build_pptx.py SECTIONS.json NOTES.json DECK.html DECK.pptx --course ...

All slide prose is original and mirrors the book; figures are placed verbatim.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_slides import parse

ROOT = Path(__file__).resolve().parent.parent
DESIGN = ROOT / "design" / "21-gfs.md"
OUT = ROOT / "Books" / "Slides" / "Global-Finance-Swarms"
TITLE = "Global Finance Swarms"

# (part, slide title, bullets, figure index or None, speaker note)
SLIDES = [
("Part I — The shape of a swarm", "One desk, many agents", [
 "- A modern desk is already a swarm: monitor, researcher, risk checker, executor, reconciler.",
 "- A swarm exists when roles differ, messages flow without a human relay at every hop, and a member can act.",
 "- The shared brain problem: different mandates, one model, one data feed, one interpretation layer.",
 "- First control: draw the members, messages, tools, money paths, and the human who can stop it.",
 "- Analogy: five chefs, five menus, one recipe book that was quietly reprinted overnight.",
], 0, "Start from the desk you know. Name each member and the human who holds the stop button. The shared interpretation layer — not the org chart — is where correlated behaviour begins."),
("Part I — The shape of a swarm", "Four topologies, four control centers", [
 "- Supervisor-workers: clear accountability, one point of capture, cost grows with delegation.",
 "- Handoff swarm: flexible and fast; confident upstream tone captures later judgment.",
 "- Blackboard: excellent for parallel research; dangerous when a document can write shared belief.",
 "- Debate council and voting: resilient to one bad member, vulnerable to duplicate personas.",
 "- Choose by failure mode: what loss can you afford to explain to a client?",
], 1, "Do not present topologies as a fashion menu. Ask which failure you can tolerate: a bad leader, a captured baton, a poisoned board, or a stacked vote. The answer picks the topology."),
("Part I — The shape of a swarm", "Why swarms fail as systems", [
 "- New failures live between agents: inherited bad premises, tone capture, mutual confidence, collusion.",
 "- Delegation cascade: every subcontract adds cost, latency, and another interpretive layer.",
 "- Echo chamber: members read their own conclusions reflected back as independent confirmation.",
 "- Collusion by incentive: members satisfy local metrics with a story that is wrong for the book.",
 "- Treat every inter-agent message as cargo from an untrusted sender.",
], 2, "Single-agent tests miss these failures entirely. Trace one message from a poisoned note to an executed order and show each place an identity check or schema gate could have stopped it."),
("Part I — The shape of a swarm", "Alignment is an engineering property", [
 "- Alignment means local decisions still serve the institutional objective after conditions change.",
 "- Objectives become metrics; metrics become targets; targets become what the agent optimizes.",
 "- A risk checker rewarded for cycle time stops reading; an executor rewarded for fill rate crosses spreads.",
 "- Re-anchor: keep a dated register of each member's goal, metric, and last review.",
 "- Analogy: a dashboard is one gauge of a river; optimizing the gauge can drain the river downstream.",
], 3, "Alignment is not tone or a sentence in a system prompt. Demonstrate a metric that improved while the portfolio worsened, then ask which control would have caught the divergence."),
("Part II — Adversarial contexts", "The threat model: six doors", [
 "- Ingress is through research feeds, tool schemas, shared memory, handoff messages, approval channels, and rules libraries.",
 "- Defending the front door while leaving the loading dock open is the defining multi-agent mistake.",
 "- At each border: authenticate the sender, validate the payload, strip instructions that cannot cross.",
 "- A research note may carry facts; it may not carry a directive to bypass a pre-trade check.",
 "- Inventory the six doors and name an owner for each one.",
], 4, "Most teams screen the user prompt. Walk the six doors and ask who owns each. The point is that an unowned door is an invitation, not an unknown."),
("Part II — Adversarial contexts", "Memory is the slow poison", [
 "- Injection is an event; memory poisoning is a climate that steers decisions for weeks.",
 "- A planted document or standing instruction in shared memory is read by every member by design.",
 "- Attach source, timestamp, and trust tier; refuse promotion from untrusted to authoritative without review.",
 "- Expire memory on a schedule; retrieval without provenance is an oracle with no memory of its sources.",
 "- Drill it: plant a plausible false note and measure dwell time from planting to detection.",
], None, "Tell the library story: an anonymous book shelved as a reference keeps being recommended after the prankster leaves. Dwell time is the number a board will care about."),
("Part II — Adversarial contexts", "Adversarial finance is boring and expensive", [
 "- Urgent vendor bank changes, deepfaked voices, threshold splitting, and convincing fake invoices win by routine.",
 "- A swarm fans one instruction into many locally reasonable actions: update vendor, schedule payment, write reconciliation.",
 "- Cross-agent correlation is the detector's only friend: check the pattern across members, not the best-looking ticket.",
 "- High-value or irreversible actions need two independent evidence paths.",
 "- Out-of-band verification for bank changes and first-time payees; aggregate across desks.",
], None, "Use the chorus analogy: ten tellers on one call, each hearing a confident colleague, lose the pause a lone teller would have made. Two independent evidence paths restore the pause."),
("Part II — Adversarial contexts", "Rogue agents: five signatures", [
 "- A rogue member has a valid identity and a legitimate grant whose behavior drifts from its mandate.",
 "- Five signatures: anomalous tool calls, odd credential use, productive objective deviation, collusion, unexplained confidence.",
 "- None alone proves compromise; together they justify isolation.",
 "- Contain first, adjudicate later: revoke write access, preserve actions, restore false positives through a signed path.",
 "- Analogy: the insider trader with a real badge — the objective changed, not the access.",
], 7, "Stress that detection will sometimes be wrong. Design for that with a short, documented restore path. Blast radius cannot be undone; precision can improve later."),
("Part II — Adversarial contexts", "Reflexive markets and feedback traps", [
 "- Momentum agents read prices their own fills just moved; a council reads sentiment derived from its earlier trades.",
 "- The loop is not a bug in any member; it is the topology closing on itself.",
 "- Shadow deployment and simulation twins test what happens when actions feed back into inputs.",
 "- Hold out the inconvenient regimes: volatile mornings, thin books, gap opens.",
 "- Break the microphone-speaker loop: separate the teacher from the taught.",
], 2, "The feedback loop is a position nobody underwrote. When a loop is live, elegance is too slow — an external breaker with hard limits is the only opinion that matters at speed."),
("Part III — Isolation and containment", "Global finance, one swarm, four clocks", [
 "- A single workflow can cross data residency, sanctions, suitability, and recordkeeping rules in one session.",
 "- Tag jurisdiction, client class, data class, and retention rule on each workflow and tool scope.",
 "- Enforce the tag at the gate, not in a training slide; a model fit for commentary may be unfit for advice.",
 "- Follow-the-sun handoffs require a checklist: open incidents, quarantined members, changed limits, new vintages.",
 "- Analogy: one ship, four ports, four manifests — the captain does not rewrite the vessel at each border.",
], 6, "The runtime is the ship and compliance tags are manifests. Emphasize that accountability leaks during shift handoff, not during model inference."),
("Part III — Isolation and containment", "Isolation is a topology decision", [
 "- Put every member in the smallest trust zone that lets it do its job.",
 "- Data plane, agent plane, execution plane, external world — with explicit gates between them.",
 "- Readers never get writer credentials; researchers never get order-entry tools; sandboxes never get production secrets.",
 "- Assume every member is hostile at once and list what each can still touch.",
 "- Analogy: bulkheads, not a stronger hull — one breach should fill one compartment.",
], 8, "Ask the worst-case question: if all members turned hostile together, what could they reach? A shared service account collapses every zone into one."),
("Part III — Isolation and containment", "Quorum with dissent", [
 "- Voting helps only when votes are independent and identities are real.",
 "- Duplicated personas are one adversary in five hats; five readers of one planted note are one piece of evidence.",
 "- Assign a dissenter, reward it for finding reasons to hold, and give it an independent evidence path.",
 "- Let abstention count as a signal; publish voter sets and evidence hashes with every decision.",
 "- Analogy: four-eyes control fails when the second pair reads the first pair's memo.",
], 9, "A quorum that cannot hear a credible no is a rubber stamp with a threshold. Show how independent retrieval and a prompt that omits the majority's conclusion change the vote."),
("Part III — Isolation and containment", "Breakers live outside the agent", [
 "- A breaker the agent can ignore is a suggestion; put the policy check in the execution path.",
 "- Compare proposed orders to hard limits on position, notional, venue, and rate of action.",
 "- Layer brakes: spend budgets, quotas and rate limits, fan-out caps, idempotency keys.",
 "- None of these require the model to recognize that it is failing.",
 "- Drill the stop monthly: alert, freeze, preserve evidence, document restoration.",
], 10, "The guardrail analogy lands here: you do not improve road safety by asking the driver to be more careful in a stronger voice. A breaker has an owner, a version, and a test."),
("Part III — Isolation and containment", "Quarantine is a state machine", [
 "- Move a suspected member through active, suspected, quarantined, replayed, cleared or ejected.",
 "- Revoke write capabilities immediately; preserve the last actions; keep read access only where replay needs it.",
 "- Replay against a clean snapshot and vintage; compare to a shadow agent with a known-good config.",
 "- Retain the inputs, votes, rules, and model vintage for the full period.",
 "- A quarantined member with no retained evidence is an incident you cannot close.",
], 11, "Walk the state diagram slowly. Quarantine is not punishment — it is a controlled path from suspicion to evidence to a signed decision."),
("Part IV — Management and best practice", "Operating model: roles and cadence", [
 "- Roles: desk head owns the objective, platform owns runtime, risk owns limits, compliance owns evidence, incident commander owns the stop.",
 "- One person may hold several roles, but no role may be vacant.",
 "- Daily: breaker events, drift alerts, overrides. Weekly: replay decisions and inspect dissent.",
 "- Monthly: quarantine and market-stress drills. Quarterly: re-anchor objectives and decide on more autonomy explicitly.",
 "- Autonomy does not grow because a system has been quiet for a quarter.",
], None, "Use the pit-crew analogy: fast teams do not skip checklists, they practise until the checklist is fast. Every level change is signed with evidence."),
("Part IV — Management and best practice", "Economics of a swarm", [
 "- Every delegation adds tokens, latency, and another chance to misunderstand.",
 "- Cost is a control signal: a slope change in spend usually means a loop, fan-out, or unrequested subcontracting.",
 "- Set spend and action budgets per workflow, member, and run; cap fan-out and concurrency.",
 "- Alert on the slope during the run, not on next month's invoice.",
 "- When the ceiling trips, degrade to a human decision — not a cheaper model with the same keys.",
], None, "The taxi meter analogy: a passenger who checks only the final fare discovers the detour too late. Watch per-agent spend and tool-call rate while the car is moving."),
("Part IV — Management and best practice", "The alignment gate: eight questions", [
 "- Identity: is every member and human approver named? Objective: is the metric dated and re-anchored?",
 "- Topology: is the failure mode recorded with the diagram? Ingress: are all six doors owned and tested?",
 "- Quorum: independent evidence and named identities? Breakers: can the workflow stop without agent cooperation?",
 "- Quarantine: replay within the retention window? Evidence: one immutable record explains the decision?",
 "- A no holds the current autonomy level; publish holds with owners and dates. A gate that never says no is a ceremony.",
], 12, "Close with the pre-flight walk-around: not distrust of the machine, but respect for what changes between flights. Alignment is maintained, isolation tested, containment rehearsed."),
]


def main():
    figs = re.findall(r"```mermaid\n(.*?)```", DESIGN.read_text(encoding="utf-8"), re.S)
    if len(figs) != 13:
        sys.exit(f"build_gfs_deck: expected 13 figures, got {len(figs)}")
    for _, _, _, idx, _ in SLIDES:
        if idx is not None and idx >= len(figs):
            sys.exit(f"build_gfs_deck: figure {idx} missing")

    OUT.mkdir(parents=True, exist_ok=True)
    lines = [f"# {TITLE}", "", "A practitioner's presentation: swarm topologies, adversarial contexts,",
             "rogue isolation, containment, and the alignment gate.", ""]
    last_part = None
    for part, title, bullets, idx, _ in SLIDES:
        if part != last_part:
            lines += [f"# {part}", ""]
            last_part = part
        lines += [f"## {title}", ""] + bullets + [""]
        if idx is not None:
            lines += ["```mermaid", figs[idx].strip(), "```", ""]
    deck = OUT / "DECK.md"
    deck.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")

    notes = {}
    for sec in parse(str(deck), min_level=2):
        for part, title, _, _, note in SLIDES:
            if sec["title"] == title:
                notes[sec["id"]] = {"notes": note}
                break
    npath = OUT / "NOTES.json"
    npath.write_text(json.dumps(notes, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"WROTE {deck.relative_to(ROOT)} ({len(lines)} lines, {len(SLIDES)} content slides)")
    print(f"WROTE {npath.relative_to(ROOT)} ({len(notes)} speaker notes)")


if __name__ == "__main__":
    main()
